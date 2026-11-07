"""Supervise Next.js, Python API, and local speech as one development command."""
import os
from pathlib import Path
import shlex
import signal
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def load_environment():
    # Exported shell values win; .env.local overrides .env. Never execute dotenv text.
    loaded = {}
    for filename in (".env", ".env.local"):
        path = ROOT / filename
        if not path.exists():
            continue
        for line in path.read_text().splitlines():
            line = line.strip().removeprefix("export ")
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            parts = shlex.split(value, comments=True)
            loaded[key.strip()] = " ".join(parts)
    for key, value in loaded.items():
        os.environ.setdefault(key, value)


def main():
    load_environment()
    from backend.model_client import ModelError, validate_configuration
    try:
        validate_configuration()
    except ModelError as error:
        print(str(error), file=sys.stderr)
        return 1
    children = []

    def stop(_signum, _frame):
        # npm and uv can both forward the same signal. Cleanup must survive repeats.
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        raise KeyboardInterrupt

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    try:
        # Separate process groups let shutdown reach uv, Python, and Next.js descendants.
        voice = subprocess.Popen(["uv", "run", "--project", "voice", "--locked", "python", "voice/service.py"], cwd=ROOT, start_new_session=True)
        children.append(voice)
        port = int(os.environ.get("VETSIM_VOICE_PORT", "8002"))
        deadline = time.monotonic() + 300
        while True:
            if voice.poll() is not None:
                raise RuntimeError("Local voice service exited. Run npm run voice:setup and retry.")
            try:
                with urlopen(f"http://127.0.0.1:{port}/health", timeout=1) as response:
                    if response.status == 200:
                        break
            except (URLError, OSError):
                pass
            if time.monotonic() > deadline:
                raise RuntimeError("Local voice service did not become ready within 300 seconds.")
            time.sleep(0.25)
        app = subprocess.Popen([sys.executable, "scripts/prototype.py"], cwd=ROOT, start_new_session=True)
        children.append(app)
        print("Product ready to start at http://127.0.0.1:" + os.environ.get("VETSIM_FRONTEND_PORT", "3000") + "/. Ctrl+C stops all services.", flush=True)
        while all(child.poll() is None for child in children):
            time.sleep(0.25)
        raise RuntimeError("A product service exited; stopping the remaining services.")
    except KeyboardInterrupt:
        return 0
    except (OSError, RuntimeError) as error:
        print(str(error), file=sys.stderr)
        return 1
    finally:
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        for child in reversed(children):
            try:
                os.killpg(child.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        # uv may exit before its Python descendant. Track the process group as well
        # as the direct child so an exited wrapper cannot leave a voice server behind.
        deadline = time.monotonic() + 10
        pending = list(children)
        while pending and time.monotonic() < deadline:
            for child in list(pending):
                child.poll()
                try:
                    os.killpg(child.pid, 0)
                except ProcessLookupError:
                    pending.remove(child)
            if pending:
                time.sleep(0.1)
        for child in pending:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        for child in children:
            child.wait()



if __name__ == "__main__":
    raise SystemExit(main())
