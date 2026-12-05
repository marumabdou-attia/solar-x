# ☀️ SOLAR X — Solar Car Intelligence

A small solar-powered car that **decides for itself** when to drive, when to turn toward the sun, and when to stop and charge, plus a live dashboard that shows what the car is "thinking".

An Arduino reads the battery and two light sensors. A Python dashboard receives the data, runs machine-learning models on it, and sends a command back to the car every few seconds.

---

## 💡 Why this project matters

- **Energy awareness:** the car knows how much battery is left and predicts *when it will run out*, instead of driving until it dies.
- **Smart sun tracking:** it turns toward the brighter side (hill climbing) to get the most out of the solar panel.
- **Safe by design:** the car starts stopped, and if the PC stops sending commands for 20 seconds it stops by itself.
- **Explainable AI:** every decision can be inspected in the dashboard (decision-tree rules, feature importance, a what-if simulator), so it is not a black box.
- **Low cost:** an Arduino, two LDRs, an L298N driver and a solar panel. Everything else is free software.

---

## ✨ Features

| Area | What it does |
|---|---|
| **Live** | Real-time battery %, light levels, and the car's current mode (MOVE / SEEK SUN / CHARGE) |
| **Battery** | Linear Regression predicts the remaining run time |
| **Sun & Light** | Sun-tracking score and light trend (brighter / darker / stable) |
| **AI Brain** | Decision Tree chooses the mode, with editable training table and what-if simulator |
| **Fault & Weather** | SVM detects faults (voltage drops, dead sensor); KNN recognises the weather (sunny, cloudy, sunset, passing cloud) |
| **Data** | Full history table and CSV download |
| **Smart extras** | EMA smoothing and z-score anomaly detection on voltage changes |

---

## 🧠 How it works

```
 ┌────────────────────┐   time, voltage, leftLight, rightLight    ┌──────────────────────┐
 │      Arduino       │ ────────────────────────────────────────▶ │  Python dashboard    │
 │  battery + 2 LDRs  │                                           │  (Streamlit + ML)    │
 │  L298N motors      │ ◀──────────────────────────────────────── │  Decision Tree, SVM, │
 └────────────────────┘        mode: M / S / C                    │  KNN, Regression     │
                                                                  └──────────────────────┘
```

The three modes:

- **M — Move:** drive forward.
- **S — Seek sun:** compare the left and right light sensors and turn toward the brighter one until they are balanced.
- **C — Charge:** stop and let the panel charge the battery.

The decision tree uses two inputs: **battery voltage** and **average light**.

---

## 🗂️ Project structure

```
solar_car_project/
├── dashboard.py            # Streamlit dashboard + all the algorithms
├── plot_results.py         # Builds results.png from data.csv (for reports)
├── solar_car/
│   └── solar_car.ino       # Arduino code (sensors, motors, failsafe)
├── .streamlit/
│   └── config.toml         # Dashboard theme colours
├── requirements.txt        # Python libraries
├── run.bat                 # One-click start on Windows
└── README.md
```

---

## 🔧 Hardware

- Arduino (Uno or similar)
- L298N motor driver + 2 DC motors
- 2 × LDR light sensors (left and right) on `A1` and `A2`
- Battery voltage divider (10 kΩ + 10 kΩ) on `A0`
- Solar panel + **charge controller** + lithium cell

| Pin | Purpose |
|---|---|
| `A0` | Battery voltage (through the divider) |
| `A1` / `A2` | Left / right LDR |
| `5, 8, 9` | Left motor (ENA, IN1, IN2) |
| `6, 10, 11` | Right motor (ENB, IN3, IN4) |

---

## 🚀 Getting started

**1. Upload the Arduino code**
Open `solar_car/solar_car.ino` in the Arduino IDE and upload it to the board.

**2. Run the dashboard**

Windows: double-click `run.bat`.

Any system:
```bash
pip install -r requirements.txt
python -m streamlit run dashboard.py
```

The dashboard opens at `http://localhost:8501`. It finds the Arduino port by itself. If no board is connected, it shows **sample data** so you can still explore it.

**3. Make a report figure (optional)**
```bash
python plot_results.py
```
This reads `data.csv` (created while the dashboard runs with a board) and saves `results.png`.

---

## ⚠️ Safety notes

- Test the car with the **wheels lifted** first.
- Always use a **charge controller** with the solar panel.
- Never discharge a lithium cell below about **3.0 V**.
- Keep battery voltage **under 10 V** because of the 10 kΩ + 10 kΩ divider on `A0`.
- Close the Arduino IDE **Serial Monitor** before running the dashboard, since both need the same port.

---

## 📌 Current limitations

- The Decision Tree, SVM and KNN are trained on **sample / generated data**. The accuracy numbers in the dashboard describe that data, not real road tests. Replace the tables with your own logged readings to get real results.
- Light thresholds (`LIGHT_TOLERANCE`) and battery limits depend on your sensors and cell, so tune them for your build.

## 🛣️ Ideas for the future

- Train the models on real logged data from `data.csv`
- Add GPS or wheel encoders for distance and speed
- Wireless link (Bluetooth / Wi-Fi) instead of a USB cable
- Mobile-friendly dashboard

---

## 🛠️ Built with

- **Python:** Streamlit, scikit-learn, NumPy, pandas, Plotly, Matplotlib, PySerial
- **C++ (Arduino):** sensor reading, motor control, failsafe
- **Machine learning:** Decision Tree, SVM, KNN, Linear Regression
