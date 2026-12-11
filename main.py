"""
River Crossing Logic Game
=========================
Transport the Farmer, Wolf, Goat, and Cabbage from the left bank to the
right bank.  The farmer rows the boat and may take at most one passenger.

Rules:
  - Wolf left alone with Goat  → wolf eats the goat  (not allowed)
  - Goat left alone with Cabbage → goat eats the cabbage (not allowed)
  - The farmer must always be in the boat when it crosses.

Win condition: all four characters are on the right bank.
"""

import tkinter as tk
from tkinter import messagebox


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
LEFT  = "left"
RIGHT = "right"

# Canvas geometry
CANVAS_W  = 780
CANVAS_H  = 340

BANK_W    = 170          # width of each bank strip
RIVER_X1  = BANK_W
RIVER_X2  = CANVAS_W - BANK_W

# Boat dimensions
BOAT_W    = 110
BOAT_H    = 38
BOAT_Y    = CANVAS_H // 2 + 30   # vertical centre of boat

# Character emoji-style labels (plain text for Tkinter compatibility)
CHAR_LABELS = {
    "farmer":  "👨 Farmer",
    "wolf":    "🐺 Wolf",
    "goat":    "🐐 Goat",
    "cabbage": "🥬 Cabbage",
}

# Colours
COL_SKY        = "#87CEEB"
COL_LEFT_BANK  = "#8B6914"
COL_RIGHT_BANK = "#5D8A3C"
COL_RIVER      = "#1E90FF"
COL_BOAT       = "#D2691E"
COL_BOAT_LINE  = "#8B4513"
COL_FARMER     = "#FFD700"
COL_WOLF       = "#708090"
COL_GOAT       = "#F5F5DC"
COL_CABBAGE    = "#228B22"
COL_WARNING    = "#CC0000"
COL_SUCCESS    = "#006400"
COL_INFO       = "#00008B"

# Vertical positions of character icons on the banks
CHAR_ROWS = {
    "farmer":  90,
    "wolf":    150,
    "goat":    210,
    "cabbage": 270,
}


# ---------------------------------------------------------------------------
# Game Logic
# ---------------------------------------------------------------------------
class GameState:
    """Holds the authoritative state of the puzzle."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Restore everything to the initial left-bank state."""
        self.bank = {
            "farmer":  LEFT,
            "wolf":    LEFT,
            "goat":    LEFT,
            "cabbage": LEFT,
        }
        self.boat_side  = LEFT
        self.move_count = 0
        self.history    = []   # list of (bank snapshot, boat_side) for undo

    # ------------------------------------------------------------------
    # Validation helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _is_unsafe(bank: dict) -> bool:
        """Return True if the current bank arrangement violates a rule."""
        farmer = bank["farmer"]
        # Wolf alone with goat (farmer absent)
        if bank["wolf"] == bank["goat"] and bank["wolf"] != farmer:
            return True
        # Goat alone with cabbage (farmer absent)
        if bank["goat"] == bank["cabbage"] and bank["goat"] != farmer:
            return True
        return False

    def unsafe_reason(self, bank: dict) -> str:
        """Return a human-readable reason string, or '' if safe."""
        farmer = bank["farmer"]
        if bank["wolf"] == bank["goat"] and bank["wolf"] != farmer:
            return "The wolf would eat the goat!"
        if bank["goat"] == bank["cabbage"] and bank["goat"] != farmer:
            return "The goat would eat the cabbage!"
        return ""

    # ------------------------------------------------------------------
    # Move execution
    # ------------------------------------------------------------------
    def attempt_crossing(self, passenger: str | None) -> tuple[bool, str]:
        """
        Try to move the farmer (and optional passenger) to the opposite bank.

        Returns (success: bool, message: str).
        """
        # Farmer must be present for a crossing
        if self.bank["farmer"] != self.boat_side:
            return False, "The farmer is not on this side!"

        # Passenger (if any) must be on the same bank
        if passenger and self.bank[passenger] != self.boat_side:
            return False, f"The {passenger} is not on this side!"

        # Compute destination
        destination = RIGHT if self.boat_side == LEFT else LEFT

        # Simulate the move
        new_bank = dict(self.bank)
        new_bank["farmer"] = destination
        if passenger:
            new_bank[passenger] = destination

        # Check resulting state
        reason = self.unsafe_reason(new_bank)
        if reason:
            return False, reason

        # Commit the move
        self.history.append((dict(self.bank), self.boat_side))
        self.bank       = new_bank
        self.boat_side  = destination
        self.move_count += 1
        return True, "OK"

    # ------------------------------------------------------------------
    # Victory detection
    # ------------------------------------------------------------------
    def is_won(self) -> bool:
        return all(v == RIGHT for v in self.bank.values())

    # ------------------------------------------------------------------
    # Convenience
    # ------------------------------------------------------------------
    def characters_on(self, side: str) -> list[str]:
        return [c for c, b in self.bank.items() if b == side]


# ---------------------------------------------------------------------------
# GUI
# ---------------------------------------------------------------------------
class RiverCrossingApp:
    """Main application window."""

    def __init__(self, root: tk.Tk):
        self.root  = root
        self.state = GameState()
        self._build_ui()
        self._draw_scene()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        self.root.title("River Crossing Logic Game")
        self.root.resizable(False, False)
        self.root.configure(bg="#F0F0F0")

        # ── Title ─────────────────────────────────────────────────────
        tk.Label(
            self.root, text="🌊 River Crossing Logic Game 🌊",
            font=("Helvetica", 18, "bold"), bg="#F0F0F0", fg="#003366"
        ).pack(pady=(12, 4))

        # ── Canvas ────────────────────────────────────────────────────
        self.canvas = tk.Canvas(
            self.root, width=CANVAS_W, height=CANVAS_H,
            bg=COL_SKY, highlightthickness=2, highlightbackground="#003366"
        )
        self.canvas.pack(padx=16, pady=4)

        # ── Passenger selection ───────────────────────────────────────
        sel_frame = tk.Frame(self.root, bg="#F0F0F0")
        sel_frame.pack(pady=6)

        tk.Label(
            sel_frame, text="Take as passenger:",
            font=("Helvetica", 11, "bold"), bg="#F0F0F0"
        ).grid(row=0, column=0, padx=8)

        self.passenger_var = tk.StringVar(value="none")

        options = [("None (cross alone)", "none"),
                   ("🐺 Wolf",            "wolf"),
                   ("🐐 Goat",            "goat"),
                   ("🥬 Cabbage",         "cabbage")]

        for col, (label, value) in enumerate(options, start=1):
            tk.Radiobutton(
                sel_frame, text=label, variable=self.passenger_var,
                value=value, font=("Helvetica", 10),
                bg="#F0F0F0", activebackground="#F0F0F0"
            ).grid(row=0, column=col, padx=6)

        # ── Action buttons ────────────────────────────────────────────
        btn_frame = tk.Frame(self.root, bg="#F0F0F0")
        btn_frame.pack(pady=4)

        self.cross_btn = tk.Button(
            btn_frame, text="⛵  Cross River",
            font=("Helvetica", 11, "bold"),
            bg="#1E90FF", fg="white", relief="raised", bd=3,
            padx=12, pady=6,
            command=self._on_cross
        )
        self.cross_btn.grid(row=0, column=0, padx=10)

        tk.Button(
            btn_frame, text="🔄  Reset Game",
            font=("Helvetica", 11, "bold"),
            bg="#FF8C00", fg="white", relief="raised", bd=3,
            padx=12, pady=6,
            command=self._on_reset
        ).grid(row=0, column=1, padx=10)

        tk.Button(
            btn_frame, text="❓  Help",
            font=("Helvetica", 11, "bold"),
            bg="#6A5ACD", fg="white", relief="raised", bd=3,
            padx=12, pady=6,
            command=self._show_help
        ).grid(row=0, column=2, padx=10)

        # ── Status bar ────────────────────────────────────────────────
        status_frame = tk.Frame(self.root, bg="#E8E8E8", bd=1, relief="sunken")
        status_frame.pack(fill="x", padx=16, pady=(4, 2))

        self.move_label = tk.Label(
            status_frame, text="Moves: 0",
            font=("Helvetica", 10, "bold"), bg="#E8E8E8", fg="#003366"
        )
        self.move_label.pack(side="left", padx=10)

        self.boat_label = tk.Label(
            status_frame, text="Boat: Left bank",
            font=("Helvetica", 10), bg="#E8E8E8", fg="#003366"
        )
        self.boat_label.pack(side="left", padx=20)

        self.status_label = tk.Label(
            status_frame, text="Move the farmer and all companions to the RIGHT bank!",
            font=("Helvetica", 10), bg="#E8E8E8", fg=COL_INFO, anchor="w"
        )
        self.status_label.pack(side="left", padx=10, fill="x", expand=True)

        # ── Instructions summary ──────────────────────────────────────
        info_text = (
            "Rules:  Wolf + Goat alone → wolf eats goat  |  "
            "Goat + Cabbage alone → goat eats cabbage  |  "
            "Farmer must row the boat  |  Boat carries farmer + 1 passenger max"
        )
        tk.Label(
            self.root, text=info_text,
            font=("Helvetica", 9), bg="#F0F0F0", fg="#555555",
            wraplength=CANVAS_W
        ).pack(pady=(2, 8))

    # ------------------------------------------------------------------
    # Drawing helpers
    # ------------------------------------------------------------------
    def _draw_scene(self):
        """Redraw the entire canvas from the current game state."""
        c = self.canvas
        c.delete("all")

        s = self.state

        # Sky / background
        c.create_rectangle(0, 0, CANVAS_W, CANVAS_H, fill=COL_SKY, outline="")

        # Left bank
        c.create_rectangle(0, 0, BANK_W, CANVAS_H,
                            fill=COL_LEFT_BANK, outline="")
        c.create_text(BANK_W // 2, 18, text="LEFT BANK",
                      font=("Helvetica", 10, "bold"), fill="white")

        # Right bank
        c.create_rectangle(RIVER_X2, 0, CANVAS_W, CANVAS_H,
                            fill=COL_RIGHT_BANK, outline="")
        c.create_text(RIVER_X2 + BANK_W // 2, 18, text="RIGHT BANK",
                      font=("Helvetica", 10, "bold"), fill="white")

        # River
        c.create_rectangle(RIVER_X1, 0, RIVER_X2, CANVAS_H,
                            fill=COL_RIVER, outline="")

        # River waves (decorative)
        for wy in range(40, CANVAS_H, 55):
            for wx in range(RIVER_X1 + 10, RIVER_X2 - 10, 40):
                c.create_arc(wx, wy, wx + 30, wy + 14,
                             start=0, extent=180,
                             style="arc", outline="white", width=1)

        # Draw characters on their banks
        for char in ["farmer", "wolf", "goat", "cabbage"]:
            self._draw_character(char)

        # Draw boat
        self._draw_boat()

        # Update status labels
        side_name = "Left bank" if s.boat_side == LEFT else "Right bank"
        self.move_label.config(text=f"Moves: {s.move_count}")
        self.boat_label.config(text=f"Boat: {side_name}")

    def _char_x(self, char: str) -> int:
        """Return the horizontal centre for a character's icon."""
        side = self.state.bank[char]
        if side == LEFT:
            # Spread across left bank
            chars_left = [c for c in ["farmer", "wolf", "goat", "cabbage"]
                          if self.state.bank[c] == LEFT]
            idx = chars_left.index(char) if char in chars_left else 0
            slot_w = BANK_W // max(len(chars_left), 1)
            return slot_w * idx + slot_w // 2
        else:
            chars_right = [c for c in ["farmer", "wolf", "goat", "cabbage"]
                           if self.state.bank[c] == RIGHT]
            idx = chars_right.index(char) if char in chars_right else 0
            slot_w = BANK_W // max(len(chars_right), 1)
            return RIVER_X2 + slot_w * idx + slot_w // 2

    def _draw_character(self, char: str):
        """Draw a character icon at its current bank position."""
        colour_map = {
            "farmer":  COL_FARMER,
            "wolf":    COL_WOLF,
            "goat":    COL_GOAT,
            "cabbage": COL_CABBAGE,
        }
        icon_map = {
            "farmer":  "👨",
            "wolf":    "🐺",
            "goat":    "🐐",
            "cabbage": "🥬",
        }
        c   = self.canvas
        x   = self._char_x(char)
        y   = CHAR_ROWS[char]
        col = colour_map[char]

        # Background circle
        r = 22
        c.create_oval(x - r, y - r, x + r, y + r, fill=col, outline="#333333", width=2)
        # Emoji icon
        c.create_text(x, y - 4, text=icon_map[char], font=("Helvetica", 14))
        # Name label
        c.create_text(x, y + 14, text=char.capitalize(),
                      font=("Helvetica", 8, "bold"), fill="#222222")

    def _draw_boat(self):
        """Draw the boat on its current side."""
        c    = self.canvas
        side = self.state.boat_side

        # Horizontal centre of boat
        if side == LEFT:
            bx = BANK_W - BOAT_W // 2 - 4   # near left bank edge
        else:
            bx = RIVER_X2 + BOAT_W // 2 - 4  # near right bank edge

        by = BOAT_Y

        # Hull (trapezoid via polygon)
        pts = [
            bx - BOAT_W // 2,       by - BOAT_H // 2,
            bx + BOAT_W // 2,       by - BOAT_H // 2,
            bx + BOAT_W // 2 - 10,  by + BOAT_H // 2,
            bx - BOAT_W // 2 + 10,  by + BOAT_H // 2,
        ]
        c.create_polygon(pts, fill=COL_BOAT, outline=COL_BOAT_LINE, width=3)

        # Mast
        c.create_line(bx, by - BOAT_H // 2 - 2, bx, by - BOAT_H // 2 - 30,
                      fill=COL_BOAT_LINE, width=3)

        # Sail
        c.create_polygon(
            [bx, by - BOAT_H // 2 - 28,
             bx + 28, by - BOAT_H // 2 - 10,
             bx, by - BOAT_H // 2 - 2],
            fill="white", outline="#AAAAAA"
        )

        # "BOAT" label
        c.create_text(bx, by + 2, text="⛵ BOAT",
                      font=("Helvetica", 8, "bold"), fill="white")

    # ------------------------------------------------------------------
    # Button callbacks
    # ------------------------------------------------------------------
    def _on_cross(self):
        """Handle the Cross River button press."""
        if self.state.is_won():
            return  # ignore clicks after victory

        raw = self.passenger_var.get()
        passenger = None if raw == "none" else raw

        ok, msg = self.state.attempt_crossing(passenger)

        if ok:
            self._draw_scene()
            if self.state.is_won():
                self._show_victory()
            else:
                self.status_label.config(
                    text=f"✅ Crossed {'with ' + passenger if passenger else 'alone'}.",
                    fg=COL_SUCCESS
                )
        else:
            self.status_label.config(text=f"⚠️  {msg}", fg=COL_WARNING)

    def _on_reset(self):
        """Reset the game to its initial state."""
        self.state.reset()
        self.passenger_var.set("none")
        self.cross_btn.config(state="normal")
        self._draw_scene()
        self.status_label.config(
            text="Game reset.  Move everyone to the RIGHT bank!",
            fg=COL_INFO
        )

    def _show_victory(self):
        """Celebrate the win."""
        moves = self.state.move_count
        self.status_label.config(
            text=f"🎉  YOU WIN!  All characters reached the right bank in {moves} moves!",
            fg=COL_SUCCESS
        )
        self.cross_btn.config(state="disabled")
        messagebox.showinfo(
            "🎉 Congratulations!",
            f"You solved the River Crossing puzzle!\n\n"
            f"Total moves: {moves}\n\n"
            f"Optimal solution takes 7 moves.\n"
            f"Click 'Reset Game' to play again."
        )

    def _show_help(self):
        """Display the help / rules dialog."""
        help_text = (
            "HOW TO PLAY\n"
            "═══════════════════════════════════\n\n"
            "Goal:\n"
            "  Move the Farmer, Wolf, Goat, and Cabbage\n"
            "  from the LEFT bank to the RIGHT bank.\n\n"
            "Rules:\n"
            "  • The farmer must row the boat.\n"
            "  • The boat holds the farmer + 1 passenger.\n"
            "  • The farmer may also cross alone.\n"
            "  • Wolf left alone with Goat → wolf eats goat!\n"
            "  • Goat left alone with Cabbage → goat eats cabbage!\n\n"
            "Controls:\n"
            "  1. Select a passenger (or 'None') using the radio buttons.\n"
            "  2. Click 'Cross River' to move the boat.\n"
            "  3. Click 'Reset Game' to start over.\n\n"
            "Hint (one optimal sequence):\n"
            "  1. Farmer + Goat   → right\n"
            "  2. Farmer alone    → left\n"
            "  3. Farmer + Wolf   → right\n"
            "  4. Farmer + Goat   → left\n"
            "  5. Farmer + Cabbage→ right\n"
            "  6. Farmer alone    → left\n"
            "  7. Farmer + Goat   → right  ✓ WIN\n"
        )
        messagebox.showinfo("Help – River Crossing Logic Game", help_text)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main():
    root = tk.Tk()
    app  = RiverCrossingApp(root)   # noqa: F841
    root.mainloop()


if __name__ == "__main__":
    main()
