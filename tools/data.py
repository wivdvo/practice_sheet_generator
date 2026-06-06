import io
import json

import streamlit as st
from PIL import Image

from tools.config import SESSIONS_DIR, SUBJECTS_DIR

IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def is_image(uploaded_file) -> bool:
    ext = uploaded_file.name.rsplit(".", 1)[-1].lower()
    return ext in IMAGE_EXTENSIONS


def extract_image_text(image) -> str:
    """OCR a PIL Image or Streamlit uploaded file to plain text."""
    try:
        import pytesseract
    except ImportError:
        raise RuntimeError(
            "pytesseract is not installed. Run: pip install pytesseract\n"
            "Also install Tesseract: brew install tesseract"
        )
    if not isinstance(image, Image.Image):
        image = Image.open(io.BytesIO(image.read()))
    text = pytesseract.image_to_string(image).strip()
    if not text:
        raise RuntimeError(
            "No text could be extracted from the image. "
            "Make sure Tesseract is installed: brew install tesseract"
        )
    return text


def load_subjects() -> list[dict]:
    SUBJECTS_DIR.mkdir(parents=True, exist_ok=True)
    subjects = []
    for json_file in sorted(SUBJECTS_DIR.glob("*.json")):
        try:
            with open(json_file) as f:
                subject = json.load(f)
            if subject.get("enabled", True):
                subjects.append(subject)
        except Exception as e:
            st.warning(f"Could not load subject '{json_file.name}': {e}")
    return sorted(subjects, key=lambda s: s.get("order", 999))


def load_sessions() -> list[dict]:
    SESSIONS_DIR.mkdir(exist_ok=True)
    sessions = []
    for f in sorted(SESSIONS_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            with open(f) as fh:
                sessions.append(json.load(fh))
        except Exception:
            pass
    return sessions


def save_session(session: dict) -> None:
    SESSIONS_DIR.mkdir(exist_ok=True)
    path = SESSIONS_DIR / f"{session['session_id']}.json"
    with open(path, "w") as f:
        json.dump(session, f, indent=2)


def delete_session(session_id: str) -> None:
    path = SESSIONS_DIR / f"{session_id}.json"
    if path.exists():
        path.unlink()


def extract_text(uploaded_file) -> str:
    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(uploaded_file.read()))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return uploaded_file.read().decode("utf-8", errors="replace")
