# Alloma AI — demo veb-sayt

O'quvchi istalgan fandan savol beradi. AI savolni tahlil qilib, qaysi fanga tegishli ekanini aniqlaydi, shu fanga asos solgan allomani "jonlantiradi" va javobni o'zbek tilida, uning tilidan beradi.

**Allomalar:** Al-Xorazmiy (matematika, algoritm), Ibn Sino (tibbiyot, biologiya), Beruniy (geografiya, tarix), Mirzo Ulug'bek (astronomiya), Forobiy (falsafa, mantiq, musiqa), Imom Termiziy (hadis ilmi), Alisher Navoiy (adabiyot, o'zbek tili), Mahmud Koshg'ariy (tilshunoslik), Isaak Nyuton (fizika), Dmitriy Mendeleyev (kimyo).

**Dizayn:** qorong'i neon uslub, chapda fanlar menyusi, markazda jonlanadigan alloma sahnasi (nutq pufagi, mavzu gologrammasi, ma'lumot kartochkasi), o'ngda chat paneli va ovozli savol berish.

**Imkoniyatlar:** 10 ta alloma, savolni tahlil qilish ("Fan: kimyo → Mendeleyev jonlandi"), chat, "Menga test ber", "Soddaroq tushuntir", "Yana misol" tugmalari, bir kishiga 500 ta savol limiti, telefon uchun moslashgan dizayn, `/api/stats` statistika sahifasi.

---

## 1. Kompyuterda ishga tushirish (Windows)

1. **Python 3.10+** o'rnating: python.org saytidan yuklang va o'rnatishda **"Add Python to PATH"** belgisini qo'ying.
2. Ushbu papkani oching, manzil qatoriga `cmd` deb yozing va Enter bosing.
3. Kutubxonalarni o'rnating:
   ```
   pip install -r requirements.txt
   ```
4. `.env.example` faylidan nusxa olib, nomini **`.env`** qiling va AI kalitini yozing:
   - **Bepul variant: Google Gemini.** https://aistudio.google.com/apikey saytiga Google akkaunti bilan kiring va **Create API key** tugmasini bosing. Karta kerak emas. Kalit `AIza...` yoki `AQ.` bilan boshlanadi, uni `GEMINI_API_KEY=` qatoriga yozing.
     Bepul tarifda daqiqalik va kunlik so'rovlar soni cheklangan. Limit tugasa, sayt avtomatik ravishda zaxira modelga o'tadi. Barcha modellarning limiti tugasa, ertasi kun kutish kerak. Bepul tarifda Google yuborilgan savollardan o'z xizmatlarini yaxshilash uchun foydalanishi mumkin, shuning uchun o'quvchilar shaxsiy ma'lumot yozmasin.
   - **Pullik variantlar:** OpenAI kaliti `OPENAI_API_KEY=` qatoriga yoziladi (hisobda mablag' bo'lishi shart), Claude kaliti esa `ANTHROPIC_API_KEY=` qatoriga.
   - Bir nechta kalit yozilsa, tartib shunday: Gemini, OpenAI, Claude.
   Terminalda `Rejim: ISHCHI (gemini: ...)` chiqsa, hammasi joyida. Xato bo'lsa (limit tugagan, kalit noto'g'ri, hudud qo'llab-quvvatlanmaydi), terminalda sababi o'zbekcha yoziladi.
5. Saytni ishga tushiring:
   ```
   python app.py
   ```
6. Brauzerda oching: **http://localhost:8000**. Bu manzil `.env` dagi `PORT` qiymatiga bog'liq.
   Agar boshqa sayt ochilsa, 8000-portni boshqa dastur (masalan Docker konteyneri) egallagan bo'ladi. Unda `.env` da `PORT=8090` kabi boshqa port yozing va **http://127.0.0.1:8090** ni oching. Tashqi papkadagi `ishga_tushirish.bat` fayli portni `.env` dan o'zi oladi.

> Kalit yozilmasa, sayt **sinov rejimida** ishlaydi: tepada sariq ogohlantirish chiqadi, javoblar esa soxta bo'ladi. Dizaynni tekshirish uchun qulay.

