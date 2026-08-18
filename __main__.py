from __future__ import annotations

import argparse
import uvicorn
from pathlib import Path

from .config import ProxyConfig
from .proxy import create_app


def main() -> None:
    parser = argparse.ArgumentParser(description="Elastic APM NDJSON proxy")

    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, help="Override port")
    parser.add_argument("--reload", action="store_true")

    # NEW: custom .env file
    parser.add_argument("--env", type=str, help="Path to .env file")

    # NEW: TOML config file
    parser.add_argument("--config", type=str, help="Path to TOML config file")

    args = parser.parse_args()

    cfg = ProxyConfig.from_sources(
        env_path=Path(args.env) if args.env else None,
        toml_path=Path(args.config) if args.config else None,
    )

    app = create_app(cfg)

    port = args.port if args.port is not None else cfg.port

    uvicorn.run(app, host=args.host, port=port, reload=args.reload)


if __name__ == "__main__":
    main()
