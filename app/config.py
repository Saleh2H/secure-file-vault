from pathlib import Path
import os


class Settings:
    project_name: str = "Secure File Vault"
    database_url: str = "sqlite:///./secure_file_vault.db"
    upload_dir: Path = Path("uploads")
    secret_key: str = os.getenv("SECRET_KEY", "change-this-secret-key-in-production")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    share_link_expire_hours: int = int(os.getenv("SHARE_LINK_EXPIRE_HOURS", "24"))


settings = Settings()
