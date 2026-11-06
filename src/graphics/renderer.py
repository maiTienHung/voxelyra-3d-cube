from OpenGL.GL import *

from graphics.cube_grid import CubeGrid
from graphics.camera import Camera
from graphics.cube_rotation import CubeRotation
from graphics.mouse_picker import pick_cube, draw_selection

from simulation.spring_system import SpringSystem

from config import *

import pygame as pg

class Renderer:

    def __init__(self):
        self.grid = CubeGrid(grid_size = GRID_SIZE, cube_size = CUBE_SIZE, cube_gap = CUBE_GAP)
        self.camera = Camera()
        self.rotation = CubeRotation()
        self.spring = SpringSystem(self.grid.position)

        self.rotation_angle = 0.0
        self.rotation_speed = 5.0  # degrees per second

        glClearColor(*BACKGROUND_COLOR)
        glEnable(GL_DEPTH_TEST)


    def render(self, delta_time, width, height):

        # Clear color and depth buffers
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # Update camera 
        self.camera.apply(width, height)
        
        self.rotation.update(delta_time)

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()

        # Rotate the cube
        glRotatef(self.rotation.pitch, 1.0, 0.0, 0.0)
        glRotatef(self.rotation.yaw, 0.0, 1.0, 0.0)

        self.spring.update(delta_time)
        self.grid.position[:] = [tuple(p) for p in self.spring.position]

        # Disable cube selection while dragging with the left mouse button

        hovered_index = None

        if pg.mouse.get_focused() and not pg.mouse.get_pressed()[0]:
            hovered_index = pick_cube(
                mouse_pos = pg.mouse.get_pos(),
                window_size = pg.display.get_window_size(),
                positions = self.grid.position,
                cube_size = self.grid.cube_size)


        # Repel nearby cubes while the mouse is over a cube 
        if hovered_index is not None:
            self.spring.apply_hover(hovered_index, delta_time)

        self.grid.draw()

        # Draw a cyan outline around the selected cube
        if hovered_index is not None:
            draw_selection(
                self.grid.position[hovered_index],
                self.grid.cube_size)


        glPopMatrix()


        