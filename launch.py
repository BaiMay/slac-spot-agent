#!/usr/bin/env python3
"""Launch the SPOT Agent control panel — starts the server and opens the browser."""
import subprocess
import sys
import time
import webbrowser

PORT = 8080
URL = f"http://localhost:{PORT}"


def main():
    print("Starting SLAC SPOT Agent...")
    print(f"Control panel will open at {URL}\n")

    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", str(PORT), "--reload"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )

    time.sleep(2)
    webbrowser.open(URL)
    print(f"Control panel running at {URL}")
    print("Press Ctrl+C to stop.\n")

    try:
        for line in server.stdout:
            sys.stdout.buffer.write(line)
            sys.stdout.buffer.flush()
    except KeyboardInterrupt:
        print("\nShutting down...")
        server.terminate()
        server.wait()


if __name__ == "__main__":
    main()
