# Crane Operator Desktop App

## Purpose

Create a simple desktop simulation for construction students to practice moving a tower-crane trolley and hook, selecting loads, and understanding the provided crane load chart and its safety limits. This is an educational exercise, not a real crane-operating or engineering tool.

## Inputs

- Selected construction load, or a custom load weight in whole pounds (lb).
- Trolley movement using the left and right arrow keys. Left decreases and right increases the crane radius by 5 feet (ft) per key press.
- Hook movement using the up and down arrow keys. Up raises and down lowers the hook height by 5 ft per key press.
- Challenge selection and a control to begin a challenge.
- A reset control to reset the current lift or retry a failed challenge.

The trolley radius is constrained to 0–155 ft so the out-of-range condition can be demonstrated. Hook height is constrained to 0–100 ft. Movement stops at these limits.

Preset construction loads:

| Load | Weight |
| --- | ---: |
| Concrete bucket | 4,000 lb |
| Steel beam | 8,000 lb |
| Precast panel | 12,000 lb |

Custom loads must be whole-number weights from 1–20,000 lb inclusive.

## Calculations

Use only the following crane load chart, supplied by the assignment:

| Radius (ft) | Capacity (lb) |
| ---: | ---: |
| 50 | 20,000 |
| 75 | 13,000 |
| 100 | 9,000 |
| 125 | 7,000 |
| 150 | 5,500 |

Capacity lookup:

- At exactly a chart radius, use its listed capacity.
- Between chart radii, use the capacity at the next larger chart radius; do not interpolate.
- Below 50 ft, use the 50 ft capacity of 20,000 lb.
- From 0 through 150 ft, the resulting capacity must not increase as radius increases.
- Above 150 ft, show an out-of-range warning, show no usable capacity, and prevent lifting. The trolley may move as far as 155 ft to make this condition visible.
- Above 150 ft, block raising the hook; allow lowering the hook and moving the trolley back into range.

Show one of these capacity safety states when the radius is in range:

- **Normal:** load is less than 90% of capacity.
- **Near Capacity:** load is at least 90% and at most 100% of capacity.
- **Over Capacity:** load is greater than 100% of capacity.

Exactly 100% of capacity is allowed and is **Near Capacity**. An out-of-range radius is a separate warning and always prevents a lift.

The timer starts when a challenge begins and stops when that challenge is successfully completed. Award 100 points for each successfully completed challenge lift. Failed attempts earn no points. A challenge is successful when the load is within 5 ft of both its target radius and target hook height without exceeding capacity or being out of range.

## Outputs

- Side-view visual simulation of a tower crane, construction site, suspended load, and challenge target.
- Current selected load and load weight (lb).
- Current crane radius (ft) and hook height (ft).
- Maximum allowed capacity (lb), when the radius is in range.
- Current safety state or out-of-range warning, with clear feedback when a lift is prevented.
- Challenge elapsed time and score.
- Current-session load history showing previous lifting attempts and their outcomes.

## Look and Feel

Use a simple, colorful, organized Tkinter interface suitable for a construction student new to crane load charts. Show on-screen instructions for the arrow-key controls, the selected load, the target, and the safety state. Make it clear when movement reaches a limit or a lift is prevented. Label every displayed measurement with its units.

## Validation

Expected capacity values come directly from the assignment's provided chart. Verify at least the following:

| Case | Expected result |
| --- | --- |
| Radius 0 ft | Capacity is 20,000 lb |
| Radius 50 ft | Capacity is 20,000 lb |
| Radius just above 50 ft (for example, 55 ft) | Capacity is 13,000 lb |
| Radius 75 ft | Capacity is 13,000 lb |
| Radius just above 75 ft (for example, 80 ft) | Capacity is 9,000 lb |
| Radius 100 ft | Capacity is 9,000 lb |
| Radius just above 100 ft (for example, 105 ft) | Capacity is 7,000 lb |
| Radius 125 ft | Capacity is 7,000 lb |
| Radius just above 125 ft (for example, 130 ft) | Capacity is 5,500 lb |
| Radius 150 ft | Capacity is 5,500 lb |
| Radius above 150 ft (for example, 155 ft) | Out-of-range warning; lifting is prevented |
| Increasing radius from 0 through 150 ft | Allowed capacity never increases |
| At 100 ft (9,000 lb capacity), load 8,099 lb | Normal |
| At 100 ft, load 8,100 lb (exactly 90%) | Near Capacity |
| At 100 ft, load 9,000 lb (exactly 100%) | Near Capacity; lifting is allowed |
| At 100 ft, load 9,001 lb | Over Capacity; the attempt fails and earns no points |
| Custom load of 1 lb or 20,000 lb | Accepted |
| Custom load of 0 lb, a negative value, a fractional value, or over 20,000 lb | Rejected with a clear validation message |
| Radius movement at 0 ft or 155 ft; hook movement at 0 ft or 100 ft | Movement does not pass the stated limits |
| Successful challenge lift | Timer stops and 100 points are awarded |
| Failed challenge attempt | No points are awarded; the challenge can be reset and retried |

Also manually verify that keyboard controls move the trolley and hook by 5 ft per press, challenge targets are visible, timer behavior is correct, and history records attempts during the current session.

## Out of Scope

- Real crane operation or use in a construction site.
- Real-world crane engineering, load-chart certification, or safety certification.
- Weather, wind, load swing, structural flex, crane rotation, or realistic physics.
- Predictions that an overload will cause a real crane to tip over.
- Saving load history or scores after the application closes.

## Platform

Build a Python desktop application using Tkinter. It must launch using `python app.py`. Do not build a web application or require third-party packages for the basic application.

## Features

- **Load selection:** Provide the three preset loads and an option to enter a custom load weight within the specified limits.
- **Practice challenge mode:** Provide three predefined challenges:

  | Challenge | Load | Target radius | Target hook height |
  | --- | ---: | ---: | ---: |
  | 1 | 4,000 lb | 75 ft | 20 ft |
  | 2 | 8,000 lb | 100 ft | 30 ft |
  | 3 | 12,000 lb | 75 ft | 15 ft |

  Each challenge starts at a radius of 50 ft and hook height of 0 ft. The challenge load is selected automatically. A challenge is completed when the load is within 5 ft of both target coordinates while in range and not over capacity. The timer stops and 100 points are awarded on success. An over-capacity attempt fails, earns no points, and can be reset for a retry; the timer continues until success.

- **Session-only load history:** Keep a history of lifting attempts until the application closes. Record the selected load, outcome, and points awarded. Do not persist history between sessions.
