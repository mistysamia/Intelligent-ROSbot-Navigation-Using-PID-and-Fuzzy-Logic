# Intelligent ROSbot Navigation Using PID and Fuzzy Logic


This project explores intelligent robot navigation and control for a ROSbot operating in an unstructured environment. Developed as part of the **CE801 – Intelligent Systems and Robotics** assignment at the University of Essex, it implements PID control and fuzzy logic techniques to enable the robot to navigate its surroundings.

The project includes PID-based right-edge following, fuzzy logic-based right-edge following, obstacle avoidance, and a unified fuzzy control architecture combining multiple navigation behaviours. I also implemented **Context Blinding** to manage the influence of different behaviours depending on the surrounding sensor conditions and avoid conflicting control decisions.

The ROSbot was operated using a PC-based ROS environment, allowing me to implement, execute, and evaluate the controllers on the physical robot.

## Demonstration Video



### PID Controller Response
**PID Controller Demo:** [Watch the demonstration video](https://drive.google.com/file/d/1cHlCva_4Wz-Rv2ASq0rtNYtcT9g1kzZg/view?usp=sharing)

<img width="1780" height="952" alt="pid_right_edge_convergence_schematic" src="https://github.com/user-attachments/assets/5c55b8a9-5c3a-4549-be38-fbe7f13faadc" />

The PID controller initially takes a few seconds to adjust the robot's trajectory and establish the correct distance from the right wall. During this initial phase, the robot's path gradually changes as the controller responds to the distance error.

As the robot continues moving, the distance from the right wall progressively decreases toward the desired distance. The controller gradually corrects its movement, and the robot eventually settles into a more stable right-edge-following behaviour, maintaining approximately the target distance from the wall.

This demonstrates the PID controller's ability to correct its trajectory over time and converge toward the desired wall-following distance, despite the initial adjustment period.

*The illustration represents the observed behaviour of the PID controller during testing. It is a qualitative illustration, not a plot of recorded sensor data.*

### Fuzzy Logic Navigation Demonstration

**Fuzzy Logic Controller Demo:** [Watch the demonstration video](https://drive.google.com/file/d/1ypuZG18xB4XF3Evkoq2sKp4RE37p645M/view?usp=sharing)

#### Obstacle Avoidance and Right-Edge Following

<img width="1226" height="1283" alt="ROSbot_Maze_Navigation_Guide_reversed_fixed (1)" src="https://github.com/user-attachments/assets/f22ce073-70c1-455a-8d41-de3bb0e58347" />

To evaluate the stability and effectiveness of the integrated fuzzy logic controller, I placed as many obstacles as practical throughout the arena to create a challenging navigation environment.

During testing, the ROSbot demonstrated the ability to navigate around obstacles positioned in front of it while continuing to follow the right edge and maintain the desired distance from the wall. The controller adjusted its movement in response to obstacles without losing its right-edge-following behaviour.

This demonstration highlights the integration of obstacle avoidance and right-edge following through Context Blinding, allowing the robot to respond to its surroundings while maintaining its navigation objective in an environment containing multiple obstacles.

The test was intended to assess the robustness of the integrated control logic under challenging conditions rather than simply demonstrate navigation in an unobstructed arena.

## Assignment Objectives

The assignment required implementing autonomous navigation behaviours for a ROSbot placed in an unstructured environment.

- Implement a PID controller for right-edge following.
- Develop a fuzzy logic controller for right-edge following.
- Develop a fuzzy logic controller for obstacle avoidance.
- Integrate the navigation behaviours into a unified fuzzy logic control architecture.
- Evaluate the controller's performance on the ROSbot.

## Technologies and Tools

- **Programming Language:** Python
- **Robotics Platform:** ROSbot
- **Robotics Middleware:** ROS (Robot Operating System)
- **Simulation Environment:** Gazebo
- **Physical Testing Environment:** Robotics lab arena
- **Control Systems:** PID Controller
- **Intelligent Systems:** Fuzzy Logic
- **Navigation Behaviours:** Right-Edge Following, Obstacle Avoidance
- **Control Integration:** Context Blinding

## System Architecture

The navigation system uses sensor readings to determine the robot's movement. Different control approaches are used to implement the navigation behaviours, with the integrated fuzzy controller combining right-edge following and obstacle avoidance.

```mermaid
flowchart TD
    A[ROSbot Sensor Readings] --> B[Sensor Processing]
    B --> C[PID Controller]
    B --> D[Fuzzy Right-Edge Following]
    B --> E[Fuzzy Obstacle Avoidance]
    C --> F[Right-Edge Following]
    D --> G[Context Blinding and Behaviour Integration]
    E --> G
    F --> H[Robot Movement]
    G --> H
    H --> I[ROSbot Navigation]
```

## 1. PID Controller for Right-Edge Following

A PID controller was implemented to maintain the robot's position relative to the right edge of its environment.

The controller calculates the error between the desired distance from the right edge and the current sensor measurement. It uses proportional, integral, and derivative terms to determine a correction.

### PID Components

- **Proportional (P):** Responds to the current distance error.
- **Integral (I):** Accumulates error over time to account for persistent deviation.
- **Derivative (D):** Responds to changes in error to help adjust the controller's response.

The PID controller calculates the steering correction using the following equation:

$$
PID = K_p e + K_i \sum e + K_d (e - e_{\text{previous}})
$$

Where:
- $K_p$ = Proportional gain
- $K_i$ = Integral gain
- $K_d$ = Derivative gain
- $e$ = Current error (difference between desired and actual distance)
- $e_{\text{previous}}$ = Previous error
- $\sum e$ = Accumulated error over time

The controller output is used to adjust the robot's movement to follow the right edge.

### Implementation

The PID controller includes:

- Error calculation based on the desired and current distance.
- Proportional correction.
- Integral error accumulation with a basic limit.
- Derivative calculation based on the difference between consecutive errors.
- Controller output calculation using the PID gains.

## 2. Fuzzy Logic Control

Fuzzy logic was used to implement right-edge following and obstacle avoidance. Instead of relying only on fixed distance thresholds or a single mathematical control equation, the fuzzy controllers use sensor measurements, fuzzy membership values, and rules to determine the robot's movement.

### Fuzzy Membership Functions

Sensor distances are mapped to fuzzy categories such as:

- Near
- Medium
- Far

The membership functions represent how strongly a sensor reading belongs to a particular category. These values are then used by the fuzzy control rules to determine an appropriate response.

### Fuzzification

Fuzzification converts sensor distance measurements into fuzzy membership values.

For the integrated controller, front and right distances are evaluated to determine their proximity conditions. The front distance is calculated using the minimum of the left-front and right-front sensor readings, while the right distance is calculated using the minimum of the right-front and right-back readings.

The resulting membership values are used when combining obstacle avoidance and right-edge-following outputs.

### Fuzzy Right-Edge Following

The right-edge-following controller uses sensor measurements from the right side of the robot to determine how it should move relative to the edge.

The controller evaluates the distances and applies fuzzy rules to generate speed and direction outputs. This allows the robot to respond to variations in its distance from the right edge.

### Fuzzy Obstacle Avoidance

The obstacle-avoidance controller uses front sensor measurements to detect obstacles and determine an appropriate movement response.

Fuzzy membership functions and rules are used to produce control outputs based on the proximity of obstacles in front of the robot.

## 3. Context Blinding and Behaviour Integration

Context Blinding was implemented as part of the integrated fuzzy control architecture to manage the influence of obstacle avoidance and right-edge following based on the robot's surrounding sensor conditions.

The controller evaluates the front and right proximity membership values to determine how the outputs of the two behaviours should contribute to the final movement command.

### Context-Based Behaviour Weighting

The integrated controller calculates outputs from both behaviours:

- **Obstacle Avoidance (OA):** Provides speed and direction outputs based on front sensor readings.
- **Right-Edge Following (RE):** Provides speed and direction outputs based on right-side sensor readings.

The front and right membership values are used as weights when combining these outputs.

Special conditions are applied to handle cases where both membership values are zero or both are one. These adjustments prevent problematic weighting conditions and help manage conflicting behaviour contributions.

### Behaviour Integration

The final speed and direction are calculated using a weighted-average defuzzification approach:

The final steering output is calculated using a weighted average of the obstacle avoidance (OA) and right-side error (RE) signals:

$$
Output =
\frac{OA \cdot W_{front} + RE \cdot W_{right}}
{W_{front}+W_{right}}
$$

Where:
- $OA$ = Obstacle avoidance signal
- $RE$ = Right-side distance error
- $W_{front}$ = Weight assigned to front obstacle avoidance
- $W_{right}$ = Weight assigned to right-side distance control
  
Here, the weights are derived from the front and right proximity membership values.

The same weighted combination is applied to both speed and direction, producing the final control output for the robot.

This integrated architecture allows obstacle avoidance and right-edge following to contribute to navigation within a single controller, rather than operating as completely independent behaviours.

## 4. Defuzzification

Defuzzification converts the fuzzy controller outputs into crisp values that can be used for robot movement.

The integrated controller uses a weighted-average approach to combine the outputs of obstacle avoidance and right-edge following. The relative weights are determined by the proximity membership values calculated from the sensor readings.

The final output consists of:

- Speed
- Direction

These outputs are used to determine the robot's movement based on the current sensor conditions and the integrated controller's response.

## Skills Demonstrated

### Robotics and Control Systems
- PID control
- Autonomous robot navigation
- Sensor-based control
- Right-edge following
- Obstacle avoidance
- Control system integration

### Artificial Intelligence and Intelligent Systems
- Fuzzy logic
- Membership functions
- Fuzzification
- Defuzzification
- Fuzzy rule-based systems
- Context-based behaviour integration

### Software Development
- Python programming
- Modular code design
- Integration of independent control modules
- Debugging and testing
- Working with robotics software and hardware

## Learning Outcomes

Through this project, I gained practical experience applying control theory and fuzzy logic to a physical robotics platform. I developed an understanding of how sensor measurements can be translated into navigation decisions, how individual control behaviours can be designed, and how multiple behaviours can be integrated into a unified architecture.

The project also strengthened my experience working with Python-based robotics software, implementing controllers, and evaluating autonomous navigation behaviour on the ROSbot.



