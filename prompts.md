# Prompt Log

## 1. Initial Project Planning

**Request:** I chose Option B and selected the Crane Operator desktop app. I created an initial specification and asked for help organizing the project requirements.

**Changes:** Created the initial spec.md with the purpose, inputs, calculations, outputs, validation cases, platform, and proposed additional features.

**Result:** Initial project plan created. Ready for AI review.
## 2. Specification Review

**Request:** Asked Copilot to review the Crane Operator specification without writing code. Asked it to identify missing information, review calculations, suggest an implementation approach, and evaluate validation cases and additional features.

**Changes:** No files changed. Copilot identified missing movement rules, load limits, challenge rules, timer behavior, and edge cases.

**Decisions:** Accepted the suggestions to use keyboard controls, conservative load-chart lookup, separate safety states, session-only history, and predefined challenges.

**Result:** Ready to revise the specification before coding.

## 3. Specification Decisions

**Request:** Asked to incorporate the agreed crane controls, radius boundaries and capacity lookup, safety states, load choices, timer and scoring rules, session-only history, and three practice challenges. Requested completion of the seven core sections plus Platform and Features, without writing app code.

**Changes:** Updated `spec.md` with the decisions, explicit challenge targets, example loads, interface behavior, scope, and numerical and interaction validation cases. The 12,000 lb challenge target was set to 75 ft so it is within the provided chart capacity and exercises the Near Capacity state. Updated this prompt log.

**Result:** Specification updated. Manual consistency check: the third challenge uses 12,000 lb against 13,000 lb capacity at 75 ft; the 100 ft threshold cases use 9,000 lb capacity. Application tests remain pending implementation.

## 4. Stage 1 Basic Application

**Request:** Build the Tkinter desktop simulation with a crane drawing, measurements, chart lookup and safety states, arrow-key movement, reset, and report test results.

**Changes:** Created `app.py` with the basic application, Canvas drawing, movement controls, load selection, and chart/safety logic.

**Result:** Capacity lookup cases, capacity monotonicity, safety thresholds, custom weight validation, and movement boundaries were exercised successfully. A GUI window launch and visual check were not completed because the environment lacks the required macOS Accessibility and Screen Recording permissions.

## 5. Stage 2 Challenges and History

**Request:** Implement all three specified practice challenges, start/reset behavior, timer and scoring, session-only attempt history, retain existing app behavior, validate against `spec.md`, and update this log and `README.md`.

**Changes:** Added challenge selection and start/reset controls; targets are drawn on the Canvas. Challenges automatically load their specified weight and begin at 50 ft radius / 0 ft hook height. The timer runs during the attempt and any retry, stops at success, and successful lifts award 100 points. Over-capacity attempts are recorded with zero points and require a challenge reset to retry. Added a session-only history tab and `README.md` run/use instructions.

**Test results:** Capacity lookup: 11/11 specified chart/range cases passed. Capacity property: passed for every integer radius from 0–150 ft. Safety thresholds and out-of-range state: 5/5 passed. Custom load boundaries/invalid values: passed. Timer formatting: passed. Simulated each of the three challenge starts and safe completions; all used the specified load/target, awarded 100 points, recorded history, and stopped the timer. Simulated an over-capacity failure and retry; the failure earned zero points, the timer continued, reset restored the start position, and the retry completed successfully. Movement step/boundary checks and target/capacity completion checks passed. Python syntax compilation and Pylance syntax validation passed; Pylance reported only the unused callback-event warnings.

**GUI verification:** Challenge logic and callbacks were exercised with headless test doubles, but the Tk window was not visually launched or clicked through in this environment because the required macOS Accessibility and Screen Recording permissions are unavailable. No GUI visual test is claimed.