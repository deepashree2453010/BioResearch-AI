
from pathlib import Path
import os
from dotenv import load_dotenv

# --------------------------------------------------
# 1. PROJECT ROOT DIRECTORY
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[1]

# Load local environment variables from .env
load_dotenv(ROOT_DIR / ".env", override=False)


# --------------------------------------------------
# 2. STREAMLIT CLOUD SECRETS CONFIGURATION
# --------------------------------------------------

def load_streamlit_secrets():
    """
    Load configuration from Streamlit Cloud Secrets.

    Local development uses .env.
    Cloud deployment uses st.secrets.

    Existing environment variables take priority.
    """

    secret_keys = (
        "OPENROUTER_API_KEY",
        "OPENROUTER_MODEL",
        "MAX_UPLOAD_MB",
        "MAX_PDF_PAGES",
        "CHUNK_SIZE",
        "CHUNK_OVERLAP",
        "TOP_K",
        "BIORESEARCH_DB_PATH",
        "EMBEDDING_MODEL",
    )

    try:
        import streamlit as st

        for key in secret_keys:
            if key not in os.environ and key in st.secrets:
                os.environ[key] = str(st.secrets[key])

    except (ImportError, FileNotFoundError):
        # Streamlit is unavailable or no local secrets file exists.
        pass


load_streamlit_secrets()


# --------------------------------------------------
# 3. APPLICATION SETTINGS
# --------------------------------------------------

APP_NAME = "BioResearch AI"

APP_VERSION = "1.0.0"

APP_DESCRIPTION = (
    "An AI-powered scientific research assistant "
    "using Retrieval-Augmented Generation."
)


# --------------------------------------------------
# 4. OPENROUTER API CONFIGURATION
# --------------------------------------------------

OPENROUTER_API_KEY = os.getenv(
    "OPENROUTER_API_KEY", ""
).strip()

OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL", "openrouter/free"
).strip()

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

OPENROUTER_TIMEOUT = 45.0

OPENROUTER_MAX_RETRIES = 2


# --------------------------------------------------
# 5. PDF UPLOAD CONFIGURATION
# --------------------------------------------------

MAX_UPLOAD_MB = int(
    os.getenv("MAX_UPLOAD_MB", "10")
)

MAX_PDF_PAGES = int(
    os.getenv("MAX_PDF_PAGES", "150")
)

MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024


# --------------------------------------------------
# 6. TEXT CHUNKING CONFIGURATION
# --------------------------------------------------

CHUNK_SIZE = int(
    os.getenv("CHUNK_SIZE", "900")
)

CHUNK_OVERLAP = int(
    os.getenv("CHUNK_OVERLAP", "150")
)


# --------------------------------------------------
# 7. VECTOR SEARCH CONFIGURATION
# --------------------------------------------------

TOP_K = int(
    os.getenv("TOP_K", "5")
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)


# --------------------------------------------------
# 8. DATABASE CONFIGURATION
# --------------------------------------------------

DB_PATH = Path(
    os.getenv(
        "BIORESEARCH_DB_PATH",
        str(ROOT_DIR / "data" / "bioresearch.sqlite3")
    )
)

# Ensure the database directory exists.
DB_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)


# --------------------------------------------------
# 9. SECURITY CONFIGURATION
# --------------------------------------------------

ALLOWED_FILE_EXTENSIONS = {".pdf"}

ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/x-pdf",
}

MAX_QUESTION_LENGTH = 2000

MAX_CONTEXT_LENGTH = 20000


# --------------------------------------------------
# 10. CONFIGURATION VALIDATION
# --------------------------------------------------

def validate_settings():
    """
    Validate application configuration.
    """

    if MAX_UPLOAD_MB <= 0:
        raise ValueError(
            "MAX_UPLOAD_MB must be greater than zero."
        )

    if MAX_PDF_PAGES <= 0:
        raise ValueError(
            "MAX_PDF_PAGES must be greater than zero."
        )

    if CHUNK_SIZE < 100:
        raise ValueError(
            "CHUNK_SIZE must be at least 100."
        )

    if CHUNK_OVERLAP < 0:
        raise ValueError(
            "CHUNK_OVERLAP cannot be negative."
        )

    if CHUNK_OVERLAP >= CHUNK_SIZE:
        raise ValueError(
            "CHUNK_OVERLAP must be smaller than CHUNK_SIZE."
        )

    if TOP_K <= 0:
        raise ValueError(
            "TOP_K must be greater than zero."
        )

    if not OPENROUTER_MODEL:
        raise ValueError(
            "OPENROUTER_MODEL cannot be empty."
        )


# Validate settings during application startup.
validate_settings()

