from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class ChatSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LLM_", env_file=".env.chatbot", extra="ignore")
    url: str = ""
    model: str = ""
    api_key: SecretStr = SecretStr("")


settings = ChatSettings()
