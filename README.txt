QUR'A DASTURI (bot + qur'a sahifasi bitta joyda)

Bot odamlarning ism va raqamini yig'adi. Qur'a sahifasi ro'yxatni o'zi ko'rib
turadi: har 3 soniyada yangilanadi. Fayl yuklash shart emas.

IKKI YO'L BOR: A) GitHub Codespaces (kompyuterga hech narsa o'rnatilmaydi)
               B) O'z kompyuteringiz (Windows yoki Mac)

=== A) GITHUB CODESPACES ===
  1. github.com/fmurodjon12-ux/qura-bot sahifasini oching (GitHub'ga kirgan bo'ling).
  2. Yashil "Code" tugmasi -> "Codespaces" -> "Create codespace on main".
     1-2 daqiqa kuting, brauzerda VS Code ochiladi.
  3. Pastdagi TERMINAL oynasiga yozing va Enter:   python bot.py
  4. "TOKEN:" chiqsa, BotFather'dagi tokenni qo'ying (Ctrl+V), Enter.
     Token .maxfiy.env faylida saqlanadi, GitHub'ga chiqmaydi.
  5. ">>> QUR'A SAHIFASI: https://..." havolasini Ctrl bilan bosing
     (yoki pastdagi "PORTS" yorlig'ida 8080 qatoridagi globus belgisini).
  6. Telegram'da botga /start yozib tekshiring.

  MUHIM:
  - Codespace 30 daqiqa tegilmasa uxlaydi va bot to'xtaydi. Uzaytirish:
    github.com/settings/codespaces -> "Default idle timeout" -> 240 (eng ko'pi 4 soat).
  - Qayta ochish: github.com/codespaces -> o'z codespace'ingiz -> terminalda yana
    python bot.py (token endi so'ralmaydi, ro'yxat saqlanib qoladi).
  - Chap tomondagi "Source Control" (Commit/Sync) tugmalarini BOSMANG.
  - Bot bir vaqtda FAQAT BITTA joyda yoniq bo'lsin (yo Codespace, yo kompyuter).
  - Codespaces odamlar ro'yxatdan o'tadigan KUNLAR davomida ishlay olmaydi (uxlaydi).
    Shuning uchun ro'yxat yig'ish uchun doim yoniq kompyuter yoki server yaxshiroq.

=== B) O'Z KOMPYUTERINGIZ ===
BIR MARTA QILINADIGAN ISH
  1. Python o'rnating: python.org/downloads
     Windows'da o'rnatishda "Add python.exe to PATH" katagini belgilang.
  2. Telegram'da BotFather chatini oching. Bot tayyor: @salespro_qura_bot.
     Tokenni bosib nusxalang.

HAR SAFAR ISHGA TUSHIRISH
  Windows: ishga_tushirish.bat ni ikki marta bosing.
  Mac: Terminal'da papkaga o'tib "python3 bot.py" yozing (yoki ishga_tushirish.command
       ni ikki marta bosing).
  Birinchi marta token so'raydi: Ctrl+V bilan qo'yib, Enter bosing.
  Keyingi safar so'ramaydi.

  Brauzerda qur'a sahifasi o'zi ochiladi (http://localhost:8080).
  Qora oynani YOPMANG: yopsangiz bot to'xtaydi.

ODAMLAR UCHUN (guruhga tashlang)
  "Hurmatli qatnashchilar! Chegirma qur'asida qatnashish uchun:
   1) Havolani bosing: t.me/salespro_qura_bot
   2) START tugmasini bosing
   3) Pastdagi «Raqamimni yuborish» tugmasini bosing
   Hammasi shu! Raqamingiz faqat qur'a uchun ishlatiladi."

SEMINARDA
  1. Qur'a sahifasini (localhost) YouTube efirda ekran ulashib ko'rsating.
  2. O'ng paneldagi "Efir rejimi" tugmasini bosing: faqat katta ekran qoladi.
  3. Probel tugmasi yoki "G'olibni aniqlash" tugmasi: g'olibni aniqlaydi.
  4. Sovrinlar: o'ng panelda yozib o'zgartirasiz, "Sovrin qo'shish" bilan yangisini qo'shasiz.
     Efir rejimidan chiqish: Esc.
  5. Zalda yo'q odam chiqsa: "Kelmadi" tugmasi, qayta tanlanadi.

ESLATMALAR
  - Kompyuter yoniq, internetga ulangan va uxlab qolmaydigan bo'lsin.
  - Sahifa faqat shu kompyuterda ochiladi (boshqa odam ko'ra olmaydi).
  - Telefon raqamlar ekranda yashirin turadi (masalan, +998 90 *** ** 67).
  - Hamma ma'lumot participants.csv faylida. SINOVDAN KEYIN uni o'chirib qo'ying!
  - Ixtiyoriy: botga /id deb yozing, raqamni sozlama.env dagi ADMIN_ID= ga yozing.
    Shunda sizga /soni va /royxat buyruqlari ishlaydi.
  - Token noto'g'ri bo'lsa dastur aytadi; qayta ishga tushirsangiz yangi tokenni so'raydi.
