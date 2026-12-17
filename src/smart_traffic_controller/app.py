"""Pygame application loop and runtime bootstrap for Smart Traffic Controller."""

from __future__ import annotations

import sys
import threading
import pygame

from .config import (
    BACKGROUND_IMAGE_PATH,
    BLACK,
    DIRECTION_NUMBERS,
    NO_OF_SIGNALS,
    SCREEN_SIZE,
    SIGNAL_COORDS,
    SIGNAL_TIMER_COORDS,
    TIME_ELAPSED_COORDS,
    VEHICLE_COUNT_COORDS,
    WHITE,
    WINDOW_CAPTION,
    signal_image_path,
)
from .models import SimulationState
from .simulation import (
    generate_vehicles,
    initialize_signals,
    run_signal_cycle,
    track_simulation_time,
)


def _initialize_and_run_signals(state: SimulationState) -> None:
    initialize_signals(state)
    run_signal_cycle(state)


def main() -> None:
    """Start the Pygame traffic intersection simulation."""
    pygame.init()
    state = SimulationState()

    threading.Thread(
        name="simulationTime",
        target=track_simulation_time,
        args=(state,),
        daemon=True,
    ).start()
    threading.Thread(
        name="initialization",
        target=_initialize_and_run_signals,
        args=(state,),
        daemon=True,
    ).start()

    background = pygame.image.load(str(BACKGROUND_IMAGE_PATH))
    screen = pygame.display.set_mode(SCREEN_SIZE)
    pygame.display.set_caption(WINDOW_CAPTION)

    red_signal = pygame.image.load(str(signal_image_path("red")))
    yellow_signal = pygame.image.load(str(signal_image_path("yellow")))
    green_signal = pygame.image.load(str(signal_image_path("green")))
    font = pygame.font.Font(None, 30)

    threading.Thread(
        name="generateVehicles",
        target=generate_vehicles,
        args=(state,),
        daemon=True,
    ).start()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        screen.blit(background, (0, 0))

        # Wait briefly until background thread populates signals
        if len(state.signals) == NO_OF_SIGNALS:
            for i in range(NO_OF_SIGNALS):
                sig = state.signals[i]
                if i == state.current_green:
                    if state.current_yellow == 1:
                        sig.signalText = "STOP" if sig.yellow == 0 else sig.yellow
                        screen.blit(yellow_signal, SIGNAL_COORDS[i])
                    else:
                        sig.signalText = "SLOW" if sig.green == 0 else sig.green
                        screen.blit(green_signal, SIGNAL_COORDS[i])
                else:
                    if sig.red <= 10:
                        sig.signalText = "GO" if sig.red == 0 else sig.red
                    else:
                        sig.signalText = "---"
                    screen.blit(red_signal, SIGNAL_COORDS[i])

            for i in range(NO_OF_SIGNALS):
                signal_text = font.render(str(state.signals[i].signalText), True, WHITE, BLACK)
                screen.blit(signal_text, SIGNAL_TIMER_COORDS[i])

                crossed_count = state.vehicles[DIRECTION_NUMBERS[i]]["crossed"]
                count_text = font.render(str(crossed_count), True, BLACK, WHITE)
                screen.blit(count_text, VEHICLE_COUNT_COORDS[i])

        time_text = font.render(f"Time Elapsed: {state.time_elapsed}", True, BLACK, WHITE)
        screen.blit(time_text, TIME_ELAPSED_COORDS)

        for vehicle in list(state.sprites):
            screen.blit(vehicle.currentImage, [vehicle.x, vehicle.y])
            vehicle.move()

        pygame.display.update()
