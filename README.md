# Telegram Bot "Vanilka"

Administrative bot for the "Vanilka" bento-cake shop. Handles user queries using RAG (Retrieval Augmented Generation) with data from Google Drive.

## System Requirements

- **CPU**: 1 vCPU (minimum), 2 vCPU (recommend)
- **RAM**: 1 GB (minimum), 2 GB+ (recommended)
- **OS**: Ubuntu 20.04 / 22.04 LTS (recommended)
- **Python**: 3.10 or higher

## Local Development

1. **Clone & Setup:**
   ```bash
   git clone <your-repo>
   ssh root@193.68.89.160
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configuration:**
   Create a `.env` file (see `.env.example` or below):
   ```ini
   TELEGRAM_BOT_API=your_token
   OPENAI_API_KEY=your_key
   # Google Auth
   GOOGLE_SERVICE_ACCOUNT_JSON=service_account.json
   GOOGLE_DRIVE_FILE_ID=your_file_id
   ```

3. **Run:**
   ```bash
   python main.py
   ```

---

## 🚀 VPS Deployment Guide (Detailed)

Follow these steps to deploy on a fresh Ubuntu server.

### 1. Protect & Update Server
Connect to your server via SSH.
```bash
ssh root@your-server-ip
```

Update system packages:
```bash
apt update && apt upgrade -y
apt install python3-pip python3-venv git -y
```

### 2. Copy Code to Server
You can either `git clone` your repo or copy files from your local machine.
We will use `/opt/tg_bot` as the directory.

```bash
mkdir -p /opt/tg_bot
cd /opt/tg_bot
```

**Option A: Git Clone (Recommended)**
```bash
git clone https://github.com/your/repo.git .
```

**Option B: Copy from Local (using scp)**
Run this **on your local computer**:
```bash
# Copy all files excluding venv and cache
scp -r . root@your-server-ip:/opt/tg_bot
```

### 3. Setup Environment
Go to the bot directory on the server:
```bash
cd /opt/tg_bot
```

Create virtual environment and install dependencies:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Configuration
1. **Upload your Google Credentials JSON** to `/opt/tg_bot/service_account.json` (using SCP or Nano).
2. **Create .env file**:
   ```bash
   nano .env
   ```
   Paste your variables:
   ```ini
   TELEGRAM_BOT_API=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
   OPENAI_API_KEY=sk-proj-...
   GOOGLE_SERVICE_ACCOUNT_JSON=service_account.json
   GOOGLE_DRIVE_FILE_ID=1A2B3C...
   FAISS_INDEX_PATH=faiss_index
   ```
   Save (Ctrl+O, Enter) and Exit (Ctrl+X).

### 5. Setup Systemd (Auto-start)
We need to tell Linux to run this bot in the background and restart it if it crashes.

1. **Edit the Service File**:
   If you uploaded the code, there is a `deployment/tg_bot.service` file.
   Open it to check paths:
   ```bash
   nano deployment/tg_bot.service
   ```
   Ensure:
   - `WorkingDirectory=/opt/tg_bot`
   - `ExecStart=/opt/tg_bot/.venv/bin/python main.py`
   - `EnvironmentFile=/opt/tg_bot/.env`
   - `User=root` (or your user)

2. **Enable the Service**:
   ```bash
   cp deployment/tg_bot.service /etc/systemd/system/tg_bot.service
   systemctl daemon-reload
   systemctl enable tg_bot
   systemctl start tg_bot
   ```

### 6. Verify & Monitor
Check if it's running:
```bash
systemctl status tg_bot
```

View logs (real-time):
```bash
journalctl -u tg_bot -f
```

### Troubleshooting
- **Bot keeps stopping?** Check logs: `journalctl -u tg_bot -n 50`.
- **Permission errors?** Ensure `User` in service file matches owner of files (e.g., `root`).

## PM2 Deployment (Alternative)

If you prefer `pm2` (Node.js Process Manager) over systemd:

1. **Install PM2 globally:**
   ```bash
   npm install pm2 -g
   ```

2. **Configure:**
   An `ecosystem.config.js` file is included in the project. It is configured to use the `.venv` python interpreter.
   Ensure you are in the project directory (`/opt/tg_bot`).

3. **Start:**
   ```bash
   pm2 start ecosystem.config.js
   ```

4. **Monitor:**
   ```bash
   pm2 logs tg-bot
   pm2 status
   ```

**Common PM2 Issues:**
- **ModuleNotFound**: Usually means PM2 is using the system python instead of your venv. The provided `ecosystem.config.js` sets `interpreter: "./.venv/bin/python3"` to fix this.
- **No Logs**: Python buffers output. The config sets `PYTHONUNBUFFERED: "1"` to fix this.
