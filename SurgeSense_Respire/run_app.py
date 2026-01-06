"""
Bootstrap script to run the Streamlit dashboard with minimal friction.

Usage (after creating a Python 3.11 virtualenv and installing deps):
    python run_app.py
"""

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).parent


def ensure_deps() -> None:
    """
    Best-effort check that Streamlit is installed.
    If missing, attempt to install using requirements.txt.
    """
    try:
        import streamlit  # type: ignore  # noqa: F401
        return
    except ImportError:
        print("⚠️  streamlit not found, installing dependencies from requirements.txt...")

    req = ROOT / "requirements.txt"
    if not req.exists():
        print("requirements.txt not found; cannot auto-install packages.")
        return

    cmd = [sys.executable, "-m", "pip", "install", "-r", str(req)]
    try:
        subprocess.check_call(cmd)
    except subprocess.CalledProcessError as exc:
        print("❌ Failed to install dependencies via pip.")
        print(f"Command: {' '.join(cmd)}")
        print(f"Exit code: {exc.returncode}")
        print("Please resolve the error above (often Python version / build tools) and rerun.")


def main() -> None:
    ensure_deps()

    # Run Streamlit dashboard
    cmd = [sys.executable, "-m", "streamlit", "run", "dashboard.py"]
    print(f"🚀 Launching dashboard with: {' '.join(cmd)}")
    subprocess.call(cmd)


if __name__ == "__main__":
    main()


