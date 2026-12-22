# Arcade Hub

A small desktop arcade launcher built with Python and Tkinter. Choose from four mini-games:

- **Sky Hopper** — fly through the pipes and beat your best score.
- **Snake** — collect food and avoid the walls and your tail.
- **Neon Pong** — play paddle tennis against the computer.
- **Memory Match** — find all matching pairs.

Want to play in a browser? Open [index.html](index.html) locally, or publish this repository with GitHub Pages to let others play online. The browser edition is a separate, self-contained version and needs no Python installation.

### Publish the browser edition with GitHub Pages

1. Push this repository to GitHub, including `index.html`, `arcade.css`, and `arcade.js` in the repository root.
2. Open the repository's **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**.
4. Select the `main` branch and the `/ (root)` folder, then click **Save**.
5. Once deployment finishes, open the Pages URL shown in the settings. Anyone with that link can play in a modern browser.

Scores in the browser edition are stored in that player's browser and are not shared between devices.

The browser games support keyboard input; Sky Hopper and Memory Match also work with pointer/touch input, Pong supports mouse/touch paddle movement, and Snake includes on-screen direction buttons for touch devices. Press **Esc** in a game to return to the arcade.

## Requirements

- Python **3.9 or newer**
- Tkinter, which is included with many Python installers. On some Linux distributions it must be installed separately.
- A graphical desktop session (this is a windowed app; it will not run in a text-only terminal or most headless servers).

No third-party Python packages are required. There is no `pip install` step.

## Run the arcade

1. Install Python for your operating system. Make sure the installation includes **Tkinter/Tcl-Tk**.
2. Download or clone this repository, then open a terminal in the downloaded project folder (the folder containing `main.py`).
3. Start the launcher using the command for your system:

### Windows

Install Python from [python.org](https://www.python.org/downloads/). In the installer, ensure **tcl/tk and IDLE** is selected. Open PowerShell or Command Prompt in the project folder and run:

```powershell
py main.py
```

If the `py` command is unavailable, try:

```powershell
python main.py
```

### Linux

Install Python 3 and Tkinter with your distribution's package manager. For example, on Debian or Ubuntu:

```bash
sudo apt update
sudo apt install python3 python3-tk
```

On Fedora, the Tkinter package is commonly named `python3-tkinter`:

```bash
sudo dnf install python3 python3-tkinter
```

Then, from the project folder, run:

```bash
python3 main.py
```

Package names can vary by distribution. If Tkinter is missing, install the Tkinter package provided for your distribution and try again.

### macOS

Install Python 3 from [python.org](https://www.python.org/downloads/macos/) and open Terminal in the project folder. Run:

```bash
python3 main.py
```

If you use a different Python installation and Tkinter is unavailable, install a Python distribution that includes Tcl/Tk. You can check that Tkinter is available with `python3 -m tkinter`.

## Controls

| Game | Controls |
| --- | --- |
| Sky Hopper | Click, **Space**, or **Up Arrow** to fly; **P** or **Esc** to pause/resume; **R** to restart; **D** to change difficulty. |
| Snake | **Arrow keys** or **W/A/S/D** to move; **Space** to start; **P** to pause; **R** to restart; **Esc** to return to the menu. |
| Neon Pong | Move with the **mouse** or **Up/Down Arrow** (also **W/S**); **Space** to start; **P** to pause; **R** to restart; **Esc** to return to the menu. |
| Memory Match | Click cards to reveal them; **R** to restart; **Esc** to return to the menu. |

## Saved scores

Best scores are saved locally in `snake_save.json` and `sky_hopper_save.json` beside the game files. These files are ignored by Git so each player's scores stay on their own computer. If a save file is missing, the game creates or initializes it when needed.

## Troubleshooting

- **`No module named tkinter`**: Tkinter is not installed for the Python interpreter you are using. Install the Tk/Tkinter component for that interpreter (on Debian/Ubuntu, use `sudo apt install python3-tk`).
- **A window does not appear**: Run the game from a desktop session with a display available, not a headless shell.
- **Wrong Python command**: Windows commonly uses `py`; macOS and Linux commonly use `python3`. Use the command that launches Python 3 on your system.

## Project files

- `main.py` — arcade menu and application entry point.
- `sky_hopper.py`, `snake_game.py`, `pong_game.py`, `memory_match.py` — game implementations.
