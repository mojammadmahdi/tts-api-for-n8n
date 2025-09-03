from flask import Flask, request, jsonify
from google.cloud import texttospeech
import os
import json
import base64

app = Flask(__name__)

# تابعی که کلید JSON رو از متغیر محیطی می‌خونه و فایل موقتی می‌سازه
def setup_gcp_credentials():
    credentials_json = os.getenv("GOOGLE_CREDENTIALS_JSON")
    if not credentials_json:
        raise Exception(" GOOGLE_CREDENTIALS_JSON not set in environment!")

    # تبدیل متن به دیکشنری
    try:
        creds = json.loads(credentials_json)
    except Exception as e:
        raise Exception("Invalid JSON in GOOGLE_CREDENTIALS_JSON") from e

    # ذخیره موقت فایل (Render اجازه نوشتن در /tmp رو داره)
    temp_path = "/tmp/service-account-key.json"
    with open(temp_path, "w") as f:
        json.dump(creds, f)

    # تنظیم متغیر محیطی برای کتابخانه گوگل
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = temp_path

# اول اجرا شه
setup_gcp_credentials()

@app.route('/tts', methods=['POST'])
def tts():
    try:
        text = request.json.get('text', '').strip()
        if not text:
            return jsonify({"error": "No text provided"}), 400

        client = texttospeech.TextToSpeechClient()
        input_text = texttospeech.SynthesisInput(text=text)
        voice = texttospeech.VoiceSelectionParams(
            language_code="en-US",
            name="en-US-Wavenet-D"
        )
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3
        )

        response = client.synthesize_speech(
            input=input_text, voice=voice, audio_config=audio_config
        )

        audio_b64 = base64.b64encode(response.audio_content).decode()

        return jsonify({
            "text": text,
            "audio": audio_b64,
            "encoding": "MP3"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/')
def home():
    return "<h1>TTS API is running!</h1>"

if __name__ == '__main__':
    # Render یا سایر هاست‌ها از متغیر محیطی PORT استفاده می‌کنن
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)
