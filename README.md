# Smart-Traffic-Controller

Smart Traffic Management System is an algorithm-based 2D traffic intersection simulation developed in Python and Pygame to dynamically adjust traffic signal timings based on real-time lane vehicle counts.

## Project Structure

```text
.
├── main.py                                # Primary entry point
├── traffic_controller.py                  # Backward-compatible entry point
├── requirements.txt                       # Python dependencies
├── README.md
├── LICENSE
├── .gitignore
├── src/
│   └── smart_traffic_controller/
│       ├── __init__.py
│       ├── config.py                      # Constants, coordinates, and asset paths
│       ├── models.py                      # TrafficSignal, Vehicle, SimulationState
│       ├── simulation.py                  # Signal timing, green-time math, spawner
│       └── app.py                         # Pygame loop & rendering
├── assets/
│   └── images/
│       ├── mod_int.png                    # Intersection background
│       ├── signals/                       # red.png, yellow.png, green.png
│       ├── down/                          # Vehicle sprites heading down
│       ├── left/                          # Vehicle sprites heading left
│       ├── right/                         # Vehicle sprites heading right
│       └── up/                            # Vehicle sprites heading up
├── tests/
│   └── test_simulation.py                 # Asset & signal timing unit tests
└── legacy/
    └── reference/                         # Archived unused sample images
        ├── car1.png
        ├── car2.jpg
        └── intersection.jpg
```

## Technologies Used
1. **Python & Pygame:** 2D graphics rendering, event loop, and sprite animation.
2. **Threading:** Concurrent vehicle generation, signal countdowns, and simulation elapsed-time tracking.
3. **Object-Oriented Design:** `TrafficSignal`, `Vehicle`, and `SimulationState` models.
4. **Randomization:** Stochastic vehicle arrivals, lane assignments, and turn behavior.

## Algorithm Used
### 1. Weighted Green Time Calculation
Each vehicle type waiting in the upcoming signal's lanes is weighted by an average crossing time:
- Car: `2` seconds
- Bike: `1` second
- Rickshaw: `2.25` seconds
- Bus: `2.5` seconds
- Truck: `2.5` seconds

```text
Green Time = ceil(
    (noOfCars * 2 + noOfBikes * 1 + noOfRickshaws * 2.25 + noOfBuses * 2.5 + noOfTrucks * 2.5)
    / (noOfLanes + 1)
)
```
The resulting duration is clamped between `10` and `60` seconds.

### 2. Round-Robin & Timer-Based Switching
Signals rotate in sequence (`right` → `down` → `left` → `up`) with dynamic green durations, fixed yellow transitions, and collision-free queuing/turning per lane.

## Setup & Running

### Prerequisites
- Python 3.11+
- `pygame==2.6.1`

### Install & Run
```bash
pip install -r requirements.txt
python main.py
```
*(You can also run `python traffic_controller.py`.)*

### Run Unit Tests
```bash
python -m unittest discover -s tests -v
```
