#!/usr/bin/env python3
"""Backend startup script."""

import sys
import os
from pathlib import Path

# Add src directory to Python path
backend_dir = Path(__file__).parent
src_dir = backend_dir / "src"
sys.path.insert(0, str(src_dir))

# Now run uvicorn
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "textbook_agent.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
