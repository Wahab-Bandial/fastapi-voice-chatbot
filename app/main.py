# app/main.py

import os
import shutil
import tempfile

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

import whisper
import pyttsx3

from app.database import SessionLocal
from app.crud import get_company_data
from app.memory import get_memory, reset_memory
from app.llm import get_groq_response

app = FastAPI()

# ---------------- Directories ----------------
BASE_DIR = os.path.dirname(__file__)
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
AUDIO_REPLY_DIR = os.path.join(BASE_DIR, "audio_replies")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(AUDIO_REPLY_DIR, exist_ok=True)

# ---------------- Load Whisper ONCE ----------------
whisper_model = whisper.load_model("small")

# ---------------- DB Dependency ----------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------- SAFE TTS FUNCTION ----------------
def text_to_speech(text: str, output_path: str):
    """
    Create a NEW pyttsx3 engine per request (critical fix)
    """
    engine = pyttsx3.init()
    engine.setProperty("rate", 170)
    engine.setProperty("volume", 1.0)

    engine.save_to_file(text, output_path)
    engine.runAndWait()
    engine.stop()

# ---------------- Voice Chat Endpoint ----------------
@app.post("/voice-chat")
def voice_chat(
    company_id: str = Form(...),
    audio_file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    company_id = company_id.upper()

    record = get_company_data(db, company_id)
    if not record:
        raise HTTPException(status_code=404, detail="Invalid company_id")

    # ---- Save uploaded audio temporarily ----
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        shutil.copyfileobj(audio_file.file, tmp)
        tmp_audio_path = tmp.name

    # ---- Transcribe audio ----
    transcription = whisper_model.transcribe(tmp_audio_path)
    user_text = transcription["text"].strip()

    # ---- Remove temp input audio ----
    os.remove(tmp_audio_path)

    # ---- Conversation memory ----
    memory = get_memory(company_id)
    memory.append({"role": "user", "content": user_text})

    # ---- LLM Response ----
    response_text = get_groq_response(memory, company_id=company_id, db=db)
    memory.append({"role": "assistant", "content": response_text})

    # ---- Text → Voice (SAFE) ----
    reply_audio_path = os.path.join(
        AUDIO_REPLY_DIR, f"{company_id}_reply.wav"
    )

    text_to_speech(response_text, reply_audio_path)

    return {
        "company_id": company_id,
        "user_text": user_text,
        "assistant_text": response_text,
        "assistant_audio_path": reply_audio_path,
    }

# ---------------- Reset Memory ----------------
@app.post("/reset/{company_id}")
def reset_conversation(company_id: str):
    reset_memory(company_id.upper())
    return {"status": "conversation reset"}