## 2. Allomalar rasmini qo'yish (jonlanish uchun muhim)

Sahnadagi alloma rasmi `static/personas/` papkasidan olinadi. Fayl nomi allomaning id'si bilan bir xil bo'lishi kerak:

`xorazmiy, ibnsino, beruniy, ulugbek, farobiy, termiziy, navoiy, koshgariy, nyuton, mendeleyev`

Qo'llanadigan formatlar: `.png`, `.webp`, `.jpg`, `.jpeg` (masalan, `ibnsino.jpg`). Rasm qo'shilgach, serverni qayta ishga tushirish shart emas, sahifani yangilash yetarli. Rasm bo'lmasa, o'rnida neon portret-belgi (masalan, "AX 📐") turadi.

**Rasmga talablar:** eng chiroylisi PNG yoki WEBP, **foni shaffof** (transparent), beligacha tasvir, yuzi o'quvchiga qaragan, taxminan 1000×1400 piksel. Foni bor JPG rasm ham ishlaydi: uning chetlari sahnaga silliq so'ndiriladi.

**Rasmni qanday yasash:** istalgan AI rasm generatorida quyidagi shablon bilan yarating, keyin fonini olib tashlang (masalan, remove.bg bilan):

```
3D animated movie style character, [ALLOMA TAVSIFI], friendly warm smile,
looking at the viewer, one hand raised in an explaining gesture, waist-up portrait,
soft cinematic lighting, highly detailed, plain transparent background, no text
```

[ALLOMA TAVSIFI] o'rniga:
- **xorazmiy:** medieval Central Asian scholar from 9th century Khwarazm, white turban, dark beard, scholar robe, holding an astrolabe
- **ibnsino:** 11th century Persian physician-scholar from Bukhara, white turban, beard, elegant green robe, holding a book
- **beruniy:** 11th century Khwarazmian polymath, turban, beard, blue robe, holding a globe
- **ulugbek:** 15th century Timurid prince and astronomer of Samarkand, ornate fur-trimmed hat, royal blue robe, small beard
- **farobiy:** 10th century Central Asian philosopher, turban, long beard, holding a stringed instrument
- **termiziy:** 9th century Islamic scholar from Termez, white turban, grey beard, simple modest robe, holding a manuscript
- **navoiy:** 15th century Timurid poet of Herat, tall white turban, beard, rich patterned robe, holding a quill
- **koshgariy:** 11th century Turkic scholar and lexicographer, fur hat, beard, travel robe, holding a scroll
- **nyuton:** Isaac Newton, 17th century English scientist, long curly wig, dark coat with white cravat, holding an apple
- **mendeleyev:** Dmitri Mendeleev, 19th century Russian chemist, long beard and hair, dark coat, holding a periodic table sheet

Tarixiy allomalarning aniq qiyofasi ma'lum emas, shuning uchun bu rasmlar badiiy talqin ekanini taqdimotda aytib o'ting.

### Jonli video (ixtiyoriy)

Alloma rasmda qotib turmasdan, haqiqatan qimirlab turishi uchun `static/personas/` papkasiga qisqa, takrorlanuvchi videolar qo'yish mumkin (`ibnsino` o'rniga allomaning id'si):

| Fayl | Vazifasi |
|---|---|
| `ibnsino_idle.mp4` | **Jim turish:** ko'zini pirpiratadi, nafas oladi, boshi ozgina qimirlaydi. Video rejimi uchun shu fayl shart. |
| `ibnsino_talk.mp4` | **Gapirish:** og'zi va boshi harakatlanadi. Ixtiyoriy: bo'lmasa, javob paytida ham `idle` video qo'yiladi. |
| `ibnsino_poster.jpg` | Video yuklanguncha ko'rinadigan kadr. Ixtiyoriy: bo'lmasa, oddiy rasm (`ibnsino.jpg`) ishlatiladi. |

`.webm` format ham qo'llanadi, lekin `.mp4` (H.264) hamma brauzerlarda, jumladan iPhone'da ham ishlaydi. Ikkalasi bo'lsa, `.mp4` tanlanadi. Videolar 5–8 soniyalik, kamerasi qimirlamaydigan bo'lsin, har biri 1–3 MB dan oshmasin (telefonda tez yuklanishi uchun). Ovoz kerak emas, videolar ovozsiz qo'yiladi.

