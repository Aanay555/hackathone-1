#!/usr/bin/env python3
"""Backend startup script (SQLite Development Mode - No database server required!)."""

import sys
import os
from pathlib import Path

# Add src directory to Python path
backend_dir = Path(__file__).parent
src_dir = backend_dir / "src"
sys.path.insert(0, str(src_dir))

# Load SQLite environment
from dotenv import load_dotenv
env_file = backend_dir / ".env.sqlite"
if env_file.exists():
    load_dotenv(env_file)
    print(f"[OK] Loaded SQLite environment from {env_file}")
else:
    print(f"[WARN] {env_file} not found, using defaults")

# Now run uvicorn with development main
import uvicorn

if __name__ == "__main__":
    print("\n" + "="*70)
    print("TEXTBOOK BACKEND - SQLITE DEVELOPMENT MODE")
    print("="*70)
    print("[OK] SQLite Database: READY (file-based, no server needed)")
    print("[X] PostgreSQL: Not needed")
    print("[X] Redis: Disabled")
    print("[X] Qdrant: Disabled")
    print("[X] RAG Search: Disabled")
    print("\n[INFO] Database file: textbook_dev.db (will be created automatically)")
    print("[INFO] API Documentation: http://localhost:8000/docs")
    print("[INFO] Health Check: http://localhost:8000/health")
    print("="*70 + "\n")

    uvicorn.run(
        "textbook_agent.main_dev:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
