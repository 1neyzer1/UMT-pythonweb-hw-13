from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str

    # JWT
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379

    # SMTP
    mail_username: str
    mail_password: str
    mail_from: str
    mail_port: int = 587
    mail_server: str = "smtp.gmail.com"

    # Cloudinary
    cloudinary_name: str
    cloudinary_api_key: str
    cloudinary_api_secret: str


settings = Settings()