Sayt videolarni o'zi topadi: javob chiqayotganda yoki ovoz bilan o'qilayotganda `talk` video, qolgan vaqtda `idle` video ko'rinadi, ular bir-biriga silliq o'tadi. Video bo'lmasa yoki ochilmasa, oddiy rasm chiqaveradi. Qurilmada "harakatni kamaytirish" (reduce motion) sozlamasi yoqilgan bo'lsa ham oddiy rasm ko'rsatiladi. Video qo'shilgach, sahifani yangilash yetarli.

**Videoni qanday yasash:**

1. **Tayyor skript bilan** (bepul, internet va AI xizmatisiz). `tools/animate_portrait.py` rasmni jonlantirib, `idle` va `talk` videolarini yasaydi:
   ```
   pip install numpy opencv-python-headless imageio-ffmpeg
   python tools/animate_portrait.py tools/ibnsino.json
   ```
   Skript yuz nuqtalarining (ko'zlar, og'iz, bosh va h.k.) rasmdagi joylashuvini JSON fayldan oladi va `static/personas/` papkasiga `{id}_idle.mp4`, `{id}_talk.mp4` va `{id}_poster.jpg` fayllarini yozadi (`{id}` — JSON ichidagi `"id"`).

   Boshqa alloma uchun `tools/ibnsino.json` dan nusxa oling (masalan, `tools/xorazmiy.json`). Ichidagi `"id"` ni allomaning id'siga (masalan, `xorazmiy`), `"image"` ni yangi rasm nomiga (masalan, `../static/personas/xorazmiy.jpg`) o'zgartiring va nuqtalar koordinatalarini (piksellarda) yangi rasmga moslang. `"id"` ni albatta o'zgartiring, aks holda Ibn Sinoning videolari ustidan yozib yuboriladi. Keyin `python tools/animate_portrait.py tools/xorazmiy.json` ni ishga tushiring. Koordinatalarni istalgan rasm muharririda (masalan, Paint) sichqonchani nuqta ustiga olib borib bilib olish mumkin.
2. **AI xizmati bilan** (chiroyliroq, lekin odatda pullik). Rasmni Kling, Runway, Hailuo yoki Hedra kabi "image-to-video" xizmatiga yuklang va ikkita video yasang:
   - `idle` uchun: *the man looks at the camera, blinks, breathes calmly, subtle head movement, static camera*
   - `talk` uchun: *the man is talking to the camera, explaining something, natural mouth movement, subtle hand gestures, static camera*

   Tayyor videolarni `ibnsino_idle.mp4` va `ibnsino_talk.mp4` deb nomlab, `static/personas/` papkasiga qo'ying. Videoning boshi va oxiri bir-biriga o'xshash bo'lsa, takrorlanish joyi sezilmaydi.

**Jonlanish effektlari** (kodda tayyor): alloma gologrammadan paydo bo'ladi (skan chizig'i va xiralikdan aniqlikka o'tish), doimiy "nafas olish" harakati, javob kutilayotganda "o'ylash" harakati, javob berayotganda "gapirish" harakati (video qo'yilgan bo'lsa, nafas olish va gapirishni videoning o'zi ko'rsatadi). Shu bilan birga nutq pufagida javobning boshi chiqadi, gologrammada esa savol mavzusi va uning belgisi aylanadi.

## 3. Ovoz

- **Ovoz bilan savol berish** (🎙️ tugmasi) brauzerning ovozni tanish xizmatidan foydalanadi va **Google Chrome'da** yaxshi ishlaydi. Birinchi marta mikrofonga ruxsat so'raladi.
- **Javobni ovoz bilan o'qish** (🔊 tugmasi) kompyuterdagi ovozlardan foydalanadi. O'zbekcha ovoz bo'lmasa, turkcha yoki ruscha ovoz bilan o'qiydi. Yangi savol berilganda, boshqa allomaga o'tilganda yoki "🔄 Yangi" bosilganda o'qish to'xtaydi. O'qish paytida alloma "gapirib" turadi; brauzer o'qish tugaganini bildirmay qolsa ham, bu holat matn uzunligiga yarasha vaqtdan keyin o'zi o'chadi.

