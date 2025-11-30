# VecChase

A filled vector version of the classic ZX Spectrum game "Deathchase" - a 3D motorcycle chase game with filled polygon graphics.

## Features

- **3D Filled Vector Graphics**: Unlike the original wireframe graphics, this version uses filled polygons for a more modern look
- **Smooth 3D Rendering**: Perspective projection with depth sorting for proper rendering
- **Dynamic Forest Environment**: Trees scattered throughout the forest
- **Enemy Motorcycles**: Red enemy bikes that approach and must be avoided or destroyed
- **Shooting Mechanics**: Fire bullets to destroy enemies
- **Score System**: Earn points by destroying enemies

## Installation

1. Make sure you have Python 3.8+ installed
2. Activate the virtual environment:
   ```bash
   source venv/bin/activate
   ```
3. Install dependencies (if not already installed):
   ```bash
   pip install -r requirements.txt
   ```

## Running the Game

```bash
python main.py
```

## Controls

- **A / Left Arrow**: Move left
- **D / Right Arrow**: Move right
- **Space**: Shoot bullets
- **R**: Restart game (when game over)
- **ESC**: Quit game

## Gameplay

- Control your blue motorcycle and avoid colliding with red enemy motorcycles
- Shoot enemies with the space bar to earn points (100 points per enemy)
- Stay on the road and survive as long as possible
- The game ends if you collide with an enemy

## Technical Details

- Built with Python and Pygame
- Custom 3D rendering engine with filled polygon support
- Perspective projection for 3D-to-2D conversion
- Depth sorting for proper rendering order
- Dynamic lighting based on distance

## Credits

Based on the original "Deathchase" game by Mervyn Estcourt, published by Micromega in 1983.

