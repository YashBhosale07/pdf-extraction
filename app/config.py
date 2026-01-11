"""
Application configuration.
Central place for environment-based and constant settings.
"""

from datetime import datetime
from pathlib import Path
import os


class Settings:
    # ----------------------------
    # Application metadata
    # ----------------------------
    APP_NAME = "Form-26AS Parser"
    APP_VERSION = "1.0.0"
    DEBUG = False

    # ----------------------------
    # Server configuration
    # ----------------------------
    HOST = os.getenv("APP_HOST", "0.0.0.0")
    PORT = int(os.getenv("APP_PORT", 8000))

    # ----------------------------
    # File upload limits
    # ----------------------------
    MAX_UPLOAD_SIZE = int(
        os.getenv("MAX_UPLOAD_SIZE", 10 * 1024 * 1024)  # 10 MB
    )

    # ----------------------------
    # Date range defaults (financial year safe)
    # ----------------------------
    START_DATE = datetime.strptime(
        os.getenv("START_DATE", "2024-04-01"),
        "%Y-%m-%d",
    )
    END_DATE = datetime.strptime(
        os.getenv("END_DATE", "2025-03-31"),
        "%Y-%m-%d",
    )

    # ----------------------------
    # Temporary files
    # ----------------------------
    TEMP_DIR = os.getenv("TEMP_DIR")  # None → system temp

    # ----------------------------
    # Security / CORS (future-proof)
    # ----------------------------
    ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")


# Singleton-style settings object
settings = Settings()