### Sahna: alloma savol berilganda chiqib keladi

- **Kutish holati.** Alloma tanlanganda sahnada hali u yo'q: bo'sh poydevor, ism, yillar va "Savol bering" taklifi turadi. Bosh sahifada esa "Alloma AI" emblemasi turadi.
- **Chiqib kelish.** Birinchi savolda alloma poydevordan yorug'lik bilan ko'tarilib chiqadi, javobni kutayotganda o'ylaydi, javob kelganda gapiradi. Bosh sahifada fan aniqlangach, mos alloma chiqib keladi. Jonli ovozli suhbat boshlanganda ham alloma darhol chiqadi.
- **Medalyon.** Rasmi yo'q allomalar uchun oltin hoshiyali medalyon ko'rsatiladi.
- **Ibn Sinoning kliplari:**
  - `ibnsino_idle.mp4` — jim turish;
  - `ibnsino_talk.mp4` va `ibnsino_talk2.mp4` — gapirish, navbat bilan almashadi;
  - `ibnsino_think.mp4` — o'ylash.
- **Harakatlar:** qosh ko'tarish, bosh irg'ash va qo'l imo-ishoralari. Hammasi `python tools/animate_portrait.py tools/ibnsino.json` bilan yasaladi (sozlamalar `clips`, `brows` va `nods` bo'limlarida). `talk2` va `think` faqat birinchi kerak bo'lganda yuklanadi.
- **3D model.** Ibn Sino javob yozayotganda 3D model kerak deb topsa, javob oxiriga `[3D: yurak]` belgisini qo'yadi. Server uni matndan olib, `model` sifatida qaytaradi. Belgi bo'lmasa, savoldagi kalit so'zlar ishlatiladi.

**Testlar** (loyiha papkasidan):
- `python tests/test_marker.py` — 3D belgisi.
- `python tests/ui_check.py` — sayt yashirin Chrome'da, sinov rejimida va alohida bazada tekshiriladi.
- `python tests/test_clips.py` — kliplar. Video vositasining kutubxonalari kerak.

### 3D: jonli portret va savolga mos realistik 3D modellar (Ibn Sino, Beruniy)

