from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Dict, Any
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

    @classmethod
    def from_sources(
        cls,
        env_path: Optional[Path] = None,
        toml_path: Optional[Path] = None,
    ) -> "ProxyConfig":

        # Load .env (default or custom)
        if env_path:
            load_dotenv(env_path)
        else:
            load_dotenv()

        # Load TOML if provided
        toml_data: Dict[str, Any] = {}
        if toml_path and toml_path.exists():
            with toml_path.open("rb") as f:
                toml_data = tomllib.load(f)

        def toml_get(section: str, key: str, default: Any) -> Any:
            if section in toml_data and key in toml_data[section]:
                return toml_data[section][key]
            return default

        # APM server
        apm_server = toml_get("apm_server", "url", os.getenv("APM_SERVER"))
        apm_token = toml_get("apm_server", "token", os.getenv("APM_TOKEN"))
        forward_enabled = bool(
            toml_get("apm_server", "forward", os.getenv("APM_FORWARD", "false").lower() == "true")
        )

        # Logs
        save_enabled = bool(
            toml_get("logs", "save", os.getenv("APM_SAVE", "true").lower() == "true")
        )
        save_dir = Path(
            toml_get("logs", "save_dir", os.getenv("APM_SAVE_DIR", "./apm_logs"))
        ).resolve()
        save_dir.mkdir(parents=True, exist_ok=True)

        log_prefix = toml_get("logs", "prefix", os.getenv("APM_LOG_PREFIX", "events"))

        # Console
        print_payloads = bool(
            toml_get("console", "print_payloads", os.getenv("APM_PRINT", "false").lower() == "true")
        )

        # Logging
        log_level = str(
            toml_get("logging", "level", os.getenv("APM_LOG_LEVEL", "INFO"))
        ).upper()

        log_to_file = bool(
            toml_get("logging", "to_file", os.getenv("APM_LOG_TO_FILE", "false").lower() == "true")
        )

        log_file_raw = toml_get("logging", "file", os.getenv("APM_LOG_FILE"))
        log_file = Path(log_file_raw).resolve() if log_file_raw else None

        # Proxy server
        port = int(
            toml_get("proxy_server", "port", os.getenv("APM_PORT", "8200"))
        )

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
        )
