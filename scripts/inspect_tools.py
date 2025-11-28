from pathlib import Path
import sys
import importlib
import inspect

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))

targets = [
    ("src.agent_tools.tools", root / "src" / "agent_tools" / "tools"),
    ("src.agent_tools.methodology", root / "src" / "agent_tools" / "methodology"),
    ("src.agent_tools.documentation", root / "src" / "agent_tools" / "documentation"),
]

print("\nInspecting modules under project:", root)

for pkg_name, folder in targets:
    print("\n" + "=" * 60)
    print("Package:", pkg_name)
    print("Folder :", folder)
    if not folder.exists():
        print("  [missing] folder not found")
        continue
    py_files = sorted([p for p in folder.glob("*.py")])
    if not py_files:
        print("  (no .py files)")
        continue
    for p in py_files:
        name = p.stem
        if name == "__init__":
            # try to inspect package __init__
            mod_name = pkg_name
        else:
            mod_name = f"{pkg_name}.{name}"
        print("\n--", p.name, "--")
        try:
            mod = importlib.import_module(mod_name)
            all_ = getattr(mod, "__all__", None)
            if all_:
                print("  __all__ =", all_)
            else:
                items = []
                for n, o in vars(mod).items():
                    if n.startswith("_"):
                        continue
                    if inspect.isfunction(o) or inspect.isclass(o):
                        items.append(n)
                if items:
                    print("  exports (functions/classes):")
                    for it in sorted(items):
                        print("   -", it)
                else:
                    # fallback: top-level names
                    top = [n for n in vars(mod).keys() if not n.startswith("_")]
                    print("  top-level names:", top[:20])
        except Exception as e:
            print("  ERROR importing", mod_name, "->", type(e).__name__, str(e))
            try:
                snippet = p.read_text(encoding="utf-8")[:1000]
                print("  file snippet:\n", snippet)
            except Exception:
                pass

print("\nDone")
