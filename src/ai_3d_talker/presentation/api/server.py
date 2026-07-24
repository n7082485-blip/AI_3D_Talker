"""Local API server entry point."""

import uvicorn


def main() -> None:
    """Run the development API server on localhost only."""
    uvicorn.run(
        "ai_3d_talker.presentation.api.app:create_app",
        factory=True,
        host="127.0.0.1",
        port=8000,
    )


if __name__ == "__main__":
    main()
