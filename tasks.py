from pathlib import Path
from invoke import task

VENV = Path(__file__).parent / ".venv"
PYTHON = VENV / "bin" / "python"
PIP = VENV / "bin" / "pip"
STREAMLIT = VENV / "bin" / "streamlit"


@task
def setup(c):
    """Install all dependencies into the .venv."""
    c.run(f"{PIP} install -r requirements.txt")


@task
def run(c):
    """Launch the Streamlit study app using the .venv."""
    c.run(f"{STREAMLIT} run app.py")


@task
def run_dev(c):
    """Launch with auto-reload using the .venv."""
    c.run(f"{STREAMLIT} run app.py --server.runOnSave true")

