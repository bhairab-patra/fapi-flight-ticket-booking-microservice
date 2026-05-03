from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    service_name: str = "search-service"
    service_port: int = 8003
    consul_host: str = "consul"
    consul_port: int = 8500
    flight_service_url: str = "http://flight-service:8002"

    class Config:
        env_file = ".env"

settings = Settings()
