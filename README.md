# Webots Robotics Projects

A collection of autonomous robot simulations built in [Webots](https://cyberbotics.com/), each demonstrating a different area of robotics — pathfinding in 3D space and robotic arm kinematics.

---

## Projects

| Project | Topic |
|---------|-------|
| [3D Maze Solver](#1-3d-maze-solver) | Flood-fill pathfinding, robot navigation |
| [3D Robotic Arm – FK & IK](#2-3d-robotic-arm--forward--inverse-kinematics) | Forward & inverse kinematics, transformation matrices |

---

## Repository Structure

```
├── README.md
├── controllers/
│   ├── maze_solver/
│   │   └── controller.py       # Map definition, flood fill, backtracking, movement
│   └── robotic_arm/
│       └── controller.py       # FK, IK, transformation matrices, Webots integration
├── worlds/                     # Webots world files (.wbt)
├── protos/                     # Custom robot/object definitions
├── libraries/
└── plugins/
```

---

## 1. 3D Maze Solver

### Overview
An autonomous robot that navigates a hand-crafted 3D maze from start to finish using a custom flood-fill pathfinding algorithm, then smoothly executes the resulting path in simulation.

### How It Works

#### Map Representation
The maze is a 3D grid (`12 × 12 × 5` cells). Each cell holds one of four values:

| Value | Meaning |
|-------|---------|
| `0`   | Free space |
| `1`   | Wall / obstacle |
| `2`   | Finish |
| `3`   | Start |

#### Pathfinding – 3D Flood Fill
Starting from the `START` cell, the algorithm expands outward in all 6 directions (±X, ±Y, ±Z), labeling each reachable free cell with an incremental distance value. Expansion continues until the `FINISH` cell is reached.

#### Path Reconstruction
The shortest path is reconstructed by tracing back through decreasing distance values from finish to start, producing a sequence of movement instructions:
```
['z+', 'y+', 'y+', 'x-', 'x-', 'x-', 'x-', 'x-', 'z-', 'y+', 'x-', ...]
```

#### Robot Movement
The Webots supervisor moves the robot smoothly, interpolating each 0.25 m step over 20 simulation frames for fluid motion.

---

## 2. 3D Robotic Arm – Forward & Inverse Kinematics

### Overview
A 3-joint robotic arm simulation that implements both forward kinematics (FK) and inverse kinematics (IK) from scratch using homogeneous transformation matrices and geometric solving, with real-time validation against GPS sensor data.

### Arm Configuration
The arm consists of 3 rotational joints and 4 fixed link lengths:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `A`       | 0.5 m | Base height offset |
| `B`       | 0.5 m | First link length |
| `C`       | 1.0 m | Second link length |
| `D`       | 0.8 m | Third link length |

Joint axes follow a **Z → Y → Y** rotation scheme (yaw, pitch, pitch).

### How It Works

#### Mode 1 – Forward Kinematics (FK)
Given three joint angles `(q1, q2, q3)`, the end-effector position is computed by chaining homogeneous transformation matrices:

```
T = trans_z(A) · B(q1) · trans_z(B) · F(q2) · trans_z(C) · F(q3) · trans_z(D)
```

- `B(α)` — rotation around Z axis (yaw)
- `F(γ)` — rotation around Y axis (pitch)
- `trans_z(d)` — translation along Z axis

#### Mode 2 – Inverse Kinematics (IK)
Given a target point `(X, Y, Z)`, the required joint angles are computed geometrically:

1. **q1 (base yaw)** — `atan2(Y, X)`
2. **q2 (shoulder pitch)** — derived from vertical/horizontal reach using the law of cosines
3. **q3 (elbow pitch)** — computed via the law of cosines from link lengths `C` and `D`

Reach is validated before solving — an error is raised if the target is outside the arm's workspace.

#### Validation
At each simulation step, the controller compares matrix FK output against real GPS readings:

```
DESIRED:      X:0.600  Y:0.800  Z:1.500
MATRIX (FK):  X:0.5998 Y:0.7997 Z:1.4996
GPS (REAL):   X:0.5997 Y:0.7996 Z:1.4995
TARGET ERROR: 0.42 mm
```

### Modes

| Mode    | Input | Description |
|---------|-------|-------------|
| `TEST1` | Joint angles (degrees) | Runs forward kinematics |
| `TEST2` | Target point (meters)  | Runs inverse kinematics |

Switch modes by changing the `REŽIM` variable at the top of `controller.py`.

---

## Requirements
- [Webots](https://cyberbotics.com/) R2023 or newer
- Python 3.x
- NumPy
- Webots Python API (`controller` module)

## Running Each Project
1. Open the project in Webots.
2. Make sure the correct `controller.py` is assigned to the robot.
3. Configure input values at the top of the file.
4. Start the simulation.
