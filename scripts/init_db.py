from pathlib import Path
import sys

# Ensure project root is importable even when run from scripts/ directory.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app
from app.extensions import db
from app.seed import seed_initial_data

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()
    seed_initial_data()
    print("SQLite database initialized with admin + 8 employees + scenarios/questions.")