- **3D portret.** Allomaning jim turish va gapirish videolari chuqurlik xaritasi (`static/personas/{id}_depth.png`) bo'yicha hajmli yuzaga tushiriladi. Fon shaffof bo'ladi.
- **Odamdek harakat.** Niqob (`{id}_mask.png`: bosh va ko'z ochig'i) va skelet (`{id}_rig.json`: bo'yin nuqtasi) yordamida brauzer real vaqtda boshni 3D da buradi, ko'z qorachig'ini siljitadi va bosh irg'atadi. Alloma ko'zlari bilan foydalanuvchiga (sichqoncha tomonga) qaraydi. Gapirganda ma'noli joylarda boshini irg'aydi, ovozli o'qishda har so'zga mos harakat qiladi. O'ylaganda yuqoriga qaraydi, o'quvchi yozayotganda yoki ovozli xabar aytayotganda chatga qarab, boshini qiyshaytirib tinglaydi. Xarita, niqob va skelet `python tools/make_depth.py tools/{id}.json` bilan yasaladi.
- **Kutish holati.** Rasmi bor alloma (Ibn Sino, Beruniy) tanlanganda sahnada dumaloq jonli portret turadi: nafas oladi, ko'z pirpiratadi. Savol berilganda alloma gologramma bo'lib chiqib keladi.
- **Savolga mos model.** Modellar realistik: haqiqiy ranglar, nam to'qima yaltirashi, xona yorug'ligi aksi va ichki tuzilishni ko'rsatuvchi kesimlar bor.
  - Ibn Sino: yurak, o'pka, bosh miya, ko'z, o'simlik va hayvon hujayrasi, hazm tizimi, qon, immunitet, buyrak.
  - Beruniy: Yer shari va materiklar (haqiqiy xarita, Xorazm belgilangan), Yerning ichki tuzilishi, fasllar, astrolyabiya, Yer radiusini tog'dan o'lchash usuli, qimmatbaho toshlar.
  - Qismlar raqamli yozuvlar bilan ko'rsatiladi va izohi navbatma-navbat chiqadi. Qism ustiga bosilsa ajratib ko'rsatiladi, modelni barmoq bilan aylantirish mumkin.
  - Mavzuni AI javob oxiridagi `[3D: …]` belgisidan oladi. Belgi bo'lmasa, savoldagi kalit so'zlardan aniqlanadi (o'zbekcha lotin va kirill, ruscha).
- **Qayerda turadi.** 3D kod `web3d/` papkasida: `stage3d.js` — ko'rsatuvchi va portret, `med.js` — tibbiyot modellari, `geo.js` — Beruniy modellari, `real.js` — materiallar va shakllar. Hammasi `static/vendor/stage3d.min.js` ga yig'iladi va faqat kerak bo'lganda yuklanadi. Qayta yig'ish uchun `web3d` papkasida avval `npm install`, keyin `npm run build` buyrug'ini bering.
- **Eski qurilmalar.** Qurilma 3D'ni (WebGL) qo'llamasa yoki "harakatni kamaytirish" sozlamasi yoqilgan bo'lsa, oddiy video va gologramma belgisi ko'rsatiladi.

### Jonli suhbat: Ibn Sino (Simli agenti)

`.env` faylida `SIMLI_API_KEY` va `SIMLI_AGENT_ID` bo'lsa, Ibn Sino tanlanib, 🎙️ tugmasi bosilganda Simli agenti bilan ovozli suhbat boshlanadi. Bunda `SIMLI_AGENT_ID` ga agentning ID'si yozilishi kerak, yuzning face ID'si emas. Standart holatda (`SIMLI_VIDEO=0`) Simli'ning yuzi ko'rsatilmaydi: sahnada Ibn Sinoning o'z portreti turadi va Simli gapirganda gapirish videosiga o'tadi. Yozilgan savollarga avvalgidek matn bilan javob beriladi.

Simli'da Ibn Sino rasmidan yuz yaratilsa, portretning lablari ovozga aniq mos qimirlaydi. Buning uchun Simli hisobida Trinity-2 yuz yaratish limiti bo'lishi kerak. Yaratish taxminan 4 soat oladi:
```
python tools/simli_face.py create tools/ibnsino_simli_face.png
python tools/simli_face.py status     # tayyormi?
python tools/simli_face.py apply      # tayyor yuzni agentga ulash
```
Yuz ulangandan keyin `.env` faylida `SIMLI_VIDEO=1` qiling va serverni qayta ishga tushiring.

Ibn Sinoning jim turish va gapirish videolari yangi portretdan `tools/ibnsino.json` sozlamalari bilan yasalgan (`python tools/animate_portrait.py tools/ibnsino.json`). Eski portret va uning videolari `static/personas/_eski_ibnsino/` papkasida turadi, ularning sozlamalari `tools/ibnsino_eski.json` faylida.

### Jonli ovozli suhbat: Ibn Sino (ElevenLabs agenti)

Ibn Sino tanlanganda unga barcha savollarga ElevenLabs'da yaratilgan agent o'z ovozi bilan jonli javob beradi. Mikrofon tugmasi suhbatni boshlaydi, qayta bosilsa tugatadi. Yozilgan savollar ham agentga boradi va javob ovoz bilan aytiladi. Savollar va javoblar matni chatda chiqadi; alloma gapirayotganda `talk` video ko'rinadi. To'lqinlarning chap tomoni sizning ovozingizni, o'ng tomoni allomaning ovozini ko'rsatadi. Boshqa allomaga o'tilganda yoki "🔄 Yangi" bosilganda suhbat tugaydi. Har bir suhbat bitta savol sifatida limitdan yechiladi.

Sozlash (`.env`):
1. `ELEVENLABS_AGENT_ID=agent_...` — agentning ID'si (elevenlabs.io → Agents → agentingiz).
2. `ELEVENLABS_API_KEY=...` — tavsiya etiladi. Bu holda agent sozlamalarida (**Security**) autentifikatsiyani yoqing: sayt har bir suhbat uchun serverdan bir martalik token oladi, kalit brauzerga chiqmaydi va agentingizdan boshqa saytlar foydalana olmaydi. Kalitsiz ishlatilsa, agent ochiq bo'lishi va sayt manzili **Allowlist**'ga qo'shilishi kerak.
3. Serverni qayta ishga tushiring. Konsolda `Jonli ovoz: Ibn Sino — ElevenLabs agenti` yozuvi chiqadi.

Agentning ovozi, tili, ko'rsatmalari (prompt), bilim bazasi va suhbatning eng uzun davomiyligi ElevenLabs saytida sozlanadi. ElevenLabs suhbat daqiqalari uchun haq oladi, shuning uchun eng uzun davomiylikni cheklab qo'ying (masalan, 5 daqiqa). Jonli suhbat ham faqat **https://** manzilda yoki kompyuterning o'zida (`localhost`) ishlaydi. Kutubxona saytning ichida turadi (`static/vendor/`), uni internetdagi boshqa manzildan yuklash shart emas.

## 4. Internetga chiqarish (5 kun 24/7 uchun)

> **Muhim:** sayt **https://** manzilda ochilishi kerak. Oddiy `http://IP:8000` orqali kirilsa, brauzer mikrofonni bermaydi va ovoz bilan savol berish ishlamaydi.

**A variant: VPS va Cloudflare tunnel** (eng ishonchli, oyiga taxminan $5). Ubuntu serverda:
```
sudo apt update && sudo apt install -y python3-pip python3-venv
cd /opt/alloma_ai
python3 -m venv venv && venv/bin/pip install -r requirements.txt
cp .env.example .env && nano .env      # kalitni yozing
```
Server qulasa yoki qayta yuklansa, sayt o'zi qayta ishga tushishi uchun `/etc/systemd/system/alloma.service` faylini yarating:
```
[Unit]
Description=Alloma AI
After=network.target

[Service]
WorkingDirectory=/opt/alloma_ai
ExecStart=/opt/alloma_ai/venv/bin/python app.py
Environment=HOST=127.0.0.1
Restart=always

[Install]
WantedBy=multi-user.target
```
```
sudo systemctl enable --now alloma
cloudflared tunnel --url http://localhost:8000
```
Chiqqan `https://....trycloudflare.com` manzili uchun QR-kod yasab, taqdimotga qo'ying. Doimiy manzil kerak bo'lsa, o'z domeningizni Caddy (`caddy reverse-proxy --from sizning-domen.uz --to localhost:8000`) yoki nomli Cloudflare tunnel bilan ulang.

**B variant: o'z kompyuteringizdan** (bepul, lekin kompyuter 5 kun o'chmasligi kerak). `python app.py` ni ishga tushiring, keyin boshqa oynada:
```
cloudflared tunnel --url http://localhost:8000
```
Chiqqan `https://....trycloudflare.com` manzilini ulashing. `cloudflared` dasturi Cloudflare saytidan bepul yuklanadi.

Proksi (cloudflared, Caddy, nginx) shu kompyuterda ishlasa, sayt har bir o'quvchining haqiqiy IP manzilini o'zi aniqlaydi. Boshqa sozlash shart emas.

> Bepul hostinglarning ko'pi (masalan, Render'ning bepul tarifi) foydalanilmaganda "uxlab qoladi", shuning uchun 24/7 uchun mos emas.

