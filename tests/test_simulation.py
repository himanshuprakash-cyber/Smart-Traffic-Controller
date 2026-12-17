"""Unit tests for Smart Traffic Controller configuration, assets, models, and timing."""

from pathlib import Path
import sys
import types
import unittest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

# Allow running non-rendering unit tests even in environments without pygame installed
if "pygame" not in sys.modules:
    pygame_stub = types.ModuleType("pygame")
    sprite_mod = types.ModuleType("pygame.sprite")
    image_mod = types.ModuleType("pygame.image")
    transform_mod = types.ModuleType("pygame.transform")

    class _Rect:
        def __init__(self, width: int = 30, height: int = 20) -> None:
            self.width = width
            self.height = height

    class _Surface:
        def get_rect(self) -> _Rect:
            return _Rect()

    class _Sprite:
        pass

    class _Group(list):
        def add(self, item) -> None:
            self.append(item)

    sprite_mod.Sprite = _Sprite
    sprite_mod.Group = _Group
    image_mod.load = lambda _path: _Surface()
    transform_mod.rotate = lambda surf, _angle: surf
    pygame_stub.sprite = sprite_mod
    pygame_stub.image = image_mod
    pygame_stub.transform = transform_mod
    sys.modules["pygame"] = pygame_stub

from smart_traffic_controller.config import (
    BACKGROUND_IMAGE_PATH,
    DEFAULT_MAXIMUM,
    DEFAULT_MINIMUM,
    DIRECTION_NUMBERS,
    VEHICLE_TYPES,
    signal_image_path,
    vehicle_image_path,
)
from smart_traffic_controller.models import SimulationState, Vehicle
from smart_traffic_controller.simulation import (
    calculate_green_time,
    initialize_signals,
    set_next_green_time,
    update_signal_values,
)


class SmartTrafficControllerTests(unittest.TestCase):
    def test_all_required_assets_exist(self) -> None:
        self.assertTrue(BACKGROUND_IMAGE_PATH.is_file(), f"Missing {BACKGROUND_IMAGE_PATH}")
        for color in ("red", "yellow", "green"):
            self.assertTrue(signal_image_path(color).is_file(), f"Missing signal {color}")
        for direction in DIRECTION_NUMBERS.values():
            for vtype in VEHICLE_TYPES.values():
                self.assertTrue(
                    vehicle_image_path(direction, vtype).is_file(),
                    f"Missing sprite {direction}/{vtype}",
                )

    def test_calculate_green_time_clamping_and_weighting(self) -> None:
        self.assertEqual(calculate_green_time({}), DEFAULT_MINIMUM)
        self.assertEqual(calculate_green_time({"car": 100, "bus": 50}), DEFAULT_MAXIMUM)
        self.assertEqual(calculate_green_time({"car": 6, "bike": 4, "bus": 2}), DEFAULT_MINIMUM)
        self.assertEqual(calculate_green_time({"car": 10, "bus": 10, "bike": 10}), 19)

    def test_initialize_and_tick_signals(self) -> None:
        state = SimulationState()
        initialize_signals(state)
        self.assertEqual(len(state.signals), 4)
        initial_green = state.signals[0].green
        initial_red_1 = state.signals[1].red
        update_signal_values(state)
        self.assertEqual(state.signals[0].green, initial_green - 1)
        self.assertEqual(state.signals[0].totalGreenTime, 1)
        self.assertEqual(state.signals[1].red, initial_red_1 - 1)

    def test_vehicle_queuing_movement_and_detection(self) -> None:
        state = SimulationState()
        initialize_signals(state)
        for idx, direction in DIRECTION_NUMBERS.items():
            v1 = Vehicle(1, "car", idx, direction, 0, state)
            v2 = Vehicle(1, "bus", idx, direction, 0, state)
            self.assertEqual(v1.index, 0)
            self.assertEqual(v2.index, 1)
            start_pos = (v1.x, v1.y)
            v1.move()
            self.assertNotEqual((v1.x, v1.y), start_pos)

        state.next_green = 1
        green_time = set_next_green_time(state)
        self.assertGreaterEqual(green_time, DEFAULT_MINIMUM)
        self.assertLessEqual(green_time, DEFAULT_MAXIMUM)


if __name__ == "__main__":
    unittest.main()
