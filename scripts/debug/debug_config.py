
from config import config
import os

print(f"API KEY: {config.OPENAI_API_KEY[:10]}... (len={len(config.OPENAI_API_KEY) if config.OPENAI_API_KEY else 0})")
print(f"BASE URL: {config.OPENAI_BASE_URL}")
print(f"ENV KEY: {os.getenv('OPEN_AI_API_KEY')}")
