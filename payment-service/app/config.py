from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    service_name: str = "payment-service"
    service_port: int = 8005
    consul_host: str = "consul"
    consul_port: int = 8500
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5444/payment_db"
    booking_service_url: str = "http://booking-service:8004"
    notification_service_url: str = "http://notification-service:8006"

    class Config:
        env_file = ".env"


settings = Settings()
