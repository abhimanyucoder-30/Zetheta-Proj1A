"""No-dependency test runner for constrained environments."""

from __future__ import annotations

import inspect
import tempfile
from pathlib import Path

import tests.test_agent as test_agent
import tests.test_memory as test_memory
import tests.test_synthesis as test_synthesis
import tests.test_tools as test_tools


def main() -> None:
    modules = [test_tools, test_memory, test_synthesis, test_agent]
    total = 0
    for module in modules:
        for name, fn in inspect.getmembers(module, inspect.isfunction):
            if not name.startswith("test_"):
                continue
            total += 1
            params = inspect.signature(fn).parameters
            if "tmp_path" in params:
                with tempfile.TemporaryDirectory() as tmp:
                    fn(Path(tmp))
            else:
                fn()
            print(f"PASS {module.__name__}.{name}")
    print(f"{total} tests passed")


if __name__ == "__main__":
    main()
