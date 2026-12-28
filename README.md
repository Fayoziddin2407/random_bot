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
