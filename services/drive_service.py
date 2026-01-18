
import os
import io
import json
import logging
import requests
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from config import config

class DriveService:
    SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
    
    def __init__(self):
        self.creds = None
        self.service = None
        self._authenticate()

    def _authenticate(self):
        try:
            creds_raw = config.GOOGLE_APPLICATION_CREDENTIALS
            if not creds_raw:
                logging.warning("Google Credentials not provided. Drive service disabled.")
                return

            if creds_raw.startswith("AIza"):
                # It's an API Key
                self.service = build('drive', 'v3', developerKey=creds_raw)
                logging.info("Google Drive Service initialized with API Key.")
            elif os.path.exists(creds_raw):
                # It's a file path
                self.creds = service_account.Credentials.from_service_account_file(
                    creds_raw, scopes=self.SCOPES)
                self.service = build('drive', 'v3', credentials=self.creds)
                logging.info("Google Drive Service authenticated with Service Account File.")
            else:
                # Assume it's a JSON string
                try:
                    info = json.loads(creds_raw)
                    self.creds = service_account.Credentials.from_service_account_info(
                        info, scopes=self.SCOPES)
                    self.service = build('drive', 'v3', credentials=self.creds)
                    logging.info("Google Drive Service authenticated with Service Account JSON.")
                except json.JSONDecodeError:
                    logging.error("Invalid Google Credentials format (neither file path, JSON, nor API Key).")
                    return
        except Exception as e:
            logging.error(f"Failed to authenticate with Google Drive: {e}")

    def download_file(self, file_id: str) -> str:
        """Downloads a Google Doc or Text file and returns its content as text."""
        
        # 1. Try Public Download (fastest, no auth needed if public)
        try:
            url = f"https://docs.google.com/document/d/{file_id}/export?format=txt"
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200 and "google.com/accounts" not in resp.url:
                logging.info(f"Downloaded public file via HTTP: {file_id}")
                return resp.text
        except Exception as e:
            logging.warning(f"Public download failed: {e}")

        # 2. Try Authenticated Download
        if not self.service:
            logging.error("Drive service not initialized and public download failed.")
            return ""

        try:
            # Check file metadata
            file = self.service.files().get(fileId=file_id).execute()
            mime_type = file.get('mimeType')
            name = file.get('name')
            
            logging.info(f"Downloading file: {name} ({mime_type})")

            if mime_type == 'application/vnd.google-apps.document':
                # Export Google Doc to text
                request = self.service.files().export_media(fileId=file_id, mimeType='text/plain')
            else:
                # Download other files directly
                request = self.service.files().get_media(fileId=file_id)

            fh = io.BytesIO()
            downloader = MediaIoBaseDownload(fh, request)
            done = False
            while done is False:
                status, done = downloader.next_chunk()
                # logging.info(f"Download {int(status.progress() * 100)}%.")

            fh.seek(0)
            content = fh.read().decode('utf-8')
            return content

        except Exception as e:
            logging.error(f"Error downloading file {file_id}: {e}")
            return ""

drive_service = DriveService()
