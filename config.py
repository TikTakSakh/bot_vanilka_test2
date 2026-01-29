
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_API")
    # Support both OPENAI_API_KEY and OPEN_AI_API_KEY
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("OPEN_AI_API_KEY")
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL")
    
    # Auto-detect OpenRouter
    if OPENAI_API_KEY and OPENAI_API_KEY.startswith("sk-or-") and not OPENAI_BASE_URL:
        OPENAI_BASE_URL = "https://openrouter.ai/api/v1"
    
    GOOGLE_APPLICATION_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS") # Path or JSON content
    
    _drive_id_raw = os.getenv("GOOGLE_DRIVE_FILE_ID")
    # Extract ID if it's a URL
    if _drive_id_raw and "docs.google.com" in _drive_id_raw:
        try:
            # typical url: .../d/FILE_ID/edit...
            GOOGLE_DRIVE_FILE_ID = _drive_id_raw.split("/d/")[1].split("/")[0]
        except IndexError:
            GOOGLE_DRIVE_FILE_ID = _drive_id_raw
    else:
        GOOGLE_DRIVE_FILE_ID = _drive_id_raw
        
    N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL")

    # FAISS Index Path
    FAISS_INDEX_PATH = "faiss_index"
    
    # Mini App URL (must be HTTPS)
    MINI_APP_URL = os.getenv("MINI_APP_URL")

config = Config()
