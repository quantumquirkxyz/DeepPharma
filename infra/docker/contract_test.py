"""Probe the deployed Compose services against checked generated contracts."""

from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def get(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=10) as response:
        if response.status != 200:
            raise RuntimeError(f"{url} returned HTTP {response.status}")
        return response.read()


def main() -> None:
    api_schema = json.loads((ROOT / "packages/ts-sdk/openapi.json").read_text())
    agents_schema = json.loads(
        (ROOT / "packages/agents-contract/openapi.json").read_text()
    )
    required_api_paths = {"/api/v1/health", "/api/v1/predictions"}
    required_agents_paths = {
        "/api/v1/agents/health",
        "/api/v1/agents/ready",
        "/api/v1/agents/risk-triage",
    }
    missing_api = required_api_paths - api_schema["paths"].keys()
    missing_agents = required_agents_paths - agents_schema["paths"].keys()
    if missing_api or missing_agents:
        raise RuntimeError(
            f"generated contract paths missing: api={missing_api}, agents={missing_agents}"
        )

    urls = (
        "http://127.0.0.1:8000/api/v1/health",
        "http://127.0.0.1:8001/api/v1/agents/health",
        "http://127.0.0.1:3000/",
    )
    last_error: Exception | None = None
    for _ in range(20):
        try:
            for url in urls:
                get(url)
            print("Compose API, agents, web, and generated-contract probes passed.")
            return
        except Exception as error:
            last_error = error
            time.sleep(2)
    raise RuntimeError(f"Compose service probe failed: {last_error}") from last_error


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(error, file=sys.stderr)
        raise SystemExit(1) from error
