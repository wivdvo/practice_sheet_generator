import json
import os
from datetime import datetime
from pathlib import Path
from uuid import uuid4
from typing import Dict, List, Optional

SESSIONS_DIR = Path("sessions")

def ensure_sessions_dir():
    """Create sessions directory if it doesn't exist."""
    SESSIONS_DIR.mkdir(exist_ok=True)

def save_session(
    subject: str,
    topic: str,
    questions: List[Dict],
    session_id: Optional[str] = None,
    difficulty: Optional[str] = None
) -> str:
    """Save a questionnaire session. Returns the session_id."""
    ensure_sessions_dir()

    if not session_id:
        session_id = str(uuid4())

    session_data = {
        "session_id": session_id,
        "subject": subject,
        "topic": topic,
        "difficulty": difficulty,
        "created_at": datetime.now().isoformat(),
        "questions": questions
    }

    filepath = SESSIONS_DIR / f"{session_id}.json"
    with open(filepath, "w") as f:
        json.dump(session_data, f, indent=2)

    return session_id

def load_session(session_id: str) -> Optional[Dict]:
    """Load a saved session."""
    filepath = SESSIONS_DIR / f"{session_id}.json"

    if not filepath.exists():
        return None

    with open(filepath, "r") as f:
        return json.load(f)

def list_sessions() -> List[Dict]:
    """List all saved sessions, ordered by creation date (newest first)."""
    ensure_sessions_dir()

    sessions = []
    for json_file in SESSIONS_DIR.glob("*.json"):
        try:
            with open(json_file, "r") as f:
                data = json.load(f)
                sessions.append({
                    "id": data["session_id"],
                    "subject": data["subject"],
                    "topic": data["topic"],
                    "created_at": data["created_at"]
                })
        except json.JSONDecodeError:
            pass

    sessions.sort(key=lambda x: x["created_at"], reverse=True)
    return sessions

def delete_session(session_id: str) -> bool:
    """Delete a saved session."""
    filepath = SESSIONS_DIR / f"{session_id}.json"
    if filepath.exists():
        filepath.unlink()
        return True
    return False

def append_questions_to_session(session_id: str, new_questions: List[Dict]) -> bool:
    """Add new questions to an existing session."""
    session = load_session(session_id)
    if not session:
        return False

    session["questions"].extend(new_questions)
    filepath = SESSIONS_DIR / f"{session_id}.json"
    with open(filepath, "w") as f:
        json.dump(session, f, indent=2)

    return True
