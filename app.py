import os
import psutil
import platform
import socket
import time
from datetime import datetime, timedelta
from flask import Flask, render_template, jsonify

app = Flask(__name__)

BOOT_TIME = psutil.boot_time()

def get_system_info():
    uptime_seconds = time.time() - BOOT_TIME
    uptime_str = str(timedelta(seconds=int(uptime_seconds)))

    return {
        "hostname": socket.gethostname(),
        "os": platform.system() + " " + platform.release(),
        "cpu_model": platform.processor(),
        "cores": psutil.cpu_count(logical=False),
        "threads": psutil.cpu_count(logical=True),
        "ram_total": round(psutil.virtual_memory().total / (1024**3), 2),
        "uptime": uptime_str
    }

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

@app.route("/metrics")
def metrics():
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage("C:\\").percent

    # Determine system status
    if cpu < 70 and mem < 70 and disk < 80:
        status = "OPTIMAL"
        color = "#00ff66"
    elif cpu < 90 and mem < 90 and disk < 90:
        status = "WARNING"
        color = "#ffaa00"
    else:
        status = "CRITICAL"
        color = "#ff0033"

    return jsonify({
        "cpu": cpu,
        "memory": mem,
        "disk": disk,
        "status": status,
        "status_color": color,
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "system": get_system_info()
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
