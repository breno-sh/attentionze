"""
core/loader.py — Auto-discovery plugin system.

How it works:
  Any Python file placed in `modules/<mode>/<submodule>.py` that contains 
  a `run(ctx)` function is automatically recognized as a submodule.

  Any folder placed in `modules/<name>/` with at least one `.py` submodule 
  is automatically recognized as a mode.

Convention for submodule files:
  - Must define: METADATA = {"name": str, "description": str, "order": int}
  - Must define: def run(ctx: PipelineContext) -> str
"""

import importlib
from pathlib import Path
from types import ModuleType


MODULES_PACKAGE = "modules"
MODULES_DIR = Path(__file__).parent.parent / "modules"


def discover_modes() -> dict[str, list[str]]:
    """
    Scan the modules/ directory and return a mapping of mode -> sorted submodule filenames.
    Example: {"network": ["01_host_discovery", "02_port_scan", ...]}
    """
    modes = {}

    for mode_dir in sorted(MODULES_DIR.iterdir()):
        if not mode_dir.is_dir() or mode_dir.name.startswith("_"):
            continue

        submodules = [f.stem for f in sorted(mode_dir.glob("*.py")) if not f.name.startswith("_")]

        if submodules:
            modes[mode_dir.name] = submodules

    return modes


def load_submodule(mode: str, submodule_name: str) -> ModuleType:
    """Dynamically load a submodule by mode and filename stem."""
    dotpath = f"{MODULES_PACKAGE}.{mode}.{submodule_name}"
    return importlib.import_module(dotpath)


def get_mode_metadata(mode: str) -> list[dict]:
    """Return submodule metadata list for a mode, sorted by METADATA['order']."""
    modes = discover_modes()
    if mode not in modes:
        raise ValueError(f"Mode '{mode}' not found. Available: {list(modes.keys())}")
    metas = []
    for name in modes[mode]:
        mod = load_submodule(mode, name)
        meta = getattr(mod, "METADATA", {"name": name, "description": "", "order": 99})
        meta["module"] = name
        metas.append(meta)

    return sorted(metas, key=lambda x: x.get("order", 99))


def run_mode(mode: str, target: str, instructions: str = "", **kwargs) -> dict[str, str]:
    """
    Run all submodules of a mode sequentially using a shared PipelineContext.
    Each submodule reads prior discoveries from ctx and writes new findings back.
    Returns {submodule_name: report_text}.
    """
    from core.context import PipelineContext

    ctx = PipelineContext(target=target, instructions=instructions)
    results = {}

    for meta in get_mode_metadata(mode):
        name = meta["module"]
        mod = load_submodule(mode, name)

        print(f"\n{'─'*55}")
        print(f"[SUBMODULE {meta.get('order', '?')}] {meta.get('name', name).upper()}")
        print(f"[DESC]  {meta.get('description', '')}")
        if ctx.instructions:
            print(f"[INSTRUCTIONS] {ctx.instructions}")
        print(f"{'─'*55}\n")

        if hasattr(mod, "run"):
            # Always pass context + any extra kwargs
            output = mod.run(ctx=ctx, **kwargs)
            ctx.reports[name] = output
            results[name] = output
        else:
            print(f"[WARN] '{name}' has no run() function. Skipping.")

    # Final summary of everything discovered
    print(f"\n{'═'*55}")
    print("[PIPELINE COMPLETE] Accumulated Context:")
    print(ctx.summary())
    print(f"{'═'*55}\n")

    return results
