Here it is, Kester — the **complete, up‑to‑date `README.md`**, fully aligned with your latest architecture:

- Supports **custom `.env` path**
- Supports **sectioned TOML config**
- Documents **typed NDJSON models**
- Documents **Rich logging**, file logging, and log levels
- Documents **all CLI flags**
- Clean, professional, production‑ready

---

# **APM Proxy — Typed Elastic APM NDJSON Proxy**

A fully typed, FastAPI‑based Elastic APM proxy that can:

- Capture **NDJSON** events to disk  
- Forward events to a real Elastic APM server  
- Parse events into **typed Pydantic models**  
- Provide **colored Rich logging**, optional file logging  
- Load configuration from **`.env`**, **custom `.env`**, or **TOML**  
- Run as a packaged CLI tool (`apm-proxy`)  

This proxy is ideal for debugging, observability pipelines, offline analysis, and APM traffic inspection.

---

## **1. Installation**

Clone the repository:

```bash
git clone https://github.com/your-org/apm-proxy.git
cd apm-proxy
```

Install in editable mode:

```bash
pip install -e .
```

This installs:

- The proxy package  
- The `apm-proxy` CLI command  
- All required dependencies  

---

## **2. Configuration**

The proxy supports **three configuration sources**:

### **A. Default `.env` file**

Place a `.env` file in the project root:

```env
APM_SERVER=https://apm.example.com
APM_TOKEN=secret-token
APM_FORWARD=true

APM_SAVE=true
APM_SAVE_DIR=./apm_logs
APM_LOG_PREFIX=events

APM_PRINT=false

APM_LOG_LEVEL=INFO
APM_LOG_TO_FILE=true
APM_LOG_FILE=apm_proxy.log

APM_PORT=8200
```

---

### **B. Custom `.env` file**

You can point to any `.env` file:

```bash
apm-proxy --env /path/to/custom.env
```

---

### **C. TOML configuration (recommended)**

The proxy supports a structured TOML configuration with headings:

```toml
[apm_server]
url = "https://apm.example.com"
token = "secret-token"
forward = true

[logs]
save = true
save_dir = "./apm_logs"
prefix = "events"

[console]
print_payloads = false

[logging]
level = "INFO"
to_file = true
file = "apm_proxy.log"

[proxy_server]
port = 8200
```

Start with TOML:

```bash
apm-proxy --config config.toml
```

---

### **Configuration Precedence**

1. **TOML overrides `.env`**
2. **CLI overrides both**

Example:

```bash
apm-proxy --env base.env --config prod.toml --port 9999
```

---

## **3. How to Start With Different Settings**

### **Default startup**

```bash
apm-proxy
```

Uses `.env` in project root.

---

### **Start with custom `.env`**

```bash
apm-proxy --env staging.env
```

---

### **Start with TOML**

```bash
apm-proxy --config config.toml
```

---

### **Override port via CLI**

```bash
apm-proxy --port 9000
```

---

### **Enable auto‑reload (development)**

```bash
apm-proxy --reload
```

---

### **Print raw NDJSON payloads**

In `.env`:

```env
APM_PRINT=true
```

Or inline:

```bash
APM_PRINT=true apm-proxy
```

---

### **Enable debug logging**

```env
APM_LOG_LEVEL=DEBUG
```

---

### **Disable forwarding (local capture only)**

```env
APM_FORWARD=false
```

---

## **4. Typed NDJSON Models**

The proxy parses NDJSON events into typed Pydantic models:

- `Transaction`
- `Span`
- `Error`
- `Metricset`
- `Metadata`
- `NdjsonEvent` (generic wrapper)

This allows:

- Deterministic inspection  
- Enrichment  
- Filtering  
- Routing  
- Debugging  

Example:

```python
if event.is_transaction():
    tx = Transaction(transaction=event.raw["transaction"])
```

---

## **5. Logging**

The proxy uses **Rich** for colored logs:

- Colored event types  
- Pretty tracebacks  
- Optional file logging  
- Log levels from `.env` or TOML  

### **Log settings**

```toml
[logging]
level = "DEBUG"
to_file = true
file = "proxy.log"
```

### **Console payload printing**

```toml
[console]
print_payloads = true
```

---

## **6. Dependencies**

Your project uses:

```toml
dependencies = [
  "fastapi",
  "uvicorn[standard]",
  "python-dotenv",
  "requests",
  "pydantic>=2.0",
  "rich",
  "tomli; python_version<'3.11'"
]
```

### **Dependency Breakdown**

| Package | Purpose |
|--------|---------|
| **fastapi** | HTTP server |
| **uvicorn[standard]** | ASGI runtime |
| **python-dotenv** | `.env` loading |
| **requests** | Forwarding NDJSON |
| **pydantic>=2.0** | Typed NDJSON models |
| **rich** | Colored logs |
| **tomllib / tomli** | TOML config support |

---

## **7. CLI Summary**

| Flag | Description |
|------|-------------|
| `--env PATH` | Use custom `.env` file |
| `--config PATH` | Use TOML config file |
| `--port N` | Override port |
| `--reload` | Enable auto‑reload |

