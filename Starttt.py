
import os
import subprocess
import time
import signal
from threading import Thread
from flask import Flask

# path to your bot script (leave as tebann.py)
BOT_SCRIPT = os.path.join(os.path.dirname(__file__), "tebann.py")

# start command (python executable)
PYTHON = os.environ.get("PYTHON_BIN", "python3")

# function to run bot as subprocess and restart if it crashes
proc = None
def supervise():
    global proc
    while True:
        try:
            proc = subprocess.Popen([PYTHON, BOT_SCRIPT], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            # stream output to stdout so Render logs it
            for line in proc.stdout:
                try:
                    print(line.decode('utf-8', errors='ignore'), end='')
                except:
                    pass
            proc.wait()
            rc = proc.returncode
            print(f"bot exited with code {rc}, restarting in 3s")
            time.sleep(3)
        except Exception as e:
            print("supervise error", e)
            time.sleep(5)

# start supervise thread
t = Thread(target=supervise, daemon=True)
t.start()

# simple webserver for Render healthcheck and to keep the service alive
app = Flask("botkeepalive")

@app.route("/")
def index():
    return "ok", 200

@app.route("/health")
def health():
    return "alive", 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    # keep main thread alive by running Flask
    print(f"Starting keepalive webserver on port {port}")
    app.run(host="0.0.0.0", port=port)
