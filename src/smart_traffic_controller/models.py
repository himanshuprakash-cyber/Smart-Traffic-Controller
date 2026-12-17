"""Domain models and simulation state for Smart Traffic Controller."""

from __future__ import annotations

from dataclasses import dataclass, field
import pygame

from .config import (
    DEFAULT_STOP,
    DIRECTION_SPECS,
    INITIAL_X,
    INITIAL_Y,
    MID_COORDS,
    MOVING_GAP,
    NO_OF_SIGNALS,
    ROTATION_ANGLE,
    STOP_GAP,
    STOP_LINES,
    VEHICLE_SPEEDS,
    vehicle_image_path,
)


class TrafficSignal:
    """Represents a traffic light controller for one intersection direction."""

    def __init__(self, red: int, yellow: int, green: int, minimum: int, maximum: int) -> None:
        self.red = red
        self.yellow = yellow
        self.green = green
        self.minimum = minimum
        self.maximum = maximum
        self.signalText: int | str = "30"
        self.totalGreenTime = 0


def _initial_vehicles() -> dict[str, dict]:
    return {
        direction: {0: [], 1: [], 2: [], "crossed": 0}
        for direction in DIRECTION_SPECS
    }


def _initial_stops() -> dict[str, list[int]]:
    return {
        direction: [stop_pos, stop_pos, stop_pos]
        for direction, stop_pos in DEFAULT_STOP.items()
    }


@dataclass
class SimulationState:
    """Holds mutable simulation state across signals, lanes, and vehicles."""

    signals: list[TrafficSignal] = field(default_factory=list)
    time_elapsed: int = 0
    current_green: int = 0
    next_green: int = 1 % NO_OF_SIGNALS
    current_yellow: int = 0
    x: dict[str, list[float]] = field(
        default_factory=lambda: {d: list(vals) for d, vals in INITIAL_X.items()}
    )
    y: dict[str, list[float]] = field(
        default_factory=lambda: {d: list(vals) for d, vals in INITIAL_Y.items()}
    )
    vehicles: dict[str, dict] = field(default_factory=_initial_vehicles)
    stops: dict[str, list[int]] = field(default_factory=_initial_stops)
    vehicle_count_texts: list[str] = field(default_factory=lambda: ["0", "0", "0", "0"])
    sprites: pygame.sprite.Group = field(default_factory=pygame.sprite.Group)


