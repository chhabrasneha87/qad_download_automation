from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json


@dataclass
class Workflow:
    clicks: list[str]
    download_selector: str | None
    filename_prefix: str | None


def load_workflow(path: str | Path) -> Workflow:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return Workflow(
        clicks=list(data.get("clicks", [])),
        download_selector=data.get("download_selector"),
        filename_prefix=data.get("filename_prefix"),
    )
