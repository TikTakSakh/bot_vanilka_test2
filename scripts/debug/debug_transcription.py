
import asyncio
import os
import io
import requests
from services.transcription_service import transcription_service

async def test_transcription():
    print("Testing Transcription Service...")
    
    # Download a sample audio file (short speech)
    # Using a reliable test sample
    url = "https://github.com/rafaelreis-hotmart/Audio-Sample-files/raw/master/sample.ogg" 
    # If this fails, we'll try another or fail gracefully
    
    file_name = "test_voice.ogg"
    
    print(f"Downloading sample from {url}...")
    try:
        resp = requests.get(url)
        if resp.status_code == 200:
            with open(file_name, "wb") as f:
                f.write(resp.content)
            print("Download complete.")
        else:
            print(f"Failed to download: {resp.status_code}")
            return
    except Exception as e:
        print(f"Download error: {e}")
        return

    models_to_test = [
        "google/gemini-2.5-flash-lite-preview-09-2025",
        "google/gemini-2.0-flash-lite-001"
    ]

    import base64
    with open(file_name, "rb") as audio_file:
         audio_data = base64.b64encode(audio_file.read()).decode("utf-8")

    for model in models_to_test:
        print(f"\n--- Testing model: {model} ---")
        try:
             # Using multimodal chat format
            response = await transcription_service.client.chat.completions.create(
                model=model,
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
            print(f"SUCCESS: {text}")
        except Exception as e:
            print(f"FAILED {model}: {e}")
    
    if os.path.exists(file_name):
        os.remove(file_name)

if __name__ == "__main__":
    asyncio.run(test_transcription())
