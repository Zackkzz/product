"""Run the Python prototype API and Next.js frontend with one command."""

import argparse
from pathlib import Path
import os
import signal
import subprocess
import sys
from threading import Thread

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.server import create_server  # noqa: E402
from scripts.product import load_environment  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--production", action="store_true", help="Serve the existing Next.js build")
    parser.add_argument("--text-only", action="store_true", help="Hide microphone and audio controls")
    args = parser.parse_args()
    if os.environ.get("VETSIM_LOAD_ENV") != "0":
        load_environment()
    if args.text_only:
        os.environ["VETSIM_VOICE_ENABLED"] = "0"
    api_port = int(os.environ.get("VETSIM_API_PORT", "8000"))
    frontend_port = os.environ.get("VETSIM_FRONTEND_PORT", "3000")
    server = create_server(port=api_port)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    next_bin = ROOT / "node_modules" / ".bin" / "next"
    frontend = subprocess.Popen(
        [str(next_bin), "start" if args.production else "dev", "--hostname", "127.0.0.1", "--port", frontend_port],
        cwd=ROOT,
    )

    def stop(_signal, _frame):
        frontend.terminate()
        server.shutdown()
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        return frontend.wait()
    finally:
        if frontend.poll() is None:
            frontend.terminate()
            frontend.wait()
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    raise SystemExit(main())
