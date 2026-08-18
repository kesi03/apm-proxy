from __future__ import annotations

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


# -----------------------------
# Shared / Core Models
# -----------------------------

class Service(BaseModel):
    name: Optional[str] = None
    version: Optional[str] = None
    environment: Optional[str] = None
    agent: Optional[Dict[str, Any]] = None
    language: Optional[Dict[str, Any]] = None
    framework: Optional[Dict[str, Any]] = None


class User(BaseModel):
    id: Optional[str] = None
    email: Optional[str] = None
    username: Optional[str] = None


class Metadata(BaseModel):
    metadata: Dict[str, Any]


# -----------------------------
# Transaction Models
# -----------------------------

class SpanCount(BaseModel):
    started: Optional[int] = None
    dropped: Optional[int] = None


class TransactionContext(BaseModel):
    page: Optional[Dict[str, Any]] = None
    user: Optional[Dict[str, Any]] = None
    labels: Optional[Dict[str, Any]] = None
    custom: Optional[Dict[str, Any]] = None


class Transaction(BaseModel):
    transaction: Dict[str, Any]


# -----------------------------
# Span Models
# -----------------------------

class SpanContext(BaseModel):
    http: Optional[Dict[str, Any]] = None
    destination: Optional[Dict[str, Any]] = None
    db: Optional[Dict[str, Any]] = None
    labels: Optional[Dict[str, Any]] = None


class Span(BaseModel):
    span: Dict[str, Any]


# -----------------------------
# Error Models
# -----------------------------

class ExceptionInfo(BaseModel):
    message: Optional[str] = None
    type: Optional[str] = None
    stacktrace: Optional[List[Dict[str, Any]]] = None


class Error(BaseModel):
    error: Dict[str, Any]


# -----------------------------
# Metricset Models
# -----------------------------

class MetricSample(BaseModel):
    value: float


class Metricset(BaseModel):
    metricset: Dict[str, Any]


# -----------------------------
# NDJSON Event Wrapper
# -----------------------------

class NdjsonEvent(BaseModel):
    """
    A generic wrapper that can hold ANY Elastic APM NDJSON event.
    Useful when reading raw NDJSON lines and determining type dynamically.
    """
    raw: Dict[str, Any]

    @classmethod
    def parse_line(cls, line: str) -> "NdjsonEvent":
        return cls(raw=cls.model_validate_json(line))

    def is_transaction(self) -> bool:
        return "transaction" in self.raw

    def is_span(self) -> bool:
        return "span" in self.raw

    def is_error(self) -> bool:
        return "error" in self.raw

    def is_metricset(self) -> bool:
        return "metricset" in self.raw

    def is_metadata(self) -> bool:
        return "metadata" in self.raw
