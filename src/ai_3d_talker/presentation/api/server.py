"""Local API server entry point."""

import uvicorn

from ai_3d_talker.infrastructure.config import load_settings


def main() -> None:
    """Run the API server with environment-backed network settings."""
    settings = load_settings()
    uvicorn.run(
        "ai_3d_talker.presentation.api.app:create_app",
        factory=True,
        host=settings.api_host,
        port=settings.api_port,
    )


if __name__ == "__main__":
    main()
