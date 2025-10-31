from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()


class Config(BaseSettings):
    app_name: str = "Library API"
    debug: bool = False
    db_url: str = "sqlite:///./library.db"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
    )

config = Config()
