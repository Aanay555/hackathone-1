#!/usr/bin/env python3
"""Backend startup script (DEVELOPMENT MODE - PostgreSQL only)."""

import sys
import os
from pathlib import Path

# Add src directory to Python path
backend_dir = Path(__file__).parent
src_dir = backend_dir / "src"
sys.path.insert(0, str(src_dir))

# Load development environment
from dotenv import load_dotenv
env_file = backend_dir / ".env.development"
if env_file.exists():
    load_dotenv(env_file)
    print(f"[OK] Loaded environment from {env_file}")
else:
    print(f"[WARN] {env_file} not found, using defaults")

# Now run uvicorn with development main
import uvicorn

if __name__ == "__main__":
    print("\n" + "="*60)
    print("TEXTBOOK BACKEND - DEVELOPMENT MODE")
    print("="*60)
    print("[OK] PostgreSQL: REQUIRED")
    print("[X] Redis: Disabled")
    print("[X] Qdrant: Disabled")
    print("[X] RAG Search: Disabled")
    print("\nAPI Documentation: http://localhost:8000/docs")
    print("="*60 + "\n")

    uvicorn.run(
        "textbook_agent.main_dev:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
