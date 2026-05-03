from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    service_name: str = "notification-service"
    service_port: int = 8006
    consul_host: str = "consul"
    consul_port: int = 8500
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5445/notification_db"
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = "noreply@flightbooking.com"
    smtp_password: str = "smtp_password"
    smtp_from_name: str = "Flight Booking System"

    class Config:
        env_file = ".env"


settings = Settings()
