# config/settings.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    إعدادات النظام، يتم تحميلها من متغيرات البيئة من ملف `.env`.
    """
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8'
    )
    model_config = SettingsConfigDict(
        env_file='.env',
        env_encoding='utf-8'
    )

    google_api_key: str
    nvd_api_key: str | None
    repo_storage_path: str = "./temp_repos"
    log_level: str = "INFO"

    class Settings(Settings):
        google_api_key: str
        nvd_api_key: str | None
        repo_storage_path: str = "./temp_repos"
        log_level: str = "INFO"

# إنشاء نسخة واحدة من الإعدادات
settings = Settings()
