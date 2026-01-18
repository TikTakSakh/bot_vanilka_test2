
import os
import logging
from openai import AsyncOpenAI
from config import config

class TranscriptionService:
    def __init__(self):
        self.client = None
        self._initialize_client()

    def _initialize_client(self):
        if not config.OPENAI_API_KEY:
            logging.warning("OpenAI API Key missing. Transcription disabled.")
            return

        self.client = AsyncOpenAI(
            api_key=config.OPENAI_API_KEY,
            base_url=config.OPENAI_BASE_URL,
            default_headers={
                "HTTP-Referer": "https://telegram-bot.local",
                "X-Title": "TG Bot"
            }
        )
    
    async def transcribe(self, file_path: str) -> str:
        if not self.client:
            logging.error("Transcription service not initialized.")
            return ""

        try:
            if not os.path.exists(file_path):
                logging.error(f"Audio file not found: {file_path}")
                return ""
            
            logging.info(f"Transcribing file: {file_path} using Multimodal Chat")
            
            import base64
            with open(file_path, "rb") as audio_file:
                 audio_data = base64.b64encode(audio_file.read()).decode("utf-8")
            
            # Using google/gemini-2.5-flash-lite-preview-09-2025 via OpenRouter (Cheap & Multimodal)
            model_id = "google/gemini-2.5-flash-lite-preview-09-2025"
            retries = 2
            backoff = 2
            
            for attempt in range(retries):
                try:
                    response = await self.client.chat.completions.create(
                        model=model_id,
                        messages=[
                            {
                                "role": "user",
                                "content": [
                                    {
                                        "type": "text", 
                                        "text": "Transcribe the following audio file exactly. Output ONLY the transcription text, no other commentary."
                                    },
                                    {
                                        "type": "image_url", 
                                        "image_url": {
                                            "url": f"data:audio/ogg;base64,{audio_data}"
                                        }
                                    }
                                ]
                            }
                        ]
                    )
                    text = response.choices[0].message.content
                    logging.info(f"Transcription result: {text[:50]}...")
                    return text
                except Exception as e:
                    if "429" in str(e) and attempt < retries - 1:
                        logging.warning(f"Rate limit hit for {model_id}, retrying in {backoff}s...")
                        import asyncio
                        await asyncio.sleep(backoff)
                        backoff *= 2
                    else:
                        raise e

        except Exception as e:
            logging.error(f"Transcription failed: {e}")
            return ""

transcription_service = TranscriptionService()
