"""Configuration constants, coordinates, and asset paths for Smart Traffic Controller."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = PROJECT_ROOT / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
SIGNALS_DIR = IMAGES_DIR / "signals"
BACKGROUND_IMAGE_PATH = IMAGES_DIR / "mod_int.png"

# Display & simulation settings
SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 800
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)
WINDOW_CAPTION = "SIMULATION"

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# Default signal timings (seconds)
DEFAULT_RED = 150
DEFAULT_YELLOW = 5
DEFAULT_GREEN = 20
DEFAULT_MINIMUM = 10
DEFAULT_MAXIMUM = 60
NO_OF_SIGNALS = 4
SIM_TIME = 300
DETECTION_TIME = 5
NO_OF_LANES = 2

# Average crossing times (seconds) used in weighted green-time formula
CROSSING_TIMES = {
    "car": 2,
    "bike": 1,
    "rickshaw": 2.25,
    "bus": 2.5,
    "truck": 2.5,
}

# Average vehicle speeds (pixels per frame)
VEHICLE_SPEEDS = {
    "car": 2.25,
    "bus": 1.8,
    "truck": 1.8,
    "rickshaw": 2.0,
    "bike": 2.5,
}

VEHICLE_TYPES = {
    0: "car",
    1: "bus",
    2: "truck",
    3: "rickshaw",
    4: "bike",
}

DIRECTION_NUMBERS = {
    0: "right",
    1: "down",
    2: "left",
    3: "up",
}

# Initial spawn coordinates per direction and lane
INITIAL_X = {
    "right": [0, 0, 0],
    "down": [755, 727, 697],
    "left": [1400, 1400, 1400],
    "up": [602, 627, 657],
}

INITIAL_Y = {
    "right": [348, 370, 398],
    "down": [0, 0, 0],
    "left": [498, 466, 436],
    "up": [800, 800, 800],
}

# Signal, timer, and counter HUD coordinates
SIGNAL_COORDS = [(530, 230), (810, 230), (810, 570), (530, 570)]
SIGNAL_TIMER_COORDS = [(530, 210), (810, 210), (810, 550), (530, 550)]
VEHICLE_COUNT_COORDS = [(480, 210), (880, 210), (880, 550), (480, 550)]
TIME_ELAPSED_COORDS = (1100, 50)

# Stop lines and intersection turning midpoints
STOP_LINES = {"right": 590, "down": 330, "left": 800, "up": 535}
DEFAULT_STOP = {"right": 580, "down": 320, "left": 810, "up": 545}

MID_COORDS = {
    "right": {"x": 705, "y": 445},
    "down": {"x": 695, "y": 450},
    "left": {"x": 695, "y": 425},
    "up": {"x": 695, "y": 400},
}

ROTATION_ANGLE = 3
STOP_GAP = 15
MOVING_GAP = 15
VEHICLE_SPAWN_INTERVAL = 0.75

# Direction geometry specs used by Vehicle movement and queuing
DIRECTION_SPECS = {
    "right": {
        "index": 0,
        "axis": "x",
        "forward": 1,
        "turn_axis": "y",
        "turn_forward": 1,
        "turn_delta": (2.0, 1.8),
    },
    "down": {
        "index": 1,
        "axis": "y",
        "forward": 1,
        "turn_axis": "x",
        "turn_forward": -1,
        "turn_delta": (-2.5, 2.0),
    },
    "left": {
        "index": 2,
        "axis": "x",
        "forward": -1,
        "turn_axis": "y",
        "turn_forward": -1,
        "turn_delta": (-1.8, -2.5),
    },
    "up": {
        "index": 3,
        "axis": "y",
        "forward": -1,
        "turn_axis": "x",
        "turn_forward": 1,
        "turn_delta": (1.0, -1.0),
    },
}


def vehicle_image_path(direction: str, vehicle_class: str) -> Path:
    """Return the sprite path for a given direction and vehicle class."""
    return IMAGES_DIR / direction / f"{vehicle_class}.png"


def signal_image_path(color: str) -> Path:
    """Return the signal light image path for red, yellow, or green."""
    return SIGNALS_DIR / f"{color}.png"
