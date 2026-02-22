import os
import sys

def get_app_root():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    # File is in src/utils/paths.py, so root is two levels up from src/utils/
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE_DIR = get_app_root()
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
ICONS_DIR = os.path.join(ASSETS_DIR, "icons")
DATA_DIR = os.path.join(BASE_DIR, "data")
TRANSCRIPT_DIR = os.path.join(DATA_DIR, "transcript")
OUTPUT_DIR = os.path.join(DATA_DIR, "output")
PROFILE_DIR = os.path.join(DATA_DIR, "profile")

def get_icon_path(filename):
    return os.path.join(ICONS_DIR, filename)

def ensure_dirs():
    for d in [DATA_DIR, TRANSCRIPT_DIR, OUTPUT_DIR, ASSETS_DIR, ICONS_DIR]:
        if not os.path.exists(d):
            os.makedirs(d, exist_ok=True)
