# Random Name Bot

Telegram orqali ismlar ro'yxatini boshqarish, tasodifiy tanlash va guruhlarga ajratish uchun bot.

## Sozlash

```powershell
cd C:\Users\User\OneDrive\Desktop\random_bot
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` ichiga [BotFather](https://t.me/BotFather) dan olingan tokenni yozing:

```dotenv
BOT_TOKEN=123456789:example
DATA_FILE=names_data.json
```

Botni ishga tushirish:

```powershell
py main.py
```

## Render'da 24/7 ishga tushirish

1. GitHub repo'dan [Render Dashboard](https://dashboard.render.com/)ga kiring.
2. **New** -> **Blueprint** ni tanlang.
3. `Fayoziddin2407/random_bot` repositorysini ulang.
4. Deploydan oldin `BOT_TOKEN` env qiymatini o‘z tokeningiz bilan kiriting.
5. Deploy tugallangandan keyin bot Render worker sifatida kompyuter o‘chsa ham ishlaydi.

`DATA_FILE=names_data.json` Render filesystemida saqlanadi. Bepul Render worker restart bo‘lsa,
bu fayldagi ma'lumotlar yo‘qolishi mumkin. Xavfsiz doimiy saqlash uchun keyinchalik PostgreSQL
qoshish tavsiya qilinadi.
