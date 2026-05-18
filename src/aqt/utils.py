from __future__ import annotations

import importlib
from typing import Any


def load_object(path: str) -> Any:
    module_name, object_name = path.split(":", 1)
    module = importlib.import_module(module_name)
    return getattr(module, object_name)
