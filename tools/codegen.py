"""Генерация Python-классов по проектной модели."""

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from models.schema import CLASSES


def generate(implemented: bool) -> str:
    lines = [
        '"""Автоматически сгенерированный модуль доменных классов."""',
        "from __future__ import annotations",
        "",
        "from dataclasses import dataclass",
        "from datetime import date",
    ]
    if implemented:
        lines += ["", "import operations"]
    for name, parent, fields, methods in CLASSES:
        declaration = f"class {name}({parent}):" if parent else f"class {name}:"
        lines += ["", "", "@dataclass", declaration]
        if not fields and not methods:
            lines.append("    pass")
        for field, annotation in fields:
            lines.append(f"    {field}: {annotation}")
        for operation, parameters, result in methods:
            signature = ", ".join(["self", *(f"{key}: {value}" for key, value in parameters)])
            lines += ["", f"    def {operation}({signature}) -> {result}:"]
            if implemented:
                arguments = ", ".join(["self", *(key for key, _ in parameters)])
                lines.append(f"        return operations.{operation}({arguments})")
            else:
                lines.append("        raise NotImplementedError")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--implemented", action="store_true")
    args = parser.parse_args()
    filename = "domain.py" if args.implemented else "generated_model.py"
    (ROOT / "src" / filename).write_text(generate(args.implemented), encoding="utf-8")
