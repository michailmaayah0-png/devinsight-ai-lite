import os


class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./devinsight.db")
    APP_NAME: str = "DevInsight AI Lite — Issue Tracker API"


settings = Settings()
