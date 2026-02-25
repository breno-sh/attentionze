"""
core/loader.py — Auto-discovery plugin system.

How it works:
  Any Python file placed in `modules/<mode>/<submodule>.py` that contains 
  a `run(target)` function is automatically recognized as a submodule.

  Any folder placed in `modules/<name>/` with at least one `.py` submodule 
  is automatically recognized as a mode.

Convention for submodule files:
  - Must define: METADATA = {"name": str, "description": str, "order": int}
  - Must define: def run(target: str) -> str
  - Optional:    REQUIRED_BEFORE_REPORT = True/False  (blocks <FINAL_REPORT> if not run)
"""

import importlib
import pkgutil
from pathlib import Path
from types import ModuleType


MODULES_PACKAGE = "modules"
MODULES_DIR = Path(__file__).parent.parent / "modules"


def discover_modes() -> dict[str, list[str]]:
    """
    Scan the modules/ directory and return a mapping of mode -> sorted submodule filenames.
    Example: {"network": ["host_discovery", "port_scan", ...], "webapp": [...]}
    """
    modes = {}

    for mode_dir in sorted(MODULES_DIR.iterdir()):
        if not mode_dir.is_dir() or mode_dir.name.startswith("_"):
            continue

        submodules = []
        for py_file in sorted(mode_dir.glob("*.py")):
            if py_file.name.startswith("_"):
                continue
            submodules.append(py_file.stem)

        if submodules:
            modes[mode_dir.name] = submodules

    return modes


def load_submodule(mode: str, submodule_name: str) -> ModuleType:
    """
    Dynamically load a submodule given a mode and submodule name.
    E.g., load_submodule("network", "port_scan") -> modules.network.port_scan
    """
    dotpath = f"{MODULES_PACKAGE}.{mode}.{submodule_name}"
    return importlib.import_module(dotpath)


def get_mode_metadata(mode: str) -> list[dict]:
    """
    Return a sorted list of submodule metadata dicts for a given mode.
    Sorted by METADATA["order"] if present, otherwise alphabetically.
    """
    modes = discover_modes()
    if mode not in modes:
        raise ValueError(f"Mode '{mode}' not found. Available modes: {list(modes.keys())}")

    submodules = []
    for name in modes[mode]:
        mod = load_submodule(mode, name)
        meta = getattr(mod, "METADATA", {"name": name, "description": "", "order": 99})
        meta["module"] = name
        submodules.append(meta)

    return sorted(submodules, key=lambda x: x.get("order", 99))


def run_mode(mode: str, target: str, **kwargs) -> dict[str, str]:
    """
    Run all submodules of a mode sequentially, feeding target to each run().
    Returns a dict of {submodule_name: output}.
    """
    submodule_metas = get_mode_metadata(mode)
    results = {}

    for meta in submodule_metas:
        name = meta["module"]
        mod = load_submodule(mode, name)
        print(f"\n{'─'*50}")
        print(f"[SUBMODULE] {meta.get('name', name).upper()}")
        print(f"[DESC]      {meta.get('description', '')}")
        print(f"{'─'*50}\n")

        if hasattr(mod, "run"):
            output = mod.run(target=target, **kwargs)
            results[name] = output
        else:
            print(f"[WARN] Submodule '{name}' has no run() function. Skipping.")

    return results
