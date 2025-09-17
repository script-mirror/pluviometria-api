from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "API Middle"
    version: str = "2.0.0"
    app_prefix: str = "/api/v2"
    docs_url: str | None = None
    redoc_url: str | None = None
    openapi_url: str | None = None
    db_host: str
    db_port: str
    db_user: str
    db_password: str
    aws_region: str
    cognito_userpool_id: str

    class Config:
        env_file = ".env"
        case_sensitive = False
        
    def __init__(self, **data):
        super().__init__(**data)
        self.docs_url = f"{self.app_prefix}/docs"
        self.redoc_url = f"{self.app_prefix}/redoc"
        self.openapi_url = f"{self.app_prefix}/openapi.json"



settings = Settings()
