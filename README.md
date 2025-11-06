# Flower Shop Bot (Telegram, Python)

A Telegram bot for a flower shop built with **python-telegram-bot**, **SQLite**, and **pandas**.  
Features include catalog browsing, cart management, checkout flow, and basic analytics via SQL/CSV.

## Tech stack

- Python, python-telegram-bot ≥ 20
- SQLite (simple file DB)
- pandas (optional analytics utilities)
- dotenv for configuration

## Run locally

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # fill BOT_TOKEN, ADMIN_ID, etc.
python bot.py
```

> Never commit real secrets; keep `.env` locally.

## Repository layout

```
flower-shop-bot-backend/
├─ backend/
│  ├─ bot.py
│  ├─ database.py
│  ├─ database_utils.py
│  ├─ keyboards.py
│  ├─ products.py
│  ├─ requirements.txt
│  └─ .env.example
├─ images/
│  └─ RENAME_IMAGES_CHECKLIST.txt
└─ .gitignore
```

---

# Flower Shop Bot (Telegram, Python)

Телеграм-бот для квіткового магазину на **python-telegram-bot**, збереженням у **SQLite** та мінімальною аналітикою на **pandas**.  
Функціонал: перегляд каталогу, кошик, оформлення замовлення, прості SQL/CSV-запити.

## Технології

- Python, python-telegram-bot ≥ 20
- SQLite (файлова БД)
- pandas (опційна аналітика)
- dotenv для конфігурації

## Як запустити локально

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # заповни BOT_TOKEN, ADMIN_ID тощо
python bot.py
```

> Секрети не коміть: `.env` тримай локально.

## Структура

```
flower-shop-bot-backend/
├─ backend/ (код бота)
├─ images/  (зображення товарів; звір назви з products.py)
└─ .gitignore
```
