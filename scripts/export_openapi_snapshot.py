from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from services.api.app.main import create_app  # noqa: E402

SNAPSHOT_PATH = ROOT / "services" / "api" / "openapi.snapshot.json"


def export_openapi_snapshot() -> Path:
    app = create_app()
    snapshot = app.openapi()
    SNAPSHOT_PATH.write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return SNAPSHOT_PATH


if __name__ == "__main__":
    print(export_openapi_snapshot())
