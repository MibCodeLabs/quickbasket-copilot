"""Offline structural tests for the React frontend (no Node needed)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"
SRC = FRONTEND / "src"


def _read(path: Path) -> str:
    """Read a frontend source file as text."""
    return path.read_text(encoding="utf-8")


def test_frontend_files_exist() -> None:
    """The app shell and React source files exist."""
    for path in (
        FRONTEND / "index.html",
        FRONTEND / "vite.config.js",
        SRC / "main.jsx",
        SRC / "App.jsx",
        SRC / "styles.css",
    ):
        assert path.exists(), f"missing {path}"


def test_frontend_uses_only_backend_endpoints() -> None:
    """Every data request goes to the five backend endpoints."""
    app = _read(SRC / "App.jsx")
    for endpoint in ("/chat", "/approve", "/tickets", "/refunds", "/logs/summary"):
        assert endpoint in app
    assert "fetch(" in app
    assert "data/" not in app
    assert "generativelanguage" not in app


def test_frontend_shows_pending_refund_fields() -> None:
    """A pending refund shows its details and both decisions."""
    app = _read(SRC / "App.jsx")
    for token in ("pending", "order_id", "sku", "reason", "amount", "Approve", "Reject"):
        assert token in app


def test_frontend_has_no_secret_or_provider_call() -> None:
    """No key, env secret or model-provider call is present in the browser code."""
    for path in (
        FRONTEND / "index.html",
        FRONTEND / "vite.config.js",
        SRC / "main.jsx",
        SRC / "App.jsx",
        SRC / "styles.css",
    ):
        text = _read(path)
        for token in ("GOOGLE_API_KEY", "AIza", "import.meta.env", "genai", ".env"):
            assert token not in text, f"{token} found in {path}"


def test_frontend_has_new_chat_control() -> None:
    """A new-chat control resets the thread ID."""
    app = _read(SRC / "App.jsx")
    assert "New chat" in app
    assert "thread_id" in app


def test_frontend_package_scripts() -> None:
    """The approved toolchain and scripts are declared."""
    package = json.loads(_read(FRONTEND / "package.json"))
    assert {"dev", "build", "preview"} <= set(package["scripts"])
    assert "react" in package["dependencies"]
    assert "react-dom" in package["dependencies"]
    assert "vite" in package["devDependencies"]
