from OpenGL.GL import *

from graphics.cube_grid import CubeGrid
from graphics.camera import Camera
from graphics.cube_rotation import CubeRotation

from config import *

class Renderer:

    def __init__(self):
        self.grid = CubeGrid(grid_size = GRID_SIZE, cube_size = CUBE_SIZE, cube_gap = CUBE_GAP)
        self.camera = Camera()
        self.rotation = CubeRotation()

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

        # Save current transformation 
        glPushMatrix()

        # Rotate the cube
        glRotatef(self.rotation.pitch, 1.0, 0.0, 0.0)
        glRotatef(self.rotation.yaw, 0.0, 1.0, 0.0)


        # Render Cube
        self.grid.draw()

        # Restore previous transformation
        glPopMatrix()



        