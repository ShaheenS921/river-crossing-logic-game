# River Crossing Logic Game

A classic logic puzzle implemented as a desktop application using **Python** and **Tkinter** — no external dependencies required.

---

## The Puzzle

Transport all four characters from the **left bank** to the **right bank**:

| Character | Icon |
|-----------|------|
| Farmer    | 👨   |
| Wolf      | 🐺   |
| Goat      | 🐐   |
| Cabbage   | 🥬   |

### Rules

1. The **farmer** must row the boat on every crossing.
2. The boat fits the farmer **plus at most one passenger**.
3. The farmer may also **cross alone**.
4. **Wolf + Goat left alone** → the wolf eats the goat ❌
5. **Goat + Cabbage left alone** → the goat eats the cabbage ❌

---

## Requirements

- Python 3.10 or later (3.11+ recommended)
- Tkinter — bundled with the standard CPython distribution on Windows

> **No `pip install` needed.** `requirements.txt` lists `tkinter` for documentation purposes only.

---

## Running the Game (Windows PowerShell)

```powershell
# Navigate to the project folder (adjust path as needed)
cd C:\Users\Administrator\River_Crossing_Logic_Game

# Launch the game
python main.py
```

A colourful window opens immediately. If `python` is not on your PATH, try `py main.py`.

---

## How to Play

1. **Select a passenger** using the radio buttons below the canvas  
   (choose *None* to cross alone).
2. Click **⛵ Cross River** to move the boat and the selected passenger.
3. The status bar shows warnings for illegal moves — **no state change** occurs on a bad move.
4. Cross everyone to the right bank to **win**.
5. Click **🔄 Reset Game** at any time to start over.
6. Click **❓ Help** for the rules and an optimal 7-move hint.

---

## Optimal 7-Move Solution

| Move | Action                        |
|------|-------------------------------|
| 1    | Farmer + Goat → right         |
| 2    | Farmer alone → left           |
| 3    | Farmer + Wolf → right         |
| 4    | Farmer + Goat → left          |
| 5    | Farmer + Cabbage → right      |
| 6    | Farmer alone → left           |
| 7    | Farmer + Goat → right ✓ WIN  |

---

## Project Structure

```
River_Crossing_Logic_Game/
├── main.py          # All game logic and Tkinter UI
├── README.md        # This file
└── requirements.txt # Dependency list (stdlib only)
```

---

## Testing Checklist

| Test scenario                                    | Expected result                                     |
|--------------------------------------------------|-----------------------------------------------------|
| Cross farmer + goat first                        | Both move to right bank; boat is now on right       |
| Try to leave wolf + goat alone                   | Warning shown; state unchanged                      |
| Try to leave goat + cabbage alone                | Warning shown; state unchanged                      |
| Select a passenger not on farmer's current side  | Warning shown; state unchanged                      |
| Complete the 7-move optimal sequence             | Victory dialog appears; Cross button disabled       |
| Click Reset after winning                        | All characters return to left bank; moves reset to 0|

---

## Known Limitations / Notes

- Emoji rendering depends on the fonts installed on Windows. Characters may show as boxes on very old systems — they do not affect gameplay.
- The boat is drawn near the bank edge (not animated mid-river) to keep the implementation simple and crash-free.
- There is no undo button in the current version (history is stored internally but not exposed to the UI).
