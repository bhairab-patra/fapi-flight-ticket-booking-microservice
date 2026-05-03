from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    service_name: str = "auth-service"
    service_port: int = 8001
    consul_host: str = "consul"
    consul_port: int = 8500

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5441/auth_db"
    jwt_secret: str = "flight-booking-secret-key-256-bits-long-for-security-2024"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440  # 24 hours

    class Config:
        env_file = ".env"


settings = Settings()
