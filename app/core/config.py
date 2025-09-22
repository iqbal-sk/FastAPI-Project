from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Expense Tracker API"
    debug: bool = True
    log_level: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    testing: bool = False

    # JWT settings (placeholders)
    jwt_secret_key: str = "CHANGE_ME"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expires_minutes: int = 60

    # Database settings (match docker-compose)
    db_user: str = "expense_user"
    db_password: str = "expense_pass"
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "expense_db"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)


settings = Settings()
