from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "MyKnowledge"
    DEBUG: bool = True

    # MySQL
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "myknowledge"
    MYSQL_PASSWORD: str = "MyKnow@123456"
    MYSQL_DATABASE: str = "my_knowledge"

    # Weaviate
    WEAVIATE_URL: str = "http://localhost:9199"
    WEAVIATE_GRPC_PORT: int = 50051

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Alibaba Cloud DashScope Embedding
    DASHSCOPE_API_KEY: str = ""
    EMBEDDING_MODEL: str = "text-embedding-v3"

    # JWT
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440

    # Hardcoded admin credentials (一期简化)
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "1234"

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
        )

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
