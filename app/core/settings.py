from dataclasses import dataclass

@dataclass
class Settings:
    cors_origins: list[str] = None

    def __post_init__(self):
        if self.cors_origins is None:
            self.cors_origins = ["*"]

settings = Settings()
