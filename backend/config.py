from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AI Job Search Assistant"
    api_prefix: str = "/api"
    database_url: str = "sqlite:///./data/users.db"
    jwt_secret_key: str = "CHANGE_ME"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    hf_token: str = ""
    hf_llm_repo_id: str = "Qwen/Qwen2.5-3B-Instruct"
    hf_embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    chroma_path: str = "./data/chroma_db"
    upload_dir: str = "./data/uploads"
    max_pdf_size_mb: int = 20
    chunk_size: int = 900
    chunk_overlap: int = 150
    top_k: int = 4
    cors_origins: str = "http://localhost:5173"
    admin_username: str = "admin"
    admin_email: str = "admin@example.com"
    admin_password: str = "ChangeThisAdminPassword123!"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origin_list(self):
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

settings = Settings()
Path("./data").mkdir(exist_ok=True)
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
Path(settings.chroma_path).mkdir(parents=True, exist_ok=True)
