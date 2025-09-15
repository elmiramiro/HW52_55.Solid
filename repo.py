from __future__ import annotations
from dataclasses import asdict
from pathlib import Path
import json
from typing import List
from models import Order

class OrderRepository:
    """Repository: хранение заказов в JSONL."""
    def __init__(self, path: Path):
        self._path = Path(path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.touch(exist_ok=True)

    def save(self, order: Order):
        with self._path.open("a", encoding="utf-8") as f:
            json.dump(asdict(order), f, ensure_ascii=False)
            f.write("\n")

    def load_all(self) -> List[dict]:
        out = []
        with self._path.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    out.append(json.loads(line))
        return out
