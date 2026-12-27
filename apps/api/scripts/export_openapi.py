"""Export the canonical FastAPI OpenAPI document as a stable JSON artifact."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# OpenAPI generation imports the application, whose auth adapter requires a
# startup secret. Schema generation never signs or verifies a token.
os.environ.setdefault("SECRET_KEY", "openapi-export-only")

from app.main import app


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: export_openapi.py OUTPUT_PATH")

    output_path = Path(sys.argv[1])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    document = app.openapi()
    output_path.write_text(
        json.dumps(document, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(f"Exported OpenAPI schema to {output_path}")


if __name__ == "__main__":
    main()
