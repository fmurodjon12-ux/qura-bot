"""Qur'a dasturi: Telegram bot + qur'a sahifasi bitta dasturda.

Bot odamlarning ism va raqamini yig'adi, qur'a sahifasi (brauzerda ochiladi)
ro'yxatni har 3 soniyada o'zi yangilab turadi. Fayl ko'chirish shart emas.

Buyruqlar (ixtiyoriy, ADMIN_ID qo'yilsa ishlaydi):
  /id      - sizning Telegram ID raqamingiz
  /soni    - nechta kishi yozilgan
  /royxat  - qura.csv faylini yuboradi (zaxira uchun)
"""
import csv
import io
import json
import logging
import os
import re
import sys
import threading
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from telegram import (KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove,
                      Update)
from telegram.error import Conflict, InvalidToken
from telegram.ext import (Application, CommandHandler, ContextTypes,
                          MessageHandler, filters)

BASE = Path(__file__).parent
CONFIG = BASE / "sozlama.env"
# Kiritilgan token shu faylga yoziladi. U .gitignore da: GitHub'ga hech qachon chiqmaydi.
SECRET = BASE / ".maxfiy.env"
DATA = BASE / "participants.csv"
WEB = BASE / "web" / "index.html"
FIELDS = ["ism", "telefon", "username", "telegram_id", "vaqt"]
LOCK = threading.Lock()

logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)


def _parse(path):
    cfg = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            v = v.strip().strip('"').strip("'")
            if v:
                cfg[k.strip()] = v
    return cfg


def read_config():
    """sozlama.env -> .maxfiy.env -> muhit o'zgaruvchilari (Codespaces secrets)."""
    cfg = _parse(CONFIG)
    cfg.update(_parse(SECRET))
    for key in ("TOKEN", "ADMIN_ID"):
        if os.environ.get(key, "").strip():
            cfg[key] = os.environ[key].strip()
    return cfg


def save_token(token):
    SECRET.write_text(
        "# Bot tokeni (BotFather bergan). Hech kimga bermang.\n"
        f"TOKEN={token}\n", encoding="utf-8")


def forget_token():
    if SECRET.exists():
        SECRET.unlink()


TOKEN_RE = re.compile(r"^\d{6,12}:[A-Za-z0-9_-]{30,}$")
CFG = read_config()
TOKEN = CFG.get("TOKEN", "")
ADMIN_ID = int(CFG["ADMIN_ID"]) if CFG.get("ADMIN_ID", "").isdigit() else None


def read_rows():
    if not DATA.exists():
        return []
    with LOCK, DATA.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def append_row(row):
    with LOCK:
        new = not DATA.exists()
        with DATA.open("a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            if new:
                w.writeheader()
            w.writerow(row)


# ---------------------------------------------------------------- veb sahifa
class Web(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, ctype, body):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/api/people":
            people = [{"name": r["ism"], "phone": r["telefon"]} for r in read_rows()]
            self._send(200, "application/json; charset=utf-8",
                       json.dumps(people, ensure_ascii=False).encode("utf-8"))
        elif path in ("/", "/index.html"):
            self._send(200, "text/html; charset=utf-8", WEB.read_bytes())
        else:
            self._send(404, "text/plain; charset=utf-8", b"Topilmadi")


def start_web():
    for port in range(8080, 8100):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), Web)
            break
        except OSError:
            continue
    else:
        logging.warning("Qur'a sahifasi uchun bo'sh port topilmadi.")
        return
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://localhost:{port}"
    cs, dom = os.environ.get("CODESPACE_NAME"), os.environ.get("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN")
    if cs and dom:
        url = f"https://{cs}-{port}.{dom}"
    logging.info("QUR'A SAHIFASI: %s", url)
    print(f"\n>>> QUR'A SAHIFASI: {url}\n", flush=True)
    try:
        webbrowser.open(url)
    except Exception:
        pass


# ---------------------------------------------------------------------- bot
THANKS = ("Konkursda qatnashganingizdan xursandman! 🎉\n"
          "Sizni katta g'alabalar kutib turibdi! 🏆")


def keyboard():
    btn = KeyboardButton("📱 Raqamimni yuborish", request_contact=True)
    return ReplyKeyboardMarkup([[btn]], resize_keyboard=True)


