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
    save_dir: Path
    save_enabled: bool
    forward_enabled: bool
    log_prefix: str
    port: int
    print_payloads: bool
    log_level: str
    log_to_file: bool
    log_file: Optional[Path]

    @classmethod
    def from_sources(
        cls,
        env_path: Optional[Path] = None,
        toml_path: Optional[Path] = None,
    ) -> "ProxyConfig":

        # -----------------------------
        # Load .env (default or custom)
        # -----------------------------
        if env_path:
            load_dotenv(env_path)
        else:
            load_dotenv()

        # -----------------------------
        # Load TOML if provided
        # -----------------------------
        toml_data: Dict[str, Any] = {}
        if toml_path and toml_path.exists():
            with toml_path.open("rb") as f:
                toml_data = tomllib.load(f)

        def get(key: str, default: Any) -> Any:
            # TOML overrides .env
            if key in toml_data:
                return toml_data[key]
            return os.getenv(key, default)

        apm_server = get("APM_SERVER", None)
        apm_token = get("APM_TOKEN", None)

        save_dir = Path(get("APM_SAVE_DIR", "./apm_logs")).resolve()
        save_dir.mkdir(parents=True, exist_ok=True)

        save_enabled = str(get("APM_SAVE", "true")).lower() == "true"
        forward_enabled = str(get("APM_FORWARD", "false")).lower() == "true"
        print_payloads = str(get("APM_PRINT", "false")).lower() == "true"

        log_prefix = get("APM_LOG_PREFIX", "events")
        port = int(get("APM_PORT", "8200"))

        log_level = str(get("APM_LOG_LEVEL", "INFO")).upper()
        log_to_file = str(get("APM_LOG_TO_FILE", "false")).lower() == "true"

        log_file_raw = get("APM_LOG_FILE", None)
        log_file = Path(log_file_raw).resolve() if log_file_raw else None

        return cls(
            apm_server=apm_server,
            apm_token=apm_token,
            save_dir=save_dir,
            save_enabled=save_enabled,
            forward_enabled=forward_enabled,
            log_prefix=log_prefix,
            port=port,
            print_payloads=print_payloads,
            log_level=log_level,
            log_to_file=log_to_file,
            log_file=log_file,
        )
