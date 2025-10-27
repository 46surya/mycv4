import importlib

def load_framework(name: str):
    try:
        module = importlib.import_module(name)
        return module
    except ImportError:
        raise RuntimeError(f"Framework '{name}' not found. Install it first.")
