# TextGrid3D

A Python application that creates stylized text images with 3D relief effects using parallel wavy lines.

## Features

- Renders Russian text with linear distortion effects
- 3D rotation controls (X, Y, Z axes)  
- Adjustable line spacing, height, and distortion intensity
- Canvas rotation for angled line grids
- Color picker for line colors
- Mouse controls for zoom and pan
- Anti-aliasing for smooth graphics
- High-quality image export

## Requirements

- Python 3.x
- Pillow (PIL)
- NumPy
- tkinter (usually included with Python)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python text_generator.py
```

1. Enter text in Russian
2. Adjust parameters using sliders
3. Click "Generate" to create image
4. Use mouse wheel to zoom, drag to pan
5. Click "Save" to export

## Controls

- **Line spacing**: Distance between parallel lines
- **Height**: Base elevation of text plateau  
- **Distortion**: Surface roughness intensity
- **Detail**: Frequency of roughness texture
- **Canvas rotation**: Angle of line grid (-90° to 90°)
- **Color**: Line color picker
- **3D rotations**: Perspective tilts on X/Y/Z axes

## Output

Generates PNG images with the text rendered as a 3D relief using horizontal line patterns. The algorithm creates flat plateaus for letter interiors with smooth edges and configurable surface texture.