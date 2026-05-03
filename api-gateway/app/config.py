from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    service_name: str = "api-gateway"
    service_port: int = 8000
    consul_host: str = "consul"
    consul_port: int = 8500

    jwt_secret: str = "flight-booking-secret-key-256-bits-long-for-security-2024"
    jwt_algorithm: str = "HS256"

    auth_service_url: str = "http://auth-service:8001"
    flight_service_url: str = "http://flight-service:8002"
    search_service_url: str = "http://search-service:8003"
    booking_service_url: str = "http://booking-service:8004"
    payment_service_url: str = "http://payment-service:8005"
    notification_service_url: str = "http://notification-service:8006"

    class Config:
        env_file = ".env"


settings = Settings()