class Vehicle(pygame.sprite.Sprite):
    """Animated vehicle sprite queued in a lane and moving through the intersection."""

    def __init__(
        self,
        lane: int,
        vehicle_class: str,
        direction_number: int,
        direction: str,
        will_turn: int,
        state: SimulationState,
    ) -> None:
        super().__init__()
        self.lane = lane
        self.vehicleClass = vehicle_class
        self.speed = VEHICLE_SPEEDS[vehicle_class]
        self.direction_number = direction_number
        self.direction = direction
        self.state = state
        self.x = state.x[direction][lane]
        self.y = state.y[direction][lane]
        self.crossed = 0
        self.willTurn = will_turn
        self.turned = 0
        self.rotateAngle = 0

        lane_queue = state.vehicles[direction][lane]
        lane_queue.append(self)
        self.index = len(lane_queue) - 1

        image_path = str(vehicle_image_path(direction, vehicle_class))
        self.originalImage = pygame.image.load(image_path)
        self.currentImage = pygame.image.load(image_path)

        spec = DIRECTION_SPECS[direction]
        forward = spec["forward"]
        is_horizontal = spec["axis"] == "x"

        if len(lane_queue) > 1 and lane_queue[self.index - 1].crossed == 0:
            prev_vehicle = lane_queue[self.index - 1]
            prev_rect = prev_vehicle.currentImage.get_rect()
            prev_size = prev_rect.width if is_horizontal else prev_rect.height
            self.stop = prev_vehicle.stop - forward * (prev_size + STOP_GAP)
        else:
            self.stop = DEFAULT_STOP[direction]

        own_rect = self.currentImage.get_rect()
        own_size = own_rect.width if is_horizontal else own_rect.height
        offset = forward * (own_size + STOP_GAP)
        if is_horizontal:
            state.x[direction][lane] -= offset
        else:
            state.y[direction][lane] -= offset
        state.stops[direction][lane] -= offset

        state.sprites.add(self)

    def render(self, screen: pygame.Surface) -> None:
        """Draw the vehicle sprite onto the Pygame display surface."""
        screen.blit(self.currentImage, (self.x, self.y))

    def _lead_edge(self, rect: pygame.Rect, axis: str, forward: int) -> float:
        coord = self.x if axis == "x" else self.y
        size = rect.width if axis == "x" else rect.height
        return coord + size if forward > 0 else coord

    def _has_crossed_stop_line(self, rect: pygame.Rect, spec: dict) -> bool:
        edge = self._lead_edge(rect, spec["axis"], spec["forward"])
        stop_line = STOP_LINES[self.direction]
        return edge > stop_line if spec["forward"] > 0 else edge < stop_line

    def _before_turn_midpoint(self, rect: pygame.Rect, spec: dict) -> bool:
        edge = self._lead_edge(rect, spec["axis"], spec["forward"])
        mid = MID_COORDS[self.direction][spec["axis"]]
        return edge < mid if spec["forward"] > 0 else edge > mid

    def _can_advance_on_axis(self, rect: pygame.Rect, spec: dict) -> bool:
        axis = spec["axis"]
        forward = spec["forward"]
        edge = self._lead_edge(rect, axis, forward)
        signal_is_green = (
            self.state.current_green == spec["index"] and self.state.current_yellow == 0
        )
        within_stop = edge <= self.stop if forward > 0 else edge >= self.stop
        if not (within_stop or self.crossed == 1 or signal_is_green):
            return False

        if self.index == 0:
            return True
        prev = self.state.vehicles[self.direction][self.lane][self.index - 1]
        if prev.turned == 1:
            return True

        prev_rect = prev.currentImage.get_rect()
        if forward > 0:
            prev_rear = prev.x if axis == "x" else prev.y
            return edge < prev_rear - MOVING_GAP
        prev_far = (prev.x + prev_rect.width) if axis == "x" else (prev.y + prev_rect.height)
        return edge > prev_far + MOVING_GAP

    def _can_advance_post_turn(self, rect: pygame.Rect, spec: dict) -> bool:
        if self.index == 0:
            return True
        prev = self.state.vehicles[self.direction][self.lane][self.index - 1]
        prev_rect = prev.currentImage.get_rect()
        turn_axis = spec["turn_axis"]
        turn_forward = spec["turn_forward"]
        main_axis = spec["axis"]
        main_forward = spec["forward"]

        # Check gap along post-turn axis
        turn_edge = self._lead_edge(rect, turn_axis, turn_forward)
        if turn_forward > 0:
            prev_turn_edge = prev.y if turn_axis == "y" else prev.x
            if turn_edge < prev_turn_edge - MOVING_GAP:
                return True
        else:
            prev_turn_far = (
                (prev.y + prev_rect.height) if turn_axis == "y" else (prev.x + prev_rect.width)
            )
            if turn_edge > prev_turn_far + MOVING_GAP:
                return True

        # Or clear on pre-turn axis
        main_edge = self._lead_edge(rect, main_axis, main_forward)
        prev_main_coord = prev.x if main_axis == "x" else prev.y
        if main_forward > 0:
            return main_edge < prev_main_coord - MOVING_GAP
        return main_edge > prev_main_coord + MOVING_GAP

    def _step_along_axis(self, axis: str, delta: float) -> None:
        if axis == "x":
            self.x += delta
        else:
            self.y += delta

    def move(self) -> None:
        """Advance the vehicle by one tick based on signals, turns, and gaps."""
        spec = DIRECTION_SPECS[self.direction]
        rect = self.currentImage.get_rect()

        if self.crossed == 0 and self._has_crossed_stop_line(rect, spec):
            self.crossed = 1
            self.state.vehicles[self.direction]["crossed"] += 1

        if self.willTurn == 1 and not self._before_turn_midpoint(rect, spec):
            if self.turned == 0:
                self.rotateAngle += ROTATION_ANGLE
                self.currentImage = pygame.transform.rotate(
                    self.originalImage, -self.rotateAngle
                )
                dx, dy = spec["turn_delta"]
                self.x += dx
                self.y += dy
                if self.rotateAngle == 90:
                    self.turned = 1
            elif self._can_advance_post_turn(rect, spec):
                self._step_along_axis(spec["turn_axis"], spec["turn_forward"] * self.speed)
            return

        if self._can_advance_on_axis(rect, spec):
            self._step_along_axis(spec["axis"], spec["forward"] * self.speed)
