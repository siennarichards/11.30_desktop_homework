# Crane Operator Desktop App

A beginner-friendly Tkinter simulation for practicing crane trolley movement, hook positioning, and the assignment's load-chart safety limits. This application is for education only and must not be used to operate a real crane.

## Requirements

- Python 3 with Tkinter available.
- No third-party Python packages are required.

## Run

Open a terminal in this folder and run:

```bash
python app.py
```

If your system uses `python3` for Python 3, run `python3 app.py`.

## Use

- Select a preset construction load, or choose **Custom load**, enter a whole-number weight from 1–20,000 lb, and apply it.
- Use the **left/right arrow keys** to move the trolley by 5 ft per press.
- Use the **up/down arrow keys** to move the hook by 5 ft per press.
- Choose one of the three practice challenges and select **Start challenge**. The crane begins at 50 ft radius and 0 ft hook height; the challenge load is selected automatically and its timer starts.
- Move to within 5 ft of both target coordinates while staying within chart capacity. Successful lifts stop the timer and award 100 points.
- An over-capacity challenge attempt fails without points. Select **Reset challenge** to retry; the timer continues. While the radius is above 150 ft, raising the hook is blocked until the trolley returns to range.
- Select **Load history** to review completed and failed challenge attempts from the current session. History is cleared when the application closes.

The chart uses the conservative next-larger-radius capacity rule described in [spec.md](./spec.md). At exactly 100% of capacity the load is allowed; loads above capacity are marked Over Capacity.
