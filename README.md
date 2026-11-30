# 3D OpenGL Car Simulation & Autonomous Navigation Game

An interactive 3D driving and obstacle-avoidance game built in Python using **PyOpenGL**, **GLUT**, and **GLU**. The project implements custom 3D geometric rendering, multi-viewport camera perspectives, kinematic vehicle physics, and an autonomous target-seeking mode.

## Key Features
* **Multi-Perspective Camera System:** Switch dynamically between **First-Person Cockpit View** (with a custom 2D HUD windshield overlay), **Third-Person Chase View**, and **Top-Down Tactical View** (`J` / `K` / `L`).
* **Real-Time Rear-View Mirror:** Secondary OpenGL viewport (`glViewport`) rendering a live backward-facing 3D perspective in the upper-right corner during gameplay.
* **Autonomous Navigation ("Auto-Collect" Mode):** Press `V` to toggle an autonomous steering algorithm that calculates Euclidean distances and angular deltas (`math.atan2`) to prioritize high-value targets and dynamically modulate vehicle speed and turn rate.
* **Kinematic Driving Physics & Difficulty Scaling:** Smooth acceleration, braking, friction deceleration, boundary rebound physics, and three difficulty tiers (`Easy`, `Medium`, `Hard`) controlling obstacle density, target count, and timer constraints.

## Controls
* **`W` / `S`:** Accelerate / Reverse
* **`A` / `D`:** Steer Left / Right
* **`Space`:** Brake
* **`J` / `K` / `L`:** Switch Camera (1st Person / 3rd Person / Top View)
* **`V`:** Toggle Autonomous Auto-Collect Mode
* **`C` / `1-3` / `P`:** Customize Car Color, Select Difficulty, and Start (Menu)

## Installation & Setup
```bash
pip install -r requirements.txt
python car_simulation_3d.py
