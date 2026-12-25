
import serial
import re
import math
import statistics
import time

from collections import deque
from threading import Thread, Lock

from flask import Flask, render_template_string, jsonify


# ==========================================
# CONFIGURATION
# ==========================================

import os

PORT = os.getenv("CSI_PORT", "COM3")
BAUD = 921600

WINDOW_SIZE = 30
BASELINE_SIZE = 60
BASELINE_LEARNING_SAMPLES = 10

app = Flask(__name__)

data = deque(maxlen=100)
variation_history = deque(maxlen=BASELINE_SIZE)

lock = Lock()

packet_counter = 0
baseline = None

stats = {
    "packets": 0,
    "average": 0,
    "variation": 0,
    "baseline": 0,
    "movement_score": 0,
    "activity": "Initializing",
    "status": "Connecting to ESP32",
    "baseline_ready": False
}


# ==========================================
# CSI DATA READER
# ==========================================

def read_csi():

    global baseline, packet_counter

    while True:

        try:

            with lock:
                stats["status"] = "Connecting to ESP32"

            ser = serial.Serial(PORT, BAUD, timeout=1)

            time.sleep(2)

            with lock:
                stats["status"] = "Receiving CSI"

            while True:

                line = ser.readline().decode(
                    "utf-8",
                    errors="ignore"
                ).strip()

                if not line.startswith("CSI_DATA"):
                    continue

                match = re.search(r'\[([^\]]+)\]', line)

                if not match:
                    continue

                nums = [
                    int(x)
                    for x in re.findall(
                        r'-?\d+',
                        match.group(1)
                    )
                ]

                if len(nums) < 4 or len(nums) % 2 != 0:
                    continue

                amplitudes = [
                    math.sqrt(
                        nums[i]**2 + nums[i+1]**2
                    )
                    for i in range(0, len(nums), 2)
                ]

                if not amplitudes:
                    continue

                value = statistics.mean(amplitudes)

                with lock:

                    data.append(value)

                    stats["packets"] += 1
                    packet_counter += 1

                    stats["average"] = round(
                        statistics.mean(data),
                        2
                    )

                    if len(data) >= WINDOW_SIZE:

                        recent = list(data)[-WINDOW_SIZE:]

                        variation = statistics.stdev(recent)

                        stats["variation"] = round(
                            variation,
                            2
                        )

                        # Collect a baseline sample every 10 packets
                        if packet_counter % 10 == 0:

                            variation_history.append(
                                variation
                            )

                        if len(variation_history) >= BASELINE_LEARNING_SAMPLES:

                            sorted_values = sorted(
                                variation_history
                            )

                            baseline = statistics.median(
                                sorted_values
                            )

                            baseline = max(baseline, 0.01)

                            ratio = variation / baseline

                            score = min(
                                100,
                                max(
                                    0,
                                    round((ratio - 1) * 100)
                                )
                            )

                            stats["baseline"] = round(
                                baseline,
                                2
                            )

                            stats["movement_score"] = score

                            stats["baseline_ready"] = True

                            if ratio < 1.5:

                                stats["activity"] = (
                                    "Signal near normal baseline"
                                )

                            else:

                                stats["activity"] = (
                                    "Unusual signal fluctuation"
                                )

                        else:

                            stats["activity"] = (
                                "Learning normal signal"
                            )

                            stats["movement_score"] = 0

                            stats["baseline_ready"] = False

                    stats["status"] = "Receiving CSI"

        except Exception as e:

            with lock:

                stats["status"] = (
                    "Serial disconnected: " + str(e)
                )

            time.sleep(3)


# ==========================================
# DASHBOARD ROUTES
# ==========================================

@app.route("/")
def home():

    return render_template_string(HTML)


@app.route("/data")
def get_data():

    with lock:

        return jsonify({

            "values": list(data),

            "stats": stats.copy()

        })


# ==========================================
# FUTURISTIC DASHBOARD UI
# ==========================================

