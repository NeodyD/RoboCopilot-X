"""Minimal CLI entrypoint — ``robocopilot serve`` / ``robocopilot version``."""

from __future__ import annotations

import argparse
import sys

import uvicorn

from . import __version__
from .config import get_settings


def _serve(args: argparse.Namespace) -> int:
    settings = get_settings()
    uvicorn.run(
        "robocopilot.main:app",
        host=args.host or settings.robocopilot_host,
        port=args.port or settings.robocopilot_port,
        reload=args.reload,
        log_level=settings.robocopilot_log_level.lower(),
    )
    return 0


def _version(_: argparse.Namespace) -> int:
    print(f"RoboCopilot-X v{__version__}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="robocopilot", description="RoboCopilot-X CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_serve = sub.add_parser("serve", help="Run the FastAPI server")
    p_serve.add_argument("--host")
    p_serve.add_argument("--port", type=int)
    p_serve.add_argument("--reload", action="store_true")
    p_serve.set_defaults(func=_serve)

    sub.add_parser("version", help="Print version").set_defaults(func=_version)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