## 5. Sozlamalar (`.env` fayli)

| Kalit | Ma'nosi | Standart qiymat |
|---|---|---|
| `GEMINI_API_KEY` | Bepul Gemini kaliti (yoki `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`) | — |
| `PROVIDER` | Bir nechta kalit bo'lsa, majburan tanlash: `gemini`, `openai`, `anthropic` | avtomatik |
| `MODEL` | AI modeli. Vergul bilan bir nechtasini yozish mumkin: birinchisi band bo'lsa yoki limiti tugasa, keyingisiga o'tiladi | Gemini: `gemini-flash-lite-latest,gemini-3.5-flash-lite,gemini-flash-latest`, OpenAI: `gpt-4.1-mini`, Claude: `claude-haiku-5-5` |
| `REASONING_EFFORT` | Fikrlash darajasi (Gemini va gpt-5/o-seriya): `minimal`, `low`, `medium` | Gemini: `low` |
| `ECONOMY` | `1` bo'lsa, alloma tanlanganda mavzuni aniqlash uchun alohida so'rov yuborilmaydi (bepul limitni tejaydi) | Gemini: `1`, boshqalar: `0` |
| `LIMIT_PER_USER` | Bir kishiga savollar soni | 500 |
| `LIMIT_PER_IP` | Bitta tarmoqdan savollar soni | 2000 |
| `LIMIT_PER_DAY` | Butun sayt bo'yicha kunlik savollar (xarajat chegarasi) | 5000 |
| `RATE_PER_MIN` | Bitta IP'dan daqiqasiga savollar | 12 |
| `MAX_TOKENS` | Javob uzunligi chegarasi | 1000 |
| `LOG_QUESTIONS` | Savollar matnini saqlash (`0` bo'lsa, faqat sonlar hisoblanadi) | 1 |
| `TRUST_PROXY` | Proksi boshqa kompyuterda bo'lsa `1` (8000-port tashqaridan yopiq bo'lishi shart) | 0 |

