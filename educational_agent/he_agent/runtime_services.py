"""One shared service/queue per data directory in a Streamlit process."""
from pathlib import Path
from threading import RLock
_services = {}
_lock = RLock()

def get_service(directory, factory):
    key = str(Path(directory).resolve())
    with _lock:
        if key not in _services or _services[key]._closed:
            _services[key] = factory()
        return _services[key]
