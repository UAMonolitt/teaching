from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    API_KEY: str
    SECRET_KEY: str
    ALGORITHM: str
    EXPIRE_MINUTES: int
    DATABASE_URL: str
    SELENIUM_URL: str | None = None #когда используем обычный .env, то не подключаемся к контейнеру Docker

    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8')

settings = Settings()