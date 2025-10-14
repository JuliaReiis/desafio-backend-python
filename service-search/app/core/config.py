from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings configuration."""
    
    PROJECT_NAME: str = "Search Service"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = False
    
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    
    DATASET_PATH: str = "data/jurisprudencia.json"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

