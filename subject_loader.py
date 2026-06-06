import json
import os
from pathlib import Path
from typing import Dict, List

def load_subjects() -> Dict[str, dict]:
    """Load all subject configurations from ./config/subjects/ directory."""
    subjects = {}
    config_dir = Path("config/subjects")

    if not config_dir.exists():
        return subjects

    for json_file in sorted(config_dir.glob("*.json")):
        try:
            with open(json_file, "r") as f:
                config = json.load(f)
                if config.get("enabled", True):
                    subjects[config["id"]] = config
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error loading {json_file}: {e}")

    return dict(sorted(subjects.items(), key=lambda x: x[1].get("order", 999)))

def get_subject(subject_id: str) -> dict:
    """Get a specific subject configuration."""
    subjects = load_subjects()
    return subjects.get(subject_id)

def get_subject_names() -> List[tuple]:
    """Get list of (id, name) tuples for dropdown."""
    subjects = load_subjects()
    return [(sid, s["name"]) for sid, s in subjects.items()]

def get_default_subject() -> str:
    """Get the default subject (first enabled subject by order)."""
    subjects = load_subjects()
    if subjects:
        return list(subjects.keys())[0]
    return "mathematics"
