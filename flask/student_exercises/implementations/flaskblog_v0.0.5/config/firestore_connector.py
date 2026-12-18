from pathlib import Path

import firebase_admin
from firebase_admin import credentials, firestore

CURR_DIR: Path = Path(__file__).parent
FIRESTORE_CREDS: str = CURR_DIR / "firestore-creds.json"

_cred = credentials.Certificate(FIRESTORE_CREDS)
firebase_admin.initialize_app(_cred)
db = firestore.client()
