from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_FOLDER = BASE_DIR / "uploads"
REPORT_FOLDER = BASE_DIR / "reports"
GENERATED_FOLDER = BASE_DIR / "app" / "static" / "generated"

MAX_FILE_SIZE = 20 * 1024 * 1024
ALLOWED_EXTENSIONS = {"xlsx", "xls"}
SECRET_KEY = "change-this-secret-key"