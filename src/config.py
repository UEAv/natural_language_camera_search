import sys
from pathlib import Path

from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

# Locate the project root directory (two levels up from src/config.py)
PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Centralized application settings loaded from .env and environment variables."""

    # Application settings
    app_name: str = "Natural Language Camera Search"
    app_env: str = "development"

    # Backend API settings
    api_host: str = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1, le=65535)

    # Data storage paths
    data_dir: Path = Path("data")
    raw_data_dir: Path = Path("data/raw")
    embeddings_dir: Path = Path("data/embeddings")
    faiss_index_dir: Path = Path("data/faiss_index")
    db_path: Path = Path("data/db/camera_search.db")
    streams_dir: Path = Path("data/streams")

    # Search defaults
    default_top_k: int = Field(default=5, ge=1, le=20)
    similarity_threshold: float = Field(default=0.25, ge=0.0, le=1.0)

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    def resolve_path(self, path: Path) -> Path:
        """Convert a relative project path into an absolute path from PROJECT_ROOT."""
        if path.is_absolute():
            return path
        return PROJECT_ROOT / path


def get_settings() -> Settings:
    """Load and validate application settings."""
    return Settings()


# Shared settings instance imported by other modules
settings = get_settings()


if __name__ == "__main__":
    try:
        loaded = get_settings()
    except ValidationError as exc:
        print(f"Configuration error in .env:\n{exc}")
        sys.exit(1)

    print("Configuration loaded successfully!")
    print(f"  Project Root:         {PROJECT_ROOT}")
    print(f"  App Name:             {loaded.app_name}")
    print(f"  Environment:          {loaded.app_env}")
    print(f"  API Address:          http://{loaded.api_host}:{loaded.api_port}")
    print(f"  Raw Data Dir:         {loaded.resolve_path(loaded.raw_data_dir)}")
    print(f"  Database Path:        {loaded.resolve_path(loaded.db_path)}")
    print(f"  Default Top-K:        {loaded.default_top_k}")
    print(f"  Similarity Threshold: {loaded.similarity_threshold}")