from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    database_url: str
    test_database_url: str
    payment_simulator_url: str
    secret_key: str
    algorithm: str
    minutes: int

    model_config = SettingsConfigDict(
        env_file='.env',
        extra='ignore'
    )


settings = Settings()