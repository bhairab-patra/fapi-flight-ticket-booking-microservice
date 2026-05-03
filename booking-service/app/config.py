from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    service_name: str = "booking-service"
    service_port: int = 8004
    consul_host: str = "consul"
    consul_port: int = 8500
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5443/booking_db"
    flight_service_url: str = "http://flight-service:8002"
    payment_service_url: str = "http://payment-service:8005"
    notification_service_url: str = "http://notification-service:8006"

    class Config:
        env_file = ".env"


settings = Settings()
