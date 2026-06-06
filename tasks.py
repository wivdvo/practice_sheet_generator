"""Invoke tasks for Study Question Generator."""

import os
import sys
import platform
from pathlib import Path
from invoke import task

VENV_DIR = Path(".venv")
PYTHON = str(VENV_DIR / "bin" / "python") if platform.system() != "Windows" else str(VENV_DIR / "Scripts" / "python.exe")
PIP = str(VENV_DIR / "bin" / "pip") if platform.system() != "Windows" else str(VENV_DIR / "Scripts" / "pip.exe")


@task
def setup(ctx):
    """Create virtual environment and install dependencies."""
    print("🔧 Setting up project...")

    # Create virtual environment
    print("📦 Creating virtual environment...")
    ctx.run(f"{sys.executable} -m venv {VENV_DIR}")

    # Upgrade pip
    print("📦 Upgrading pip...")
    ctx.run(f"{PIP} install --upgrade pip setuptools wheel")

    # Install requirements
    print("📦 Installing dependencies...")
    ctx.run(f"{PIP} install -r requirements.txt")

    print("✅ Setup complete!")
    print("\nNext steps:")
    print("1. Configure your API key in .env file")
    print("   cp .env.example .env")
    print("   # Edit .env and add your DEEPSEEK_API_KEY")
    print("\n2. Run the app with:")
    print("   invoke run")


@task
def run(ctx):
    """Start the virtual environment and run the Streamlit app."""
    if not VENV_DIR.exists():
        print("❌ Virtual environment not found!")
        print("   Run 'invoke setup' first to create it.")
        sys.exit(1)

    print("🚀 Starting Study Question Generator...")
    streamlit = str(VENV_DIR / "bin" / "streamlit") if platform.system() != "Windows" else str(VENV_DIR / "Scripts" / "streamlit.exe")
    ctx.run(f"{streamlit} run app.py")


@task
def clean(ctx):
    """Remove virtual environment and cache files."""
    print("🧹 Cleaning up...")
    import shutil

    if VENV_DIR.exists():
        print(f"   Removing {VENV_DIR}...")
        shutil.rmtree(VENV_DIR)

    # Remove Python cache
    for cache_dir in Path(".").rglob("__pycache__"):
        print(f"   Removing {cache_dir}...")
        shutil.rmtree(cache_dir)

    print("✅ Cleanup complete!")
