# Tetris Game 🎮

A beautiful and modern implementation of the classic Tetris game built with Python and Pygame.

## Features

✨ **Beautiful Graphics**
- Gradient block effects with highlights and shadows
- Modern dark theme with smooth animations
- Ghost piece showing drop location
- Clean and intuitive UI

🎯 **Complete Gameplay**
- 7 classic Tetromino shapes (I, O, T, S, Z, J, L)
- Smooth piece rotation with wall-kick support
- Progressive difficulty (speed increases with level)
- Score tracking and level progression
- Next piece preview
- Pause functionality

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## How to Play

Run the game:
```bash
python tetris.py
```

### Controls

- **← →**: Move piece left/right
- **↑**: Rotate piece
- **↓**: Soft drop (move down faster)
- **SPACE**: Hard drop (instant drop)
- **P**: Pause/Unpause game
- **R**: Restart game (when game over)

## Scoring

- Soft drop: +1 point per line
- Hard drop: +2 points per line
- Line clear:
  - 1 line: 100 × level
  - 2 lines: 300 × level
  - 3 lines: 500 × level
  - 4 lines: 800 × level

## Game Mechanics

- Lines cleared required for next level: 10
- Speed increases with each level
- Game ends when pieces reach the top

Enjoy playing! 🎉