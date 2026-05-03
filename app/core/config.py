from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    project_name: str = "MakingIt AI"
    app_env: str = "development"
    debug: bool = False

    groq_api_key: str | None = Field(default=None, alias="GROQ_API_KEY")

    extractor_model: str = Field(default="llama-3.3-70b-versatile", alias="EXTRACTOR_MODEL")
    planner_model: str = Field(default="llama-3.3-70b-versatile", alias="PLANNER_MODEL")
    coach_model: str = Field(default="llama-3.3-70b-versatile", alias="COACH_MODEL")
    temperature: float = Field(default=0.1, alias="TEMPERATURE")

    low_savings_threshold: float = Field(default=0.10, alias="LOW_SAVINGS_THRESHOLD")
    high_debt_threshold: float = Field(default=0.20, alias="HIGH_DEBT_THRESHOLD")
    emergency_fund_target_months: float = Field(
        default=3.0,
        alias="EMERGENCY_FUND_TARGET_MONTHS",
    )

    default_investment_return: float = Field(
        default=0.10,
        alias="DEFAULT_INVESTMENT_RETURN",
    )
    default_savings_interest: float = Field(
        default=0.05,
        alias="DEFAULT_SAVINGS_INTEREST",
    )
    default_debt_interest: float = Field(default=0.18, alias="DEFAULT_DEBT_INTEREST")

    cors_origins: list[str] = ["*"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()