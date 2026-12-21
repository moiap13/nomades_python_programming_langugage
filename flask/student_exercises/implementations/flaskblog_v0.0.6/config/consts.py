from pathlib import Path

CURR_DIR: Path = Path(__file__).parent
ROOT_DIR: Path = CURR_DIR.parent


UPLOAD_IMG_DIR: Path = ROOT_DIR / "static" / "imgs" / "uploads"
CONFIG_CREDS: Path = CURR_DIR / "creds.json"
