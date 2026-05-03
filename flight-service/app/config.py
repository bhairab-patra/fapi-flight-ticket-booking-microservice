from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    service_name: str = "flight-service"
    service_port: int = 8002
    consul_host: str = "consul"
    consul_port: int = 8500
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5442/flight_db"

    class Config:
        env_file = ".env"

settings = Settings()
