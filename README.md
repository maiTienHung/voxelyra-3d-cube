# Voxelyra 3D Cube

Voxelyra is an interactive desktop graphics project built with Python, Pygame, PyOpenGL, and NumPy. Move the cursor through a 5 × 5 × 5 grid to push nearby cubes away. When the cursor leaves, the cubes settle back into place. Zoom out to reveal a glass sphere, then click the blue button on its stand to send plasma arcs from the cubes to the glass.

![Pink plasma flares where arcs from the cube grid meet the glass sphere. A blue button sits on the front of the stand.](screenshots/plasma-mode.png)

## Run on Windows

The following PowerShell commands use Python 3.12 with Tkinter and a graphics driver that supports desktop OpenGL. From the repository root, run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\main.py
```

## Controls

| Input | Action |
| --- | --- |
| Hover over the grid with Plasma off | Push cubes away from the cursor. |
| Drag with the left mouse button | Rotate the cube grid up close, or orbit the stand when zoomed out. |
| Scroll the mouse wheel | Zoom in or out. |
| Click the blue stand button or **Plasma** in the control panel | Toggle plasma mode. |
| Press **R** or click **Reset Cubes** | Reset the camera, rotation, cube positions, and color palette. |
| Press **Esc** | Close the application. |

## Adjust the simulation

- **Displacement** sets the push distance. **Intensity** multiplies it. To compare settings, move the cursor back over the same part of the grid after adjusting a slider.
- Under **Colors**, choose **Base** for cubes at rest, **Mid** for intermediate displacement, or **Peak** for maximum color intensity. The strip below the swatches previews the gradient.
- With **Plasma** on, the cubes swirl and animated arcs extend to the inner wall of the sphere. Pink and violet flares mark the contact points.

## Source layout

| Path | What to look for |
| --- | --- |
| `src/main.py` | Application entry point. |
| `src/core/window.py` | Pygame event handling and the main loop. |
| `src/simulation/spring_system.py` | Spring motion, cursor repulsion, and collisions with the sphere. |
| `src/graphics/` | Cube rendering, camera, glass sphere, stand, picking, and plasma effects. |
| `src/ui/controls.py` | Sliders, color picker, and plasma toggle. |
| `src/config.py` | Grid dimensions, cube spacing, and the default palette. |
