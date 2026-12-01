"""Crane Operator desktop simulation."""

import time
import tkinter as tk
from tkinter import ttk


LOAD_CHART = (
    (50, 20_000),
    (75, 13_000),
    (100, 9_000),
    (125, 7_000),
    (150, 5_500),
)

LOAD_PRESETS = {
    "Concrete bucket": 4_000,
    "Steel beam": 8_000,
    "Precast panel": 12_000,
}

CHALLENGES = {
    "Challenge 1 — Concrete bucket": {
        "load_name": "Concrete bucket",
        "load_weight_lb": 4_000,
        "target_radius_ft": 75,
        "target_hook_height_ft": 20,
    },
    "Challenge 2 — Steel beam": {
        "load_name": "Steel beam",
        "load_weight_lb": 8_000,
        "target_radius_ft": 100,
        "target_hook_height_ft": 30,
    },
    "Challenge 3 — Precast panel": {
        "load_name": "Precast panel",
        "load_weight_lb": 12_000,
        "target_radius_ft": 75,
        "target_hook_height_ft": 15,
    },
}

MIN_RADIUS_FT = 0
MAX_RADIUS_FT = 155
MAX_CHART_RADIUS_FT = 150
MIN_HOOK_HEIGHT_FT = 0
MAX_HOOK_HEIGHT_FT = 100
MAX_LOAD_LB = 20_000
RADIUS_STEP_FT = 5
HOOK_STEP_FT = 5
CHALLENGE_POINTS = 100
TARGET_TOLERANCE_FT = 5


def get_capacity(radius_ft):
    """Return the conservative chart capacity, or None outside chart range."""
    if radius_ft < MIN_RADIUS_FT or radius_ft > MAX_CHART_RADIUS_FT:
        return None

    # The first chart row also applies below 50 ft; later rows round up.
    for chart_radius_ft, capacity_lb in LOAD_CHART:
        if radius_ft <= chart_radius_ft:
            return capacity_lb

    return None


def get_safety_state(load_lb, capacity_lb):
    """Return the named safety state and its display color."""
    if capacity_lb is None:
        return "Out of Range", "#b42318"
    if load_lb > capacity_lb:
        return "Over Capacity", "#b42318"
    if load_lb >= capacity_lb * 0.9:
        return "Near Capacity", "#9a6700"
    return "Normal", "#18794e"


def parse_custom_weight(value):
    """Validate a custom whole-pound load and return its integer weight."""
    try:
        weight_lb = int(value.strip())
    except ValueError as error:
        raise ValueError("Enter a whole-number weight in pounds.") from error

    if not 1 <= weight_lb <= MAX_LOAD_LB:
        raise ValueError(f"Enter a load from 1 to {MAX_LOAD_LB:,} lb.")

    return weight_lb


def challenge_is_complete(radius_ft, hook_height_ft, load_lb, capacity_lb, challenge):
    """Check target tolerance and safe capacity for one challenge position."""
    return (
        capacity_lb is not None
        and load_lb <= capacity_lb
        and abs(radius_ft - challenge["target_radius_ft"]) <= TARGET_TOLERANCE_FT
        and abs(hook_height_ft - challenge["target_hook_height_ft"]) <= TARGET_TOLERANCE_FT
    )


def format_elapsed_time(elapsed_seconds):
    """Format elapsed challenge time as minutes and seconds."""
    total_seconds = max(0, int(elapsed_seconds))
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes:02d}:{seconds:02d}"


class CraneOperatorApp:
    """Tkinter window, crane drawing, controls, and current safety display."""

    CANVAS_WIDTH = 750
    CANVAS_HEIGHT = 560
    TOWER_X = 145
    JIB_Y = 105
    GROUND_Y = 480
    RADIUS_SCALE = 3.35
    HOOK_HEIGHT_SCALE = 2.5

    def __init__(self, root):
        self.root = root
        self.root.title("Crane Operator Practice")
        self.root.geometry("1120x650")
        self.root.minsize(1000, 620)
        self.root.configure(bg="#f1f5f9")

        self.radius_ft = 50
        self.hook_height_ft = 0
        self.load_name = "Concrete bucket"
        self.load_weight_lb = LOAD_PRESETS[self.load_name]
        self.score = 0
        self.active_challenge_name = None
        self.active_challenge = None
        self.challenge_failed = False
        self.challenge_completed = False
        self.challenge_started_at = None
        self.challenge_elapsed_seconds = 0
        self.timer_after_id = None

        self._build_interface()
        self._bind_keyboard_controls()
        self._refresh_display()

    def _build_interface(self):
        main = ttk.Frame(self.root, padding=16)
        main.pack(fill="both", expand=True)
        main.columnconfigure(0, weight=3)
        main.columnconfigure(1, weight=2)
        main.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            main,
            width=self.CANVAS_WIDTH,
            height=self.CANVAS_HEIGHT,
            bg="#cfeeff",
            highlightthickness=0,
        )
        self.canvas.grid(row=0, column=0, sticky="nsew", padx=(0, 16))

        notebook = ttk.Notebook(main)
        notebook.grid(row=0, column=1, sticky="nsew")
        panel = ttk.Frame(notebook, padding=(12, 8))
        history_panel = ttk.Frame(notebook, padding=12)
        notebook.add(panel, text="Controls")
        notebook.add(history_panel, text="Load history")
        panel.columnconfigure(0, weight=1)
        panel.columnconfigure(1, weight=1)
        history_panel.columnconfigure(0, weight=1)
        history_panel.rowconfigure(1, weight=1)

        ttk.Label(
            panel,
            text="Crane Operator",
            font=("Helvetica", 22, "bold"),
            foreground="#16324f",
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 4))
        ttk.Label(
            panel,
            text="Practice the load chart. This is not for real crane operation.",
            wraplength=310,
            foreground="#526579",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 18))

        ttk.Label(panel, text="Construction load", font=("Helvetica", 12, "bold")).grid(
            row=2, column=0, columnspan=2, sticky="w"
        )
        self.load_choice = tk.StringVar(value=self.load_name)
        self.load_menu = ttk.Combobox(
            panel,
            textvariable=self.load_choice,
            values=(*LOAD_PRESETS.keys(), "Custom load"),
            state="readonly",
        )
        self.load_menu.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(5, 8))
        self.load_menu.bind("<<ComboboxSelected>>", self._on_load_choice)

        custom_row = ttk.Frame(panel)
        custom_row.grid(row=4, column=0, columnspan=2, sticky="ew")
        custom_row.columnconfigure(0, weight=1)
        self.custom_weight_entry = ttk.Entry(custom_row)
        self.custom_weight_entry.grid(row=0, column=0, sticky="ew")
        self.custom_weight_entry.insert(0, str(self.load_weight_lb))
        self.custom_weight_entry.state(["disabled"])
        self.apply_load_button = ttk.Button(
            custom_row, text="Apply", command=self._apply_custom_load
        )
        self.apply_load_button.grid(row=0, column=1, padx=(8, 0))
        self.apply_load_button.state(["disabled"])

        self.measurement_vars = {
            "radius": tk.StringVar(),
            "hook": tk.StringVar(),
            "load": tk.StringVar(),
            "capacity": tk.StringVar(),
        }
        self._add_measurement(panel, 5, "Crane radius", "radius")
        self._add_measurement(panel, 6, "Hook height", "hook")
        self._add_measurement(panel, 7, "Load weight", "load")
        self._add_measurement(panel, 8, "Crane capacity", "capacity")

        self.safety_label = ttk.Label(
            panel, text="", font=("Helvetica", 16, "bold")
        )
        self.safety_label.grid(row=9, column=0, columnspan=2, sticky="w", pady=(10, 2))
        self.feedback_var = tk.StringVar()
        self.feedback_label = ttk.Label(
            panel, textvariable=self.feedback_var, wraplength=310
        )
        self.feedback_label.grid(row=10, column=0, columnspan=2, sticky="w", pady=(0, 12))

        ttk.Separator(panel).grid(row=11, column=0, columnspan=2, sticky="ew", pady=8)
        ttk.Label(panel, text="Practice challenge", font=("Helvetica", 12, "bold")).grid(
            row=12, column=0, columnspan=2, sticky="w"
        )
        self.challenge_choice = tk.StringVar(value="Select a challenge")
        self.challenge_menu = ttk.Combobox(
            panel,
            textvariable=self.challenge_choice,
            values=tuple(CHALLENGES),
            state="readonly",
        )
        self.challenge_menu.grid(row=13, column=0, columnspan=2, sticky="ew", pady=(5, 6))
        challenge_buttons = ttk.Frame(panel)
        challenge_buttons.grid(row=14, column=0, columnspan=2, sticky="ew")
        challenge_buttons.columnconfigure(0, weight=1)
        challenge_buttons.columnconfigure(1, weight=1)
        self.start_challenge_button = ttk.Button(
            challenge_buttons, text="Start challenge", command=self._start_challenge
        )
        self.start_challenge_button.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.reset_challenge_button = ttk.Button(
            challenge_buttons, text="Reset challenge", command=self._reset_challenge
        )
        self.reset_challenge_button.grid(row=0, column=1, sticky="ew", padx=(4, 0))
        self.challenge_status_var = tk.StringVar(value="Choose a challenge to begin.")
        ttk.Label(
            panel, textvariable=self.challenge_status_var, wraplength=310,
            foreground="#526579",
        ).grid(row=15, column=0, columnspan=2, sticky="w", pady=(5, 0))

        self.timer_var = tk.StringVar(value="Timer: 00:00")
        ttk.Label(
            panel, textvariable=self.timer_var, font=("Helvetica", 13, "bold")
        ).grid(row=16, column=0, columnspan=2, sticky="w", pady=(8, 0))
        self.score_var = tk.StringVar(value="Score: 0 points")
        ttk.Label(
            panel, textvariable=self.score_var, font=("Helvetica", 13, "bold")
        ).grid(row=17, column=0, columnspan=2, sticky="w")

        ttk.Separator(panel).grid(row=18, column=0, columnspan=2, sticky="ew", pady=8)
        ttk.Label(
            panel,
            text="Controls: ← / → trolley radius (5 ft); ↑ / ↓ hook height (5 ft).",
            wraplength=310,
        ).grid(row=19, column=0, columnspan=2, sticky="w", pady=(0, 8))
        ttk.Button(panel, text="Reset position", command=self._reset_position).grid(
            row=20, column=0, columnspan=2, sticky="ew"
        )

        ttk.Label(
            history_panel,
            text="Attempts from this session",
            font=("Helvetica", 14, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))
        history_frame = ttk.Frame(history_panel)
        history_frame.grid(row=1, column=0, sticky="nsew")
        history_frame.columnconfigure(0, weight=1)
        history_frame.rowconfigure(0, weight=1)
        self.history_list = tk.Listbox(
            history_frame, height=16, activestyle="none", exportselection=False
        )
        self.history_list.grid(row=0, column=0, sticky="nsew")
        history_scrollbar = ttk.Scrollbar(
            history_frame, orient="vertical", command=self.history_list.yview
        )
        history_scrollbar.grid(row=0, column=1, sticky="ns")
        self.history_list.configure(yscrollcommand=history_scrollbar.set)
        ttk.Label(
            history_panel,
            text="History is cleared when the application closes.",
            wraplength=300,
            foreground="#526579",
        ).grid(row=2, column=0, sticky="w", pady=(8, 0))

    def _add_measurement(self, parent, row, label_text, key):
        ttk.Label(parent, text=label_text, font=("Helvetica", 10, "bold")).grid(
            row=row, column=0, sticky="w", pady=(7, 0)
        )
        ttk.Label(
            parent,
            textvariable=self.measurement_vars[key],
            font=("Helvetica", 14),
        ).grid(row=row, column=1, sticky="e", pady=(7, 0))

    def _bind_keyboard_controls(self):
        self.root.bind_all("<Left>", lambda event: self._move_trolley(event, -1))
        self.root.bind_all("<Right>", lambda event: self._move_trolley(event, 1))
        self.root.bind_all("<Up>", lambda event: self._move_hook(event, 1))
        self.root.bind_all("<Down>", lambda event: self._move_hook(event, -1))
        self.custom_weight_entry.bind("<Return>", self._apply_custom_load)

    def _on_load_choice(self, _event=None):
        choice = self.load_choice.get()
        if choice == "Custom load":
            self.custom_weight_entry.state(["!disabled"])
            self.apply_load_button.state(["!disabled"])
            self.custom_weight_entry.focus_set()
            self.feedback_var.set("Enter a whole-number custom weight from 1 to 20,000 lb.")
            return

        self.custom_weight_entry.state(["disabled"])
        self.apply_load_button.state(["disabled"])
        self.load_name = choice
        self.load_weight_lb = LOAD_PRESETS[choice]
        self.feedback_var.set("")
        self._refresh_display()

    def _apply_custom_load(self, _event=None):
        try:
            weight_lb = parse_custom_weight(self.custom_weight_entry.get())
        except ValueError as error:
            self.feedback_var.set(str(error))
            self.custom_weight_entry.focus_set()
            return "break"

        self.load_name = "Custom load"
        self.load_weight_lb = weight_lb
        self.feedback_var.set("Custom load applied.")
        self._refresh_display()
        return "break"

    def _move_trolley(self, event, direction):
        if event.widget is self.custom_weight_entry:
            return None
        if self.challenge_failed:
            self.feedback_var.set("Reset the challenge before moving after a failed attempt.")
            return "break"

        next_radius = self.radius_ft + direction * RADIUS_STEP_FT
        self.radius_ft = max(MIN_RADIUS_FT, min(MAX_RADIUS_FT, next_radius))
        if self.radius_ft > MAX_CHART_RADIUS_FT:
            self.feedback_var.set(
                "Out of range: move the trolley left to 150 ft or less before raising."
            )
        else:
            self.feedback_var.set("")
        self._refresh_display()
        self._evaluate_challenge()
        return "break"

    def _move_hook(self, event, direction):
        if event.widget is self.custom_weight_entry:
            return None
        if self.challenge_failed:
            self.feedback_var.set("Reset the challenge before moving after a failed attempt.")
            return "break"

        if direction > 0 and self.radius_ft > MAX_CHART_RADIUS_FT:
            self.feedback_var.set(
                "Cannot raise the hook while the radius is above 150 ft."
            )
            return "break"

        next_height = self.hook_height_ft + direction * HOOK_STEP_FT
        self.hook_height_ft = max(
            MIN_HOOK_HEIGHT_FT, min(MAX_HOOK_HEIGHT_FT, next_height)
        )
        self.feedback_var.set("")
        self._refresh_display()
        self._evaluate_challenge()
        return "break"

    def _reset_position(self):
        if self.active_challenge is not None:
            self._reset_challenge()
            return

        self.radius_ft = 50
        self.hook_height_ft = 0
        self.feedback_var.set("Position reset to 50 ft radius and 0 ft hook height.")
        self._refresh_display()

    def _start_challenge(self):
        challenge_name = self.challenge_choice.get()
        if challenge_name not in CHALLENGES:
            self.challenge_status_var.set("Select one of the three challenges first.")
            return

        if self.timer_after_id is not None:
            self.root.after_cancel(self.timer_after_id)
            self.timer_after_id = None

        self.active_challenge_name = challenge_name
        self.active_challenge = CHALLENGES[challenge_name]
        self.challenge_failed = False
        self.challenge_completed = False
        self.radius_ft = 50
        self.hook_height_ft = 0
        self.load_name = self.active_challenge["load_name"]
        self.load_weight_lb = self.active_challenge["load_weight_lb"]
        self.challenge_started_at = time.monotonic()
        self.challenge_elapsed_seconds = 0
        self.timer_var.set("Timer: 00:00")
        self.challenge_status_var.set(self._challenge_target_text())
        self.feedback_var.set("Challenge started. Move the load to the target safely.")
        self._set_challenge_controls(active=True)
        self._refresh_display()
        self.timer_after_id = self.root.after(250, self._update_challenge_timer)

    def _reset_challenge(self):
        if self.active_challenge is None:
            self._reset_position()
            self.challenge_status_var.set("Choose a challenge before starting or resetting it.")
            return

        self.challenge_choice.set(self.active_challenge_name)
        self.load_name = self.active_challenge["load_name"]
        self.load_weight_lb = self.active_challenge["load_weight_lb"]
        if self.challenge_completed:
            self.challenge_started_at = time.monotonic()
            self.challenge_elapsed_seconds = 0
            self.challenge_completed = False
            self.timer_var.set("Timer: 00:00")
            self.timer_after_id = self.root.after(250, self._update_challenge_timer)

        self.challenge_failed = False
        self.radius_ft = 50
        self.hook_height_ft = 0
        self.challenge_status_var.set(self._challenge_target_text())
        self.feedback_var.set("Challenge reset to 50 ft radius and 0 ft hook height.")
        self._set_challenge_controls(active=True)
        self._refresh_display()

    def _challenge_target_text(self):
        target = self.active_challenge
        return (
            f"Target: {target['target_radius_ft']} ft radius, "
            f"{target['target_hook_height_ft']} ft hook height (±5 ft)."
        )

    def _set_challenge_controls(self, active):
        if active:
            self.challenge_menu.state(["disabled"])
            self.start_challenge_button.state(["disabled"])
            self.load_menu.state(["disabled"])
            self.custom_weight_entry.state(["disabled"])
            self.apply_load_button.state(["disabled"])
            self.reset_challenge_button.state(["!disabled"])
            return

        self.challenge_menu.state(["!disabled"])
        self.start_challenge_button.state(["!disabled"])
        self.load_menu.state(["!disabled"])
        if self.load_choice.get() == "Custom load":
            self.custom_weight_entry.state(["!disabled"])
            self.apply_load_button.state(["!disabled"])
        self.reset_challenge_button.state(["!disabled"])

    def _update_challenge_timer(self):
        if self.challenge_started_at is None or self.challenge_completed:
            self.timer_after_id = None
            return

        self.challenge_elapsed_seconds = time.monotonic() - self.challenge_started_at
        self.timer_var.set(
            f"Timer: {format_elapsed_time(self.challenge_elapsed_seconds)}"
        )
        self.timer_after_id = self.root.after(250, self._update_challenge_timer)

    def _stop_challenge_timer(self):
        if self.challenge_started_at is not None:
            self.challenge_elapsed_seconds = time.monotonic() - self.challenge_started_at
            self.timer_var.set(
                f"Timer: {format_elapsed_time(self.challenge_elapsed_seconds)}"
            )
        if self.timer_after_id is not None:
            self.root.after_cancel(self.timer_after_id)
            self.timer_after_id = None

    def _evaluate_challenge(self):
        if self.active_challenge is None or self.challenge_failed or self.challenge_completed:
            return

        capacity_lb = get_capacity(self.radius_ft)
        if capacity_lb is not None and self.load_weight_lb > capacity_lb:
            self.challenge_failed = True
            self._record_attempt("Failed — Over Capacity", 0)
            self.feedback_var.set(
                "Over Capacity: this attempt failed with no points. Reset the challenge to retry."
            )
            self.challenge_status_var.set("Attempt failed. Reset the challenge to retry.")
            return

        if challenge_is_complete(
            self.radius_ft,
            self.hook_height_ft,
            self.load_weight_lb,
            capacity_lb,
            self.active_challenge,
        ):
            self.challenge_completed = True
            self.score += CHALLENGE_POINTS
            self.score_var.set(f"Score: {self.score} points")
            self._stop_challenge_timer()
            self._record_attempt("Completed", CHALLENGE_POINTS)
            self.challenge_status_var.set(
                f"Challenge complete! +{CHALLENGE_POINTS} points."
            )
            self.feedback_var.set("Lift completed within the target and chart capacity.")
            self._set_challenge_controls(active=False)

    def _record_attempt(self, outcome, points):
        self.history_list.insert(
            tk.END,
            f"{self.active_challenge_name}: {self.load_name}, "
            f"{self.load_weight_lb:,} lb — {outcome} — {points} points",
        )
        self.history_list.see(tk.END)

    def _refresh_display(self):
        capacity_lb = get_capacity(self.radius_ft)
        safety_state, state_color = get_safety_state(
            self.load_weight_lb, capacity_lb
        )

        self.measurement_vars["radius"].set(f"{self.radius_ft} ft")
        self.measurement_vars["hook"].set(f"{self.hook_height_ft} ft")
        self.measurement_vars["load"].set(
            f"{self.load_name}: {self.load_weight_lb:,} lb"
        )
        self.measurement_vars["capacity"].set(
            f"{capacity_lb:,} lb" if capacity_lb is not None else "Unavailable"
        )
        self.safety_label.configure(text=safety_state, foreground=state_color)
        self._draw_scene()

    def _draw_scene(self):
        canvas = self.canvas
        canvas.delete("all")
        ground_y = self.GROUND_Y
        tower_x = self.TOWER_X

        # Draw the site first so the moving crane stays visually in front.
        canvas.create_rectangle(
            0, 0, self.CANVAS_WIDTH, ground_y, fill="#cfeeff", outline=""
        )
        canvas.create_oval(620, 25, 690, 95, fill="#ffd166", outline="")
        canvas.create_rectangle(
            0, ground_y, self.CANVAS_WIDTH, self.CANVAS_HEIGHT,
            fill="#7fbd68", outline=""
        )
        canvas.create_line(0, ground_y, self.CANVAS_WIDTH, ground_y, fill="#426b3b", width=3)

        # A small unfinished building and stacked materials suggest a job site.
        canvas.create_rectangle(20, 365, 115, ground_y, fill="#d7a86e", outline="#805b36", width=2)
        for y in (385, 410, 435):
            canvas.create_line(20, y, 115, y, fill="#805b36", width=2)
        canvas.create_rectangle(565, 430, 620, ground_y, fill="#c47b42", outline="#704326", width=2)
        canvas.create_rectangle(625, 440, 680, ground_y, fill="#d99a54", outline="#704326", width=2)
        canvas.create_line(590, 430, 590, ground_y, fill="#704326", width=2)
        canvas.create_line(650, 440, 650, ground_y, fill="#704326", width=2)
        canvas.create_polygon(520, ground_y, 532, 447, 544, ground_y, fill="#f97316", outline="#9a3412")
        canvas.create_line(532, 456, 532, 470, fill="white", width=4)

        jib_left = 40
        jib_right = self.CANVAS_WIDTH - 45
        trolley_x = tower_x + self.radius_ft * self.RADIUS_SCALE

        # The tower, jib, and bracing are fixed; only the trolley and hook move.
        canvas.create_rectangle(
            tower_x - 17, self.JIB_Y, tower_x + 17, ground_y,
            fill="#315a7d", outline="#16324f", width=3,
        )
        for y in range(self.JIB_Y + 25, ground_y, 48):
            canvas.create_line(tower_x - 16, y, tower_x + 16, y + 34, fill="#d7e5ef", width=2)
            canvas.create_line(tower_x + 16, y, tower_x - 16, y + 34, fill="#d7e5ef", width=2)
        canvas.create_polygon(
            tower_x - 28, ground_y, tower_x + 28, ground_y,
            tower_x, ground_y - 58, fill="#516b7a", outline="#16324f", width=2,
        )

        if self.active_challenge is not None:
            target_x = tower_x + (
                self.active_challenge["target_radius_ft"] * self.RADIUS_SCALE
            )
            target_y = (
                ground_y
                - 23
                - self.active_challenge["target_hook_height_ft"]
                * self.HOOK_HEIGHT_SCALE
            )
            canvas.create_oval(
                target_x - 28,
                target_y - 20,
                target_x + 28,
                target_y + 20,
                outline="#8b5cf6",
                width=3,
                dash=(5, 3),
            )
            canvas.create_text(
                target_x,
                target_y - 31,
                text="TARGET",
                fill="#6d28d9",
                font=("Helvetica", 9, "bold"),
            )

        canvas.create_rectangle(
            jib_left, self.JIB_Y - 9, jib_right, self.JIB_Y + 9,
            fill="#f4b942", outline="#8b5e16", width=2,
        )
        canvas.create_line(tower_x, self.JIB_Y - 8, jib_right - 25, 48, fill="#8b5e16", width=4)
        canvas.create_line(tower_x, 48, jib_right - 25, self.JIB_Y - 8, fill="#8b5e16", width=2)
        canvas.create_rectangle(55, self.JIB_Y - 25, 105, self.JIB_Y - 9, fill="#64748b", outline="#334155")

        canvas.create_line(trolley_x, self.JIB_Y + 12, trolley_x, ground_y - 44, fill="#334155", width=2)
        canvas.create_rectangle(
            trolley_x - 18, self.JIB_Y - 2, trolley_x + 18, self.JIB_Y + 16,
            fill="#2563eb", outline="#16324f", width=2,
        )
        canvas.create_oval(trolley_x - 14, self.JIB_Y + 12, trolley_x - 6, self.JIB_Y + 20, fill="#263238")
        canvas.create_oval(trolley_x + 6, self.JIB_Y + 12, trolley_x + 14, self.JIB_Y + 20, fill="#263238")

        # Map hook height to canvas pixels; the physical value remains in feet.
        hook_y = ground_y - 50 - self.hook_height_ft * self.HOOK_HEIGHT_SCALE
        cable_bottom = hook_y - 12
        canvas.create_line(trolley_x, self.JIB_Y + 16, trolley_x, cable_bottom, fill="#1f2937", width=2)
        canvas.create_line(trolley_x, cable_bottom, trolley_x, hook_y + 5, fill="#1f2937", width=3)
        canvas.create_line(
            trolley_x, hook_y + 5, trolley_x + 9, hook_y + 5,
            trolley_x + 9, hook_y - 3, fill="#1f2937", width=3, smooth=True,
        )

        load_top = min(ground_y - 30, hook_y + 12)
        load_bottom = min(ground_y, load_top + 30)
        canvas.create_rectangle(
            trolley_x - 22, load_top, trolley_x + 22, load_bottom,
            fill="#e97924", outline="#803b13", width=2,
        )
        canvas.create_line(trolley_x - 19, load_top + 8, trolley_x + 19, load_top + 8, fill="#ffd08a", width=3)
        canvas.create_text(
            trolley_x, load_top + 18, text=f"{self.load_weight_lb:,} lb",
            fill="#2b2118", font=("Helvetica", 8, "bold"),
        )

        radius_line_y = ground_y + 25
        canvas.create_line(tower_x, radius_line_y, trolley_x, radius_line_y, fill="#16324f", width=2)
        canvas.create_line(tower_x, radius_line_y - 6, tower_x, radius_line_y + 6, fill="#16324f", width=2)
        canvas.create_line(trolley_x, radius_line_y - 6, trolley_x, radius_line_y + 6, fill="#16324f", width=2)
        canvas.create_text(
            (tower_x + trolley_x) / 2, radius_line_y + 12,
            text=f"Radius: {self.radius_ft} ft", fill="#16324f",
            font=("Helvetica", 9, "bold"),
        )


def main():
    root = tk.Tk()
    CraneOperatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
