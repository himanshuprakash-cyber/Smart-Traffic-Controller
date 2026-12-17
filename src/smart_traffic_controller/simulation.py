"""Signal timing, weighted green-time calculation, and vehicle spawning logic."""

from __future__ import annotations

import math
import os
import random
import sys
import threading
import time

from .config import (
    CROSSING_TIMES,
    DEFAULT_GREEN,
    DEFAULT_MAXIMUM,
    DEFAULT_MINIMUM,
    DEFAULT_RED,
    DEFAULT_STOP,
    DEFAULT_YELLOW,
    DETECTION_TIME,
    DIRECTION_NUMBERS,
    NO_OF_LANES,
    NO_OF_SIGNALS,
    SIM_TIME,
    VEHICLE_SPAWN_INTERVAL,
    VEHICLE_TYPES,
)
from .models import SimulationState, TrafficSignal, Vehicle


def calculate_green_time(
    counts: dict[str, int],
    no_of_lanes: int = NO_OF_LANES,
    minimum: int = DEFAULT_MINIMUM,
    maximum: int = DEFAULT_MAXIMUM,
) -> int:
    """Compute weighted green signal duration (seconds), clamped to [minimum, maximum]."""
    weighted_sum = sum(
        counts.get(vtype, 0) * weight for vtype, weight in CROSSING_TIMES.items()
    )
    green_time = math.ceil(weighted_sum / (no_of_lanes + 1))
    return max(minimum, min(maximum, green_time))


def initialize_signals(state: SimulationState) -> None:
    """Populate the four TrafficSignal instances with default timers."""
    ts1 = TrafficSignal(0, DEFAULT_YELLOW, DEFAULT_GREEN, DEFAULT_MINIMUM, DEFAULT_MAXIMUM)
    ts2 = TrafficSignal(
        ts1.red + ts1.yellow + ts1.green,
        DEFAULT_YELLOW,
        DEFAULT_GREEN,
        DEFAULT_MINIMUM,
        DEFAULT_MAXIMUM,
    )
    ts3 = TrafficSignal(
        DEFAULT_RED, DEFAULT_YELLOW, DEFAULT_GREEN, DEFAULT_MINIMUM, DEFAULT_MAXIMUM
    )
    ts4 = TrafficSignal(
        DEFAULT_RED, DEFAULT_YELLOW, DEFAULT_GREEN, DEFAULT_MINIMUM, DEFAULT_MAXIMUM
    )
    state.signals.extend([ts1, ts2, ts3, ts4])


def set_next_green_time(state: SimulationState) -> int:
    """Count waiting vehicles for the upcoming green signal and set its green duration."""
    upcoming_dir = DIRECTION_NUMBERS[state.next_green]
    if sys.platform == "darwin":
        next_announce = DIRECTION_NUMBERS[(state.current_green + 1) % NO_OF_SIGNALS]
        os.system(f"say detecting vehicles, {next_announce}")

    counts = {vtype: 0 for vtype in CROSSING_TIMES}
    # Lane 0 is dedicated to bikes
    for vehicle in state.vehicles[upcoming_dir][0]:
        if vehicle.crossed == 0:
            counts["bike"] += 1

    # Lanes 1 and 2 carry cars, buses, trucks, and rickshaws
    for lane in (1, 2):
        for vehicle in state.vehicles[upcoming_dir][lane]:
            if vehicle.crossed == 0 and vehicle.vehicleClass in counts:
                counts[vehicle.vehicleClass] += 1

    green_time = calculate_green_time(counts)
    print("Green Time: ", green_time)
    state.signals[(state.current_green + 1) % NO_OF_SIGNALS].green = green_time
    return green_time


def update_signal_values(state: SimulationState) -> None:
    """Decrement active red/yellow/green counters by one second."""
    for i in range(NO_OF_SIGNALS):
        if i == state.current_green:
            if state.current_yellow == 0:
                state.signals[i].green -= 1
                state.signals[i].totalGreenTime += 1
            else:
                state.signals[i].yellow -= 1
        else:
            state.signals[i].red -= 1


def print_status(state: SimulationState) -> None:
    """Print current signal countdowns to stdout."""
    for i in range(NO_OF_SIGNALS):
        sig = state.signals[i]
        if i == state.current_green:
            label = " GREEN" if state.current_yellow == 0 else "YELLOW"
        else:
            label = "   RED"
        print(f"{label} TS {i + 1} -> r: {sig.red}  y: {sig.yellow}  g: {sig.green}")
    print()


def run_signal_cycle(state: SimulationState) -> None:
    """Continuously advance signals through green, yellow, and red phases."""
    while True:
        while state.signals[state.current_green].green > 0:
            print_status(state)
            update_signal_values(state)
            upcoming_idx = (state.current_green + 1) % NO_OF_SIGNALS
            if state.signals[upcoming_idx].red == DETECTION_TIME:
                thread = threading.Thread(
                    name="detection",
                    target=set_next_green_time,
                    args=(state,),
                    daemon=True,
                )
                thread.start()
            time.sleep(1)

        state.current_yellow = 1
        state.vehicle_count_texts[state.current_green] = "0"
        active_dir = DIRECTION_NUMBERS[state.current_green]
        for lane in range(3):
            state.stops[active_dir][lane] = DEFAULT_STOP[active_dir]
            for vehicle in state.vehicles[active_dir][lane]:
                vehicle.stop = DEFAULT_STOP[active_dir]

        while state.signals[state.current_green].yellow > 0:
            print_status(state)
            update_signal_values(state)
            time.sleep(1)

        state.current_yellow = 0
        current_signal = state.signals[state.current_green]
        current_signal.green = DEFAULT_GREEN
        current_signal.yellow = DEFAULT_YELLOW
        current_signal.red = DEFAULT_RED

        state.current_green = state.next_green
        state.next_green = (state.current_green + 1) % NO_OF_SIGNALS
        state.signals[state.next_green].red = (
            state.signals[state.current_green].yellow
            + state.signals[state.current_green].green
        )


def generate_vehicles(state: SimulationState) -> None:
    """Spawn randomized vehicles across lanes and directions at fixed intervals."""
    thresholds = (400, 800, 900, 1000)
    while True:
        vehicle_type = random.randint(0, 4)
        lane_number = 0 if vehicle_type == 4 else random.randint(0, 1) + 1
        will_turn = 1 if (lane_number == 2 and random.randint(0, 4) <= 2) else 0

        roll = random.randint(0, 999)
        direction_number = 0
        for idx, limit in enumerate(thresholds):
            if roll < limit:
                direction_number = idx
                break

        Vehicle(
            lane_number,
            VEHICLE_TYPES[vehicle_type],
            direction_number,
            DIRECTION_NUMBERS[direction_number],
            will_turn,
            state,
        )
        time.sleep(VEHICLE_SPAWN_INTERVAL)


def track_simulation_time(state: SimulationState, sim_time: int = SIM_TIME) -> None:
    """Increment elapsed seconds and print throughput summary when sim_time completes."""
    while True:
        state.time_elapsed += 1
        time.sleep(1)
        if state.time_elapsed == sim_time:
            total_vehicles = 0
            print("Lane-wise Vehicle Counts")
            for i in range(NO_OF_SIGNALS):
                crossed = state.vehicles[DIRECTION_NUMBERS[i]]["crossed"]
                print(f"Lane {i + 1}: {crossed}")
                total_vehicles += crossed
            print("Total vehicles passed: ", total_vehicles)
            print("Total time passed: ", state.time_elapsed)
            print(
                "No. of vehicles passed per unit time: ",
                float(total_vehicles) / float(state.time_elapsed),
            )
            os._exit(0)
