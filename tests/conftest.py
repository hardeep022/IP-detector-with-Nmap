import sys
from pathlib import Path

# Automatically ensure backend folder is in Python path for test discovery
backend_dir = Path(__file__).resolve().parent.parent / "backend"
if backend_dir.exists() and str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))
