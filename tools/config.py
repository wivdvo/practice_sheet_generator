from pathlib import Path

SUBJECTS_DIR = Path("./subjects")
SESSIONS_DIR = Path("./sessions")

MODELS = {
    "DeepSeek v4 Pro": "deepseek-v4-pro",
    "DeepSeek v4 Flash": "deepseek-v4-flash",
}
DEFAULT_MODEL = list(MODELS.values())[0]
