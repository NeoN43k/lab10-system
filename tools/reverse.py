"""Восстановление структуры классов из рабочих Python-объектов."""

import inspect
from pathlib import Path
from pprint import pformat
import sys
from typing import get_args, get_origin, get_type_hints

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import domain


def annotation_name(annotation):
    if annotation is type(None):
        return "None"
    origin = get_origin(annotation)
    if origin is None:
        return annotation.__name__
    arguments = ", ".join(annotation_name(arg) for arg in get_args(annotation))
    return f"{origin.__name__}[{arguments}]"


def recover():
    classes = tuple(
        item for item in vars(domain).values()
        if inspect.isclass(item) and item.__module__ == domain.__name__
    )
    for cls in classes:
        hints = get_type_hints(cls)
        fields = tuple((key, annotation_name(hints[key]))
                       for key in vars(cls).get("__annotations__", {}))
        methods = []
        for name, method in vars(cls).items():
            if name.startswith("_") or not inspect.isfunction(method):
                continue
            hints = get_type_hints(method)
            params = tuple((key, annotation_name(hints[key]))
                           for key in inspect.signature(method).parameters if key != "self")
            methods.append((name, params, annotation_name(hints["return"])))
        parent = cls.__base__.__name__ if cls.__base__ in classes else None
        yield cls.__name__, parent, fields, tuple(methods)


if __name__ == "__main__":
    source = '"""Структура доменных классов, восстановленная из кода."""\n\n'
    source += "CLASSES = " + pformat(tuple(recover()), width=95) + "\n"
    (ROOT / "models" / "restored.py").write_text(source, encoding="utf-8")
