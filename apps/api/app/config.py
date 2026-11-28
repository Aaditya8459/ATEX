from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "ATEX"
    app_version: str = "0.1.0"
    app_env: str = "development"
    database_url: str = "postgresql+psycopg://atex:atex@localhost:5432/atex"
    redis_url: str = "redis://localhost:6379/0"
    rabbitmq_url: str = "amqp://atex:atex@localhost:5672/"
    web_origin: str = "http://localhost:3000"
    prop_firm_ingestion_token: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
