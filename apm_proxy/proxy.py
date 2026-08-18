from __future__ import annotations

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
import httpx
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from datetime import datetime, timezone
import os
import tomllib
from dotenv import load_dotenv


@dataclass(frozen=True)
class ProxyConfig:
    apm_server: Optional[str]
    apm_token: Optional[str]
    forward_enabled: bool

    save_dir: Path
    save_enabled: bool
    log_prefix: str

    print_payloads: bool

    log_level: str
    log_to_file: bool
    log_file: Optional[Path]

    port: int

    # NEW: configurable grouping headers
    group_headers: List[str]

    @classmethod
    def from_sources(
        cls,
        env_path: Optional[Path] = None,
        toml_path: Optional[Path] = None,
    ) -> "ProxyConfig":

        if env_path:
            load_dotenv(env_path)
        else:
            load_dotenv()

        toml_data: Dict[str, Any] = {}
        if toml_path and toml_path.exists():
            with toml_path.open("rb") as f:
                toml_data = tomllib.load(f)

        def toml_get(section: str, key: str, default: Any) -> Any:
            if section in toml_data and key in toml_data[section]:
                return toml_data[section][key]
            return default

        apm_server = toml_get("apm_server", "url", os.getenv("APM_SERVER"))
        apm_token = toml_get("apm_server", "token", os.getenv("APM_TOKEN"))
        forward_enabled = bool(
            toml_get("apm_server", "forward", os.getenv("APM_FORWARD", "false").lower() == "true")
        )

        save_enabled = bool(
            toml_get("logs", "save", os.getenv("APM_SAVE", "true").lower() == "true")
        )
        save_dir = Path(
            toml_get("logs", "save_dir", os.getenv("APM_SAVE_DIR", "./apm_logs"))
        ).resolve()
        save_dir.mkdir(parents=True, exist_ok=True)

        log_prefix = toml_get("logs", "prefix", os.getenv("APM_LOG_PREFIX", "events"))

        print_payloads = bool(
            toml_get("console", "print_payloads", os.getenv("APM_PRINT", "false").lower() == "true")
        )

        log_level = str(
            toml_get("logging", "level", os.getenv("APM_LOG_LEVEL", "INFO"))
        ).upper()

        log_to_file = bool(
            toml_get("logging", "to_file", os.getenv("APM_LOG_TO_FILE", "false").lower() == "true")
        )

        log_file_raw = toml_get("logging", "file", os.getenv("APM_LOG_FILE"))
        log_file = Path(log_file_raw).resolve() if log_file_raw else None

        port = int(
            toml_get("proxy_server", "port", os.getenv("APM_PORT", "8200"))
        )

        # NEW: grouping headers from env or TOML
        env_headers = os.getenv("APM_GROUP_HEADERS", "")
        env_list = [h.strip() for h in env_headers.split(",") if h.strip()]

        toml_list = toml_get("grouping", "headers", env_list)

        if isinstance(toml_list, str):
            toml_list = [h.strip() for h in toml_list.split(",") if h.strip()]

        group_headers = toml_list or ["X-APM-Transaction-ID", "X-APM-Span-ID"]

        return cls(
            apm_server=apm_server,
            apm_token=apm_token,
            forward_enabled=forward_enabled,
            save_dir=save_dir,
            save_enabled=save_enabled,
            log_prefix=log_prefix,
            print_payloads=print_payloads,
            log_level=log_level,
            log_to_file=log_to_file,
            log_file=log_file,
            port=port,
            group_headers=group_headers,
        )

def write_debug_log(config: ProxyConfig, text: str):
    if config.log_to_file and config.log_file:
        try:
            with config.log_file.open("a", encoding="utf-8") as f:
                f.write(text + "\n")
        except Exception as e:
            print(f"[APM Proxy] Failed to write log file: {e}")


# ---------------------------------------------------------
# FastAPI app factory (your structure, enhanced)
# ---------------------------------------------------------

def create_app(config: ProxyConfig) -> FastAPI:
    app = FastAPI(title="Elastic APM NDJSON Proxy")

    @app.post("/intake/v2/events")
    async def intake(request: Request) -> Response:
        ndjson = await request.body()

        # NEW: extract grouping headers
        header_values = {
            h: request.headers.get(h, "unknown")
            for h in config.group_headers
        }

        # NEW: print ALL headers for debugging
        debug_lines = []

        debug_lines.append("\n--- Incoming APM Request Headers ---")
        for k, v in request.headers.items():
            debug_lines.append(f"{k}: {v}")

        debug_lines.append("\n--- Grouping Headers ---")
        for h, v in header_values.items():
            debug_lines.append(f"{h}: {v}")

        debug_lines.append("\n--- NDJSON Payload ---")
        debug_lines.append(ndjson.decode("utf-8", errors="replace"))

        debug_output = "\n".join(debug_lines)

        # Print to console if enabled
        if config.print_payloads:
            print(debug_output)

        # Write to log file if enabled
        write_debug_log(config, debug_output)

        # Save payloads
        if config.save_enabled:
            file_path = config.save_dir / f"{config.log_prefix}.ndjson"
            timestamp = datetime.now(timezone.utc).isoformat()

            with file_path.open("ab") as f:
                f.write(f"# ---- Received: {timestamp} ----\n".encode())
                for h, v in header_values.items():
                    f.write(f"# ---- {h}: {v} ----\n".encode())
                f.write(ndjson + b"\n\n")

        # Forward to Elastic APM
        if config.forward_enabled and config.apm_server:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Content-Type": "application/x-ndjson",
                }
                if config.apm_token:
                    headers["Authorization"] = f"ApiKey {config.apm_token}"

                resp = await client.post(
                    f"{config.apm_server}/intake/v2/events",
                    content=ndjson,
                    headers=headers,
                )
                return Response(
                    content=resp.content,
                    status_code=resp.status_code,
                    media_type=resp.headers.get("Content-Type", "application/json"),
                )

        return JSONResponse({"accepted": 1})

    return app
