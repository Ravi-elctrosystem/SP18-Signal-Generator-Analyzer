"""Start only the local SP18 application. No Git operations or cloud deployment."""
from pathlib import Path
import hashlib
import importlib.metadata
import os
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parent
PYTHON = sys.executable
HOST = "127.0.0.1"


def run_module(*args):
    subprocess.run([PYTHON, "-m", *args], cwd=ROOT, check=True)


def setup():
    req = ROOT / "requirements.txt"
    stamp = Path(sys.prefix) / ".sp18-installed"
    digest = hashlib.sha256(req.read_bytes()).hexdigest()
    def installed(line):
        name, sep, version = line.partition("==")
        try:
            return bool(sep) and importlib.metadata.version(name) == version
        except importlib.metadata.PackageNotFoundError:
            return False

    print("[2/4] Checking packages...")
    if (stamp.exists() and stamp.read_text() == digest
            and all(installed(line) for line in req.read_text().splitlines() if line.strip())):
        print("Dependencies already installed.")
        return
    print("Installing packages into this folder's .venv. Internet required.")
    run_module("pip", "install", "--disable-pip-version-check", "-r", str(req))
    stamp.write_text(digest)


def get_port():
    for port in range(8501, 8531):
        with socket.socket() as sock:
            try:
                sock.bind((HOST, port))
                return port
            except OSError:
                continue
    raise RuntimeError("No free local port from 8501 through 8530. Close old SP18 windows.")


def open_page(url):
    for key in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        if os.getenv(key):
            chrome = Path(os.environ[key]) / "Google/Chrome/Application/chrome.exe"
            if chrome.is_file():
                try:
                    subprocess.Popen([str(chrome), url])
                    return
                except OSError:
                    pass
    try:
        webbrowser.open(url)
    except Exception:
        print("Open the printed address manually.")


def serve():
    port = get_port()
    url = f"http://{HOST}:{port}"
    print("[4/4] Starting locally at", url)
    proc = subprocess.Popen([PYTHON, "-m", "streamlit", "run", "app.py",
        "--server.address", HOST, "--server.port", str(port),
        "--server.headless", "true", "--browser.gatherUsageStats", "false"], cwd=ROOT)
    try:
        local = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _ in range(120):
            if proc.poll() is not None:
                raise RuntimeError("Streamlit exited during startup. Check its message above.")
            try:
                with local.open(url + "/_stcore/health", timeout=1) as response:
                    if response.status == 200:
                        break
            except OSError:
                pass
            time.sleep(.5)
        else:
            raise RuntimeError("Server did not respond. Close other SP18 windows and retry.")
        print("Open", url, "and keep this window open. Press Ctrl+C to stop.")
        open_page(url)
        if proc.wait():
            raise RuntimeError("Streamlit stopped with an error.")
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait()


if __name__ == "__main__":
    try:
        if sys.prefix == sys.base_prefix or sys.version_info[:2] != (3,12):
            raise RuntimeError("Use START_SP18.bat in a fresh extraction with Python 3.12.")
        setup()
        print("[3/4] Running the SP18 tests...")
        run_module("pytest", "-q", "tests")
        serve()
    except KeyboardInterrupt:
        print("SP18 stopped.")
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print("Startup error:", exc)
        sys.exit(1)
