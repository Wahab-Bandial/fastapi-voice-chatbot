import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
import requests
import tempfile
import time

# ---------------- CONFIG ----------------
SAMPLE_RATE = 16000
CHANNELS = 1
SILENCE_THRESHOLD = 0.01   # lower = more sensitive
SILENCE_SECONDS = 2        # stop after 2 sec silence
API_URL = "http://127.0.0.1:8000/voice-chat"
# --------------------------------------

def record_audio():
    print("\n🎤 Speak now... (recording will stop after silence)\n")

    frames = []
    silence_time = 0
    block_size = 1024

    def callback(indata, frames_count, time_info, status):
        nonlocal silence_time
        frames.append(indata.copy())

        rms = np.sqrt(np.mean(indata**2))
        if rms < SILENCE_THRESHOLD:
            silence_time += frames_count / SAMPLE_RATE
        else:
            silence_time = 0

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        blocksize=block_size,
        callback=callback
    ):
        while silence_time < SILENCE_SECONDS:
            sd.sleep(100)

    print("🛑 Recording stopped.")
    return np.concatenate(frames, axis=0)


def main():
    company_id = input("Enter Company ID: ").strip().upper()

    audio_data = record_audio()

    # Save audio to temp WAV
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        write(tmp.name, SAMPLE_RATE, audio_data)
        audio_path = tmp.name

    print("📤 Sending audio to chatbot...\n",audio_path)

    with open(audio_path, "rb") as f:
        files = {
            "audio_file": ("voice.wav", f, "audio/wav")
        }
        data = {
            "company_id": company_id
        }
        response = requests.post(API_URL, files=files, data=data)
        
    if response.status_code != 200:
        print("❌ Error:", response.text)
        return

    result = response.json()

    print("🗣 You said:")
    print(result["user_text"])

    print("\n🤖 Assistant:")
    print(result["assistant_text"])


if __name__ == "__main__":
    main()
