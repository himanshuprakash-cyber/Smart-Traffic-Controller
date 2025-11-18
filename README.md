# Smart-Traffic-Controller
Smart Traffic Management System is an intelligent algorithm-based application developed to optimize and control traffic signals dynamically using real-time data. 

The main technologies used in this Smart Traffic Controller Simulation project are:
1. Programming Language (Python): The core programming language for implementing all algorithms, simulation logic, and object-oriented design.
2. Libraries and Frameworks (Pygame): Used for 2D graphics rendering, game loop control, and handling keyboard/mouse events for the simulation.
3. Threading (Python Standard Library): Enables concurrent execution of vehicle generation, signal control, and simulation timing for realistic, real-time interaction.
   Algorithmic Concepts
4. Object-Oriented Programming (OOP): Classes for vehicles and signals model real-world entities using inheritance and encapsulation.
5. Randomization: The random module is used for generating stochastic arrival times, vehicle directions, and movement scenarios for simulation realism.
6. YOLO (You Only Look Once) Detection: Comments in the code indicate plans for future integration of YOLO-based computer vision (for actual vehicle                                                              detection), though this was not included in the active simulation.
7. Operating System Integration: The use of functions like os.system() and os._exit() for system-level voice feedback and simulation control.

Algorithm Used :
1. Weighted Green Time Calculation
The core logic dynamically adjusts the green signal duration for each direction based on how many cars, buses, trucks, rickshaws, and bikes are waiting at the signal.

       Each vehicle type is assigned an average crossing time:
                Car: 2 seconds
                Bike: 1 second
                Rickshaw: 2.25 seconds
                Bus: 2.5 seconds
                Truck: 2.5 seconds

       Green time is calculated as: 
                 Green Time = [(No. * Time-crossing)Car + (No. * Time-crossing)Bike + (No. * Time-crossing)Rickshaw + (No. * Time crossing) Bus (No. * Time-crossing)Truck /(No. of lanes + 1)]


2. Round-Robin and Timer-based Signal Switching
Signals rotate in a round-robin sequence (i.e., each gets green turn after the other), but the duration is adjusted using the above formula.
Threaded timers handle signal countdown and automatically trigger the switch from green to yellow to red.

3. Queue Management and Vehicle Movement
Each lane/direction maintains a queue of vehicles.
Vehicles only move if the signal in their direction is green; turning and lane discipline use conditional logic for animation and collision avoidance.

Requirements:
1.     Python 3.11.5
2.     pip install pygame==2.6.1