HTML = """
<!DOCTYPE html>

<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>Wi-Fi CSI | Human Sensing</title>

<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap"
rel="stylesheet">

<style>

:root {

    --bg: #050914;
    --panel: #0b1425;
    --panel2: #101d32;

    --cyan: #00e5ff;
    --blue: #3285ff;
    --purple: #9b6dff;

    --text: #eaf5ff;
    --muted: #8294ad;

    --border: rgba(0,229,255,0.14);

}

* {

    box-sizing: border-box;

}

body {

    margin: 0;

    padding: 25px;

    background:
    radial-gradient(
        circle at 10% 0%,
        rgba(0,229,255,0.10),
        transparent 35%
    ),
    radial-gradient(
        circle at 90% 10%,
        rgba(155,109,255,0.10),
        transparent 35%
    ),
    var(--bg);

    color: var(--text);

    font-family: 'Inter', Arial, sans-serif;

    min-height: 100vh;

}

.container {

    max-width: 1450px;

    margin: auto;

}


/* HEADER */

.header {

    display: flex;

    justify-content: space-between;

    align-items: center;

    flex-wrap: wrap;

    gap: 20px;

    margin-bottom: 30px;

}

.brand {

    display: flex;

    align-items: center;

    gap: 15px;

}

.logo {

    width: 55px;

    height: 55px;

    border-radius: 15px;

    background: linear-gradient(
        135deg,
        var(--cyan),
        var(--blue)
    );

    display: flex;

    align-items: center;

    justify-content: center;

    color: #03101b;

    font-size: 27px;

    font-weight: 800;

    box-shadow: 0 0 25px rgba(0,229,255,0.3);

}

.brand h1 {

    margin: 0;

    font-size: 23px;

    letter-spacing: 1px;

}

.brand p {

    margin: 6px 0 0;

    font-size: 11px;

    color: var(--muted);

    letter-spacing: 2px;

}

.connection {

    display: flex;

    align-items: center;

    gap: 10px;

    padding: 12px 18px;

    background: var(--panel);

    border: 1px solid var(--border);

    border-radius: 30px;

    font-size: 12px;

}

.dot {

    width: 9px;

    height: 9px;

    border-radius: 50%;

    background: #ffb547;

    box-shadow: 0 0 12px currentColor;

}

.dot.online {

    background: #00e5a0;

}

.dot.offline {

    background: #ff5364;

}


/* INTRO */

.intro {

    margin-bottom: 25px;

}

.intro h2 {

    font-size: 28px;

    margin: 0 0 8px;

}

.intro p {

    color: var(--muted);

    font-size: 13px;

    line-height: 1.7;

    margin: 0;

}


/* CARDS */

.grid {

    display: grid;

    grid-template-columns: repeat(
        auto-fit,
        minmax(210px, 1fr)
    );

    gap: 16px;

}

.card {

    background: linear-gradient(
        145deg,
        rgba(16,29,50,0.96),
        rgba(8,17,32,0.96)
    );

    border: 1px solid var(--border);

    border-radius: 16px;

    padding: 22px;

    position: relative;

    overflow: hidden;

    transition: 0.25s;

}

.card:hover {

    transform: translateY(-3px);

    border-color: rgba(0,229,255,0.45);

    box-shadow: 0 8px 30px rgba(0,229,255,0.08);

}

.card::after {

    content: "";

    position: absolute;

    width: 100px;

    height: 100px;

    right: -45px;

    top: -45px;

    background: var(--cyan);

    filter: blur(70px);

    opacity: 0.08;

}

.card-label {

    color: var(--muted);

    font-size: 11px;

    letter-spacing: 1.5px;

    text-transform: uppercase;

}

.card-value {

    font-size: 30px;

    font-weight: 700;

    margin-top: 18px;

    color: var(--cyan);

    overflow-wrap: anywhere;

}

.card-description {

    color: var(--muted);

    font-size: 11px;

    margin-top: 10px;

    line-height: 1.5;

}


/* MAIN PANELS */

.panel {

    background: rgba(11,20,37,0.96);

    border: 1px solid var(--border);

    border-radius: 18px;

    padding: 24px;

    margin-top: 20px;

}

.panel-header {

    display: flex;

    justify-content: space-between;

    align-items: center;

    flex-wrap: wrap;

    gap: 10px;

    margin-bottom: 20px;

}

.panel-title {

    font-size: 16px;

    font-weight: 700;

}

.panel-subtitle {

    color: var(--muted);

    font-size: 11px;

    margin-top: 6px;

}

.live-tag {

    color: var(--cyan);

    font-size: 11px;

    letter-spacing: 1px;

}

.chart-container {

    height: 280px;

    position: relative;

}


/* ACTIVITY */

.activity-box {

    background: linear-gradient(
        100deg,
        rgba(0,229,255,0.07),
        rgba(50,133,255,0.04)
    );

    border: 1px solid var(--border);

    padding: 22px;

    border-radius: 15px;

    display: flex;

    justify-content: space-between;

    align-items: center;

    flex-wrap: wrap;

    gap: 20px;

}

.activity-title {

    color: var(--muted);

    font-size: 11px;

    letter-spacing: 1.5px;

    text-transform: uppercase;

}

.activity-value {

    color: var(--cyan);

    font-size: 19px;

    font-weight: 700;

    margin-top: 12px;

}

.score-circle {

    width: 85px;

    height: 85px;

    border-radius: 50%;

    display: flex;

    justify-content: center;

    align-items: center;

    border: 4px solid var(--cyan);

    box-shadow: 0 0 20px rgba(0,229,255,0.18);

    font-size: 22px;

    font-weight: 800;

    color: var(--cyan);

}


/* INFO */

.info-grid {

    display: grid;

    grid-template-columns: repeat(
        auto-fit,
        minmax(220px, 1fr)
    );

    gap: 14px;

    margin-top: 20px;

}

.info-item {

    background: var(--panel2);

    border-radius: 12px;

    padding: 17px;

}

.info-item h4 {

    color: var(--cyan);

    font-size: 12px;

    margin: 0 0 9px;

}

.info-item p {

    color: var(--muted);

    font-size: 11px;

    line-height: 1.7;

    margin: 0;

}


/* FOOTER */

.footer {

    text-align: center;

    padding: 28px 10px 10px;

    color: var(--muted);

    font-size: 11px;

    line-height: 1.8;

}


/* RESPONSIVE */

@media(max-width:600px) {

    body {

        padding: 15px;

    }

    .brand h1 {

        font-size: 17px;

    }

    .intro h2 {

        font-size: 23px;

    }

    .card-value {

        font-size: 25px;

    }

    .panel {

        padding: 17px;

    }

    .chart-container {

        height: 230px;

    }

}

</style>

</head>


<body>

<div class="container">


<!-- HEADER -->

<div class="header">

    <div class="brand">

        <div class="logo">W</div>

        <div>

            <h1>WI-FI CSI SENSING</h1>

            <p>CAMERA-FREE SIGNAL MONITORING SYSTEM</p>

        </div>

    </div>


    <div class="connection">

        <span class="dot" id="connectionDot"></span>

        <span id="connectionText">CONNECTING...</span>

    </div>

</div>


<!-- INTRO -->

<div class="intro">

    <h2>Human Sensing Dashboard</h2>

    <p>
        Real-time Wi-Fi Channel State Information monitoring
        powered by ESP32 and Python.
        <br>
        Observe signal changes and experimental movement indicators
        without using a camera.
    </p>

</div>


<!-- METRIC CARDS -->

<div class="grid">


    <div class="card">

        <div class="card-label">Packets Received</div>

        <div class="card-value" id="packets">0</div>

        <div class="card-description">
            Total CSI data packets collected from ESP32.
        </div>

    </div>


    <div class="card">

        <div class="card-label">Average Amplitude</div>

        <div class="card-value" id="average">0</div>

        <div class="card-description">
            Average strength of the measured CSI samples.
        </div>

    </div>


    <div class="card">

        <div class="card-label">Signal Variation</div>

        <div class="card-value" id="variation">0</div>

        <div class="card-description">
            Standard deviation of recent signal amplitudes.
        </div>

    </div>


    <div class="card">

        <div class="card-label">Adaptive Baseline</div>

        <div class="card-value" id="baseline">Learning...</div>

        <div class="card-description">
            Median of recent variation samples used as a reference.
        </div>

    </div>


</div>


<!-- GRAPH -->

<div class="panel">

    <div class="panel-header">

        <div>

            <div class="panel-title">
                Live CSI Signal Visualization
            </div>

            <div class="panel-subtitle">
                Real-time wireless signal amplitude
            </div>

        </div>

        <div class="live-tag">
            ● LIVE DATA
        </div>

    </div>


    <div class="chart-container">

        <canvas id="graph"></canvas>

    </div>

</div>


<!-- ACTIVITY -->

<div class="panel">

    <div class="panel-header">

        <div>

            <div class="panel-title">
                Signal Activity Analysis
            </div>

            <div class="panel-subtitle">
                Experimental adaptive signal monitoring
            </div>

        </div>

    </div>


    <div class="activity-box">

        <div>

            <div class="activity-title">
                Current Signal Activity
            </div>

            <div class="activity-value" id="activity">
                Initializing...
            </div>

            <div class="card-description">
                This indicates signal fluctuation, not confirmed human presence.
            </div>

        </div>


        <div class="score-circle" id="score">
            0
        </div>

    </div>

    <div class="card-description">
        Relative Fluctuation Score: 0–100.
        This is an experimental index, not a probability or confidence percentage.
    </div>

</div>


<!-- EXPLANATION -->

<div class="panel">

    <div class="panel-title">
        Understanding Your Dashboard
    </div>

    <div class="info-grid">


        <div class="info-item">

            <h4>What is Wi-Fi CSI?</h4>

            <p>
                Channel State Information describes how a wireless
                signal changes as it travels through an environment.
                Objects and movement can affect these signals.
            </p>

        </div>


        <div class="info-item">

            <h4>What is Signal Variation?</h4>

            <p>
                It measures how much recent CSI amplitude readings
                fluctuate over a rolling window.
            </p>

        </div>


        <div class="info-item">

            <h4>What is Adaptive Baseline?</h4>

            <p>
                The system learns a reference from recent signal
                variation measurements and compares new readings
                against it.
            </p>

        </div>


        <div class="info-item">

            <h4>What does the Score mean?</h4>

            <p>
                A higher score means the current signal variation
                is greater than its learned baseline.
                It does not prove that a person is moving.
            </p>

        </div>


    </div>

</div>


<!-- FOOTER -->

<div class="footer">

    WI-FI CSI HUMAN SENSING SYSTEM

    <br>

    ESP32 + ESP-IDF + Python + Flask

    <br>

    Experimental camera-free wireless sensing prototype

</div>


</div>


<script>


// ==========================================
// LIVE CHART
// ==========================================

const ctx = document.getElementById('graph');

const chart = new Chart(ctx, {

    type: 'line',

    data: {

        labels: [],

        datasets: [{

            label: 'CSI Amplitude',

            data: [],

            borderColor: '#00e5ff',

            backgroundColor: 'rgba(0,229,255,0.08)',

            borderWidth: 2,

            pointRadius: 0,

            fill: true,

            tension: 0.35

        }]

    },

    options: {

        responsive: true,

        maintainAspectRatio: false,

        animation: false,

        interaction: {

            intersect: false,

            mode: 'index'

        },

        plugins: {

            legend: {

                labels: {

                    color: '#8294ad'

                }

            }

        },

        scales: {

            x: {

                display: false

            },

            y: {

                ticks: {

                    color: '#8294ad'

                },

                grid: {

                    color: 'rgba(130,148,173,0.10)'

                }

            }

        }

    }

});


// ==========================================
// UPDATE DASHBOARD
// ==========================================

async function updateDashboard() {

    try {

        const response = await fetch('/data');

        if (!response.ok) {
            throw new Error('Server response error');
        }

        const result = await response.json();

        const s = result.stats;


        // METRICS

        document.getElementById('packets').textContent =
            Number(s.packets).toLocaleString();

        document.getElementById('average').textContent =
            s.average;

        document.getElementById('variation').textContent =
            s.variation;

        document.getElementById('baseline').textContent =
            s.baseline_ready ? s.baseline : 'Learning...';

        document.getElementById('score').textContent =
            s.movement_score;


        // ACTIVITY

        document.getElementById('activity').textContent =
            s.activity;


        // CONNECTION

        const dot = document.getElementById('connectionDot');

        const connectionText =
            document.getElementById('connectionText');

        connectionText.textContent = s.status.toUpperCase();

        dot.className = 'dot';

        if (s.status === 'Receiving CSI') {

            dot.classList.add('online');

        } else if (s.status.startsWith('Serial disconnected')) {

            dot.classList.add('offline');

        }


        // CHART

        chart.data.labels =
            result.values.map((_, i) => i + 1);

        chart.data.datasets[0].data =
            result.values;

        chart.update('none');


    } catch (error) {

        document.getElementById('connectionText').textContent =
            'DASHBOARD CONNECTION ERROR';

        document.getElementById('connectionDot').className =
            'dot offline';

    }

}


setInterval(updateDashboard, 500);

updateDashboard();


</script>


</body>

</html>
"""


# ==========================================
# START SERVER
# ==========================================

if __name__ == "__main__":

    Thread(
        target=read_csi,
        daemon=True
    ).start()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