def already(update: Update, phone=None):
    uid = str(update.effective_user.id)
    for r in read_rows():
        if r["telegram_id"] == uid or (phone and r["telefon"] == phone):
            return True
    return False


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if already(update):
        await update.message.reply_text(
            "Siz allaqachon ro'yxatdan o'tgansiz ✅\n" + THANKS, reply_markup=ReplyKeyboardRemove())
        return
    context.user_data.pop("name", None)
    await update.message.reply_text(
        "Assalomu alaykum! 😊\n\n"
        "Konkursda qatnashish uchun avval ism va familiyangizni yozing.\n"
        "Masalan: Aziza Karimova",
        reply_markup=ReplyKeyboardRemove(),
    )


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if already(update):
        await update.message.reply_text(
            "Siz allaqachon ro'yxatdan o'tgansiz ✅\n" + THANKS, reply_markup=ReplyKeyboardRemove())
        return
    name = " ".join(update.message.text.split())
    if len(name.split()) < 2 or len(name) > 60:
        await update.message.reply_text(
            "Iltimos, ism va familiyangizni birga yozing.\nMasalan: Aziza Karimova")
        return
    context.user_data["name"] = name
    await update.message.reply_text(
        f"Rahmat, {name}! 😊\n\nEndi pastdagi tugmani bosib, telefon raqamingizni yuboring 👇\n"
        "Raqamingiz faqat konkurs va g'oliblar bilan bog'lanish uchun ishlatiladi.",
        reply_markup=keyboard(),
    )


async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Sizning ID raqamingiz: {update.effective_user.id}")


async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    c = update.message.contact
    u = update.effective_user
    if c.user_id != u.id:
        await update.message.reply_text(
            "Iltimos, o'zingizning raqamingizni yuboring. Pastdagi tugmani bosing 👇",
            reply_markup=keyboard(),
        )
        return
    phone = "".join(ch for ch in c.phone_number if ch.isdigit())
    if already(update, phone):
        await update.message.reply_text(
            "Siz allaqachon ro'yxatdan o'tgansiz ✅\n" + THANKS, reply_markup=ReplyKeyboardRemove())
        return
    name = context.user_data.get("name")
    if not name:
        await update.message.reply_text(
            "Avval ism va familiyangizni yozing.\nMasalan: Aziza Karimova",
            reply_markup=ReplyKeyboardRemove())
        return
    append_row({
        "ism": name, "telefon": phone, "username": u.username or "",
        "telegram_id": u.id, "vaqt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    })
    context.user_data.pop("name", None)
    await update.message.reply_text(THANKS, reply_markup=ReplyKeyboardRemove())


def is_admin(update: Update) -> bool:
    return ADMIN_ID is not None and update.effective_user.id == ADMIN_ID


async def count(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return
    await update.message.reply_text(f"Hozircha {len(read_rows())} kishi yozilgan.")


async def export(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return
    rows = read_rows()
    if not rows:
        await update.message.reply_text("Hozircha hech kim yozilmagan.")
        return
    out = io.StringIO()
    for r in rows:
        name = r["ism"].replace(",", " ").replace(";", " ").strip()
        out.write(f"{name},+{r['telefon']}\n")
    data = io.BytesIO(out.getvalue().encode("utf-8"))
    data.name = "qura.csv"
    await update.message.reply_document(document=data, filename="qura.csv",
                                        caption=f"{len(rows)} kishi.")


async def on_error(update, context: ContextTypes.DEFAULT_TYPE):
    if isinstance(context.error, Conflict):
        print("\n!!! BU BOT BOSHQA JOYDA HAM ISHLAYAPTI (kompyuterda yoki boshqa Codespace'da).\n"
              "!!! Faqat bitta joyda yoqing: boshqasini yoping.\n", flush=True)
    else:
        logging.error("Xato: %s", context.error)


def ask_token():
    print("\nBotFather bergan tokenni shu yerga qo'ying (sichqonchaning o'ng tugmasi yoki Ctrl+V)")
    print("va Enter bosing. Token faqat shu kompyuterda saqlanadi.\n")
    while True:
        try:
            token = input("TOKEN: ").strip()
        except EOFError:
            raise SystemExit("Token kiritilmadi.")
        if TOKEN_RE.match(token):
            return token
        print("Bu token emasga o'xshaydi. U shunday ko'rinishda bo'ladi: 1234567890:AAH...")
        print("BotFather chatidan qaytadan nusxalab qo'ying.\n")


def main():
    global TOKEN
    if not TOKEN:
        if not sys.stdin.isatty():
            raise SystemExit("Token yo'q: sozlama.env ga yozing yoki 'python bot.py' ni terminalda ishga tushiring.")
        TOKEN = ask_token()
        save_token(TOKEN)
    start_web()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("id", my_id))
    app.add_handler(CommandHandler("soni", count))
    app.add_handler(CommandHandler("royxat", export))
    app.add_handler(MessageHandler(filters.CONTACT, contact))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    app.add_error_handler(on_error)
    logging.info("Bot ishga tushdi. To'xtatish uchun oynani yoping.")
    print(">>> BOT ISHLAYAPTI. Telegram'da botga /start yozib tekshiring.", flush=True)
    print(">>> Bu oynani YOPMANG: yopsangiz bot to'xtaydi.\n", flush=True)
    try:
        app.run_polling()
    except InvalidToken:
        forget_token()
        raise SystemExit("\nTOKEN NOTO'G'RI. BotFather'dan tokenni qayta nusxalang va dasturni qayta ishga tushiring.")


if __name__ == "__main__":
    main()