Gemini'ning bepul tarifida pul sarflanmaydi. Pullik provayder ishlatsangiz, xarajatni nazorat qilish uchun uning sozlamalarida oylik limit qo'ying, masalan $10. OpenAI'da bu Settings → Limits bo'limida qilinadi. `gpt-4.1-mini` bilan bitta savol taxminan $0.001 turadi.

Bepul limitni tejash bo'yicha: avtomatik rejimda bitta savol 2 ta AI so'rovini sarflaydi (fanni aniqlash va javob). Alloma tanlangan bo'lsa yoki "Soddaroq tushuntir" kabi tugmalar bosilsa, 1 ta so'rov sarflanadi.

## 6. Yangi alloma qo'shish

`personas.py` faylidagi `PERSONAS` ga yangi yozuv qo'shing (masalan, `navoiy`). Kerakli maydonlar: guruh, ism, fan, `fields` (tahlil uchun fan kalit so'zlari), rang, salomlashuv va `prompt`. Saytni qayta ishga tushirganingizda alloma avtomatik paydo bo'ladi. `static/index.html` dagi `SAMPLES` (namuna savollar) va `NAV_ICON` (menyu belgisi) ro'yxatlariga ham qo'shing, rasmini esa `static/personas/` papkasiga qo'ying.

## 7. Demo ssenariysi (3 daqiqa)

1. Muammo: "Qishloqdagi o'quvchida yaxshi ustoz yo'q."
2. Avtomatik rejimda "Algebra nima?" deb so'rang. Ekranda "Fan: Matematika → Al-Xorazmiy jonlandi" chiqadi.
3. "Nega yulduzlar miltillaydi?" deb so'rang, Mirzo Ulug'bek jonlanadi. "Hadis ilmida isnod nima?" deb so'rasangiz, Imom Termiziy javob beradi.
4. "📝 Menga test ber" tugmasini bosib, savollarga javob yozing. AI javoblarni tekshiradi.
5. Hakamlarga QR-kodni ko'rsating, ular o'z telefonida sinab ko'rishadi.
6. Oxirida `/api/stats` sahifasini ochib, nechta savol berilganini ko'rsating.

## Diniy mavzular haqida

Imom Termiziy personaji faqat hadis ilmining tarixi va usullarini o'rgatadi. Fatvo yoki diniy hukm bermaydi va bunday savollarda malakali imomga murojaat qilishni maslahat beradi. Hadis matnlarini so'zma-so'z keltirmaydi. Taqdimotdan oldin bu personajni diniy bilimi bor odam bilan tekshirib chiqing.

## Xavfsizlik

- `.env` faylini hech kimga bermang va GitHub'ga yuklamang.
- API kalit faqat serverda saqlanadi, brauzerga yuborilmaydi.
