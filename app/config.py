from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    data_dir: str = "data"
    llm_provider: str = "none"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
