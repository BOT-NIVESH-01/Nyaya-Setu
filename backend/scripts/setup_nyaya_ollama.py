import os
import sys
import shutil
import subprocess
import urllib.request
import json

OLLAMA_HF_TAG = "hf.co/mradermacher/nyaya-3b-v3-GGUF"
MODEL_ALIAS = "nyaya-3b-v3"
OLLAMA_URL = "http://localhost:11434"

def check_ollama_installed() -> str:
    path = shutil.which("ollama")
    if path:
        return path
    default_win = os.path.expanduser("~\\AppData\\Local\\Programs\\Ollama\\ollama.exe")
    if os.path.exists(default_win):
        return default_win
    return ""

def is_ollama_running() -> bool:
    try:
        req = urllib.request.Request(f"{OLLAMA_URL}/api/tags")
        with urllib.request.urlopen(req, timeout=2) as r:
            return r.status == 200
    except Exception:
        return False

def list_installed_models() -> list:
    try:
        req = urllib.request.Request(f"{OLLAMA_URL}/api/tags")
        with urllib.request.urlopen(req, timeout=2) as r:
            data = json.loads(r.read().decode())
            return [m.get("name", "") for m in data.get("models", [])]
    except Exception:
        return []

def main():
    print("=" * 70)
    print("   LEGAL EVIDENCE AI — OLLAMA & NYAYA-3B-V3 SETUP UTILITY")
    print("=" * 70)

    ollama_bin = check_ollama_installed()
    if not ollama_bin:
        print("[!] Ollama executable was not found.")
        print("    Please install Ollama from https://ollama.com/download")
        return

    print(f"[✓] Found Ollama at: {ollama_bin}")

    if not is_ollama_running():
        print("\n[!] Ollama server is NOT running currently.")
        print("    To start Ollama:")
        print("    1. Open a new terminal and run:  ollama serve")
        print("    OR launch the Ollama desktop application from Windows Start Menu.")
        print("\n    Once started, run this script again or pull the model using the command below.")
    else:
        print(f"[✓] Ollama server is running at {OLLAMA_URL}")
        models = list_installed_models()
        print(f"[i] Installed models in Ollama: {models if models else 'None yet'}")
        
        has_nyaya = any("nyaya" in m.lower() for m in models)
        if has_nyaya:
            print("\n[★] Nyaya-3B model is ALREADY INSTALLED in Ollama!")
            print("    The Legal Evidence AI backend will automatically use it for local inferences.")
            return

    print("\n" + "-" * 70)
    print("HOW TO DOWNLOAD AND RUN NyayaLabs98/nyaya-3b-v3 IN OLLAMA:")
    print("-" * 70)
    print("Run this single command in your PowerShell or Command Prompt:\n")
    print(f"    ollama run {OLLAMA_HF_TAG}")
    print("\nThis downloads the GGUF quantization directly from Hugging Face into Ollama.")
    print("Once downloaded, you can also create a short alias 'nyaya-3b-v3':\n")
    print(f"    ollama create {MODEL_ALIAS} -f Modelfile")
    print("\nEverything in Legal Evidence AI is already wired to automatically detect")
    print("and use this model at runtime!")
    print("=" * 70)

if __name__ == "__main__":
    main()
