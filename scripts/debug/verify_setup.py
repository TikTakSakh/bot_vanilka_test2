
import sys
import os
import asyncio
from unittest.mock import MagicMock

# Mock config to avoid missing key warnings/errors during import if Env not set
sys.modules['config'] = MagicMock()
sys.modules['config'].config = MagicMock()
sys.modules['config'].config.TELEGRAM_BOT_TOKEN = "TEST_TOKEN"
sys.modules['config'].config.OPENAI_API_KEY = "TEST_KEY" 
# We set keys to strings so checks like `if not key:` pass

print("1. Importing modules...")
try:
    from bot import handlers
    print("   - bot.handlers imported [OK]")
    from services import drive_service
    print("   - services.drive_service imported [OK]")
    from services import rag_service
    print("   - services.rag_service imported [OK]")
except ImportError as e:
    print(f"   [FAIL] Import Error: {e}")
    sys.exit(1)

print("2. Checking Service Initialization...")
try:
    # We expect them to initialize but maybe log warnings since keys are mocks
    ds = drive_service.drive_service
    print("   - DriveService initialized [OK]")
    rs = rag_service.rag_service
    print("   - RagService initialized [OK]")
except Exception as e:
    print(f"   [FAIL] Service Init Error: {e}")
    sys.exit(1)

print("\nSUCCESS: All components imported and initialized.")
