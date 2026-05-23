"""向後相容：uvicorn disaster_signal_kit.api.app:app"""

from disaster_signal_kit.api.main import app

__all__ = ["app"]
