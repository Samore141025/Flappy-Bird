# 🐥 Flappy Bird Terminal (High-Performance Edition)

A complete, production-ready **Flappy Bird** clone that runs entirely in your terminal! Built with Python and the `curses` library, this version features ultra-smooth physics, stunning ASCII graphics, and high-performance rendering.

![GitHub License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python Version](https://img.shields.io/badge/python-3.8%2B-brightgreen.svg)
![Terminal](https://img.shields.io/badge/rendering-curses-orange.svg)

## 🚀 Features

- **Ultra-Smooth Physics**: Frame-rate independent delta-time movement for a buttery-smooth 60FPS+ feel.
- **Premium ASCII Art**: 
    - 2x2 Animated Bird with wing-tilting flight logic.
    - Shaded pipes with Unicode depth effects.
    - Dynamic scrolling ground.
- **Dynamic Difficulty**: 
    - Random pipe gaps.
    - **Rare Golden Gaps**: Look out for yellow pipes that give you +5 points!
    - Speed ramps up every 10 points to keep the challenge alive.
- **Responsive Layout**: Automatically centers the game area in any terminal size.
- **Persistent High Scores**: Saves your best runs to `highscore.txt`.
- **"Easy-to-Play" Tuning**: Forgiving hit-boxes and balanced gravity for an addictive experience.

## 🕹️ Controls

| Key | Action |
|-----|--------|
| **SPACEBAR** | Jump / Flap Wings |
| **R** | Restart Game (After Game Over) |
| **Q** / **ESC** | Quit Game |

## 🛠️ Installation

### 1. Prerequisites
Ensure you have **Python 3.8 or higher** installed.

### 2. Dependencies
On **Windows**, you must install the `windows-curses` package:
```bash
pip install windows-curses
```
*(On Linux/macOS, `curses` is built into Python by default).*

### 3. Run the Game
Download `flappy.py` and run:
```bash
python flappy.py
```

## 📂 Project Structure

- `flappy.py`: The full source code (Classes for Bird, Pipe, and Game Engine).
- `highscore.txt`: A local file created automatically to persist your records.
- `README.md`: You are here!

## 🌟 Pro Tips
- **Use Windows Terminal**: For the best color support and smoothest animation on Windows.
- **Fullscreen**: The game looks best in a large terminal window. It centers itself automatically!

## 📜 License
This project is licensed under the **MIT License**.

---
*Developed with ❤️ as part of the Termi Games series.*
