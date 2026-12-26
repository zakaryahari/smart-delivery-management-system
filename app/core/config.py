from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr, field_validator


class Settings(BaseSettings):
    app_name: str
    app_env: str
    database_url: str

    llm_base_url: str
    llm_api_key: str = ""
    jwt_secret_key: SecretStr
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    @field_validator("jwt_secret_key")
    @classmethod
    def strong_secret(cls, value: SecretStr) -> SecretStr:
        secret = value.get_secret_value()
        if len(secret) < 32 or secret.startswith("CHANGE_"):
            raise ValueError(
                "Configurez JWT_SECRET_KEY avec un secret aléatoire de 32 caractères minimum"
            )
        return value

    @field_validator("jwt_algorithm")
    @classmethod
    def allowed_algorithm(cls, value: str) -> str:
        if value != "HS256":
            raise ValueError("Seul HS256 est autorisé")
        return value

    @field_validator("access_token_expire_minutes")
    @classmethod
    def positive_duration(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("La durée doit être positive")
        return value

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
