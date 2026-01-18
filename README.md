# Telegram Bot Deployment Guide

## Prerequisites

- Python 3.10+
- OpenAI API Key
- Telegram Bot Token
- Google Service Account Credentials (JSON)


## Structure

- `main.py`: Entry point
- `bot/`: Handlers and bot logic
- `services/`: Business logic (RAG, Transcription, etc.)
- `config.py`: Configuration
- `scripts/debug/`: Debugging tools

## Local Run

1. **Install dependencies:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   Create a `.env` file with the following:
   ```ini
   TELEGRAM_BOT_API=your_token
   OPENAI_API_KEY=your_key
   GOOGLE_SERVICE_ACCOUNT_JSON=path/to/service_account.json
   GOOGLE_DRIVE_FILE_ID=your_file_id
   ```

3. **Run:**
   ```bash
   python main.py
   ```

## Server Deployment (VPS with Systemd)

1. Use the provided service file in `deployment/tg_bot.service`.
2. Edit paths in the service file to match your server setup.
3. Copy to `/etc/systemd/system/`:
   ```bash
   sudo cp deployment/tg_bot.service /etc/systemd/system/tg_bot.service
   sudo systemctl daemon-reload
   sudo systemctl enable tg_bot
   sudo systemctl start tg_bot
   ```

## Docker / PasS (Heroku/Railway)

- `Procfile` is included for platform-as-a-service deployments.
- Ensure environment variables are set in the platform's dashboard.
