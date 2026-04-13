from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./finfun.db"
    frontend_origin: str = "http://localhost:5173"

    # Bank API placeholders — fill in .env when ready
    plaid_client_id: str = ""
    plaid_secret: str = ""
    plaid_env: str = "sandbox"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
