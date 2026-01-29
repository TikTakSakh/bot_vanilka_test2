
import os
import logging
import speech_recognition as sr
import soundfile as sf
from config import config

class TranscriptionService:
    def __init__(self):
        self.recognizer = sr.Recognizer()

    async def transcribe(self, file_path: str) -> str:
        if not os.path.exists(file_path):
            logging.error(f"Audio file not found: {file_path}")
            return ""

        wav_path = file_path + ".wav"
        try:
            # Convert OGG (Telegram default) to WAV using soundfile
            logging.info(f"Converting {file_path} to WAV using soundfile...")
            data, samplerate = sf.read(file_path)
            sf.write(wav_path, data, samplerate)
            
            # Use Google Web Speech API
            logging.info("Transcribing via Google Web Speech API...")
            with sr.AudioFile(wav_path) as source:
                audio_data = self.recognizer.record(source)
                text = self.recognizer.recognize_google(audio_data, language="ru-RU")
                logging.info(f"Transcription result: {text[:50]}...")
                return text

        except sr.UnknownValueError:
            logging.warning("Google Speech Recognition could not understand audio")
            return "Не удалось разобрать речь."
        except sr.RequestError as e:
            logging.error(f"Could not request results from Google Speech Recognition service; {e}")
            return "Ошибка сервиса распознавания речи."
        except Exception as e:
            logging.error(f"Transcription failed: {e}")
            return ""
        finally:
            # Cleanup temporary WAV file
            if os.path.exists(wav_path):
                os.remove(wav_path)

transcription_service = TranscriptionService()
