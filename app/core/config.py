from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "API Middle"
    version: str = "2.0.0"
    docs_url: str = "/api/v2/docs"
    redoc_url: str = "/api/v2/redoc"
    openapi_url: str = "/api/v2/openapi.json"
    db_host: str
    db_port: str
    db_user: str
    db_password: str

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
