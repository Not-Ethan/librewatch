"""Configuration settings for LibreWatch."""

from typing import Any, Dict
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration settings."""

    model_config = SettingsConfigDict(env_prefix="LIBREWATCH_")

    # Database
    database_url: str = "sqlite:///./librewatch.db"

    # Sensor configuration
    sensor_types: list[str] = ["temperature", "humidity", "pressure", "vibration"]
    sampling_interval_seconds: float = 1.0

    # Threshold defaults (can be overridden per sensor)
    # Uses Any for values since they can be float (min/max) or str (unit)
    default_thresholds: Dict[str, Dict[str, Any]] = {
        "temperature": {"min": 18.0, "max": 28.0, "unit": "°C"},
        "humidity": {"min": 30.0, "max": 70.0, "unit": "%"},
        "pressure": {"min": 14.0, "max": 16.0, "unit": "PSI"},
        "vibration": {"min": 0.0, "max": 5.0, "unit": "mm/s"},
    }

    # Anomaly detection
    rolling_window_size: int = 10
    alert_threshold_multiplier: float = 1.5


_settings: Settings | None = None


def get_settings() -> Settings:
    """Return application settings singleton."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
