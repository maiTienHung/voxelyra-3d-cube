from OpenGL.GL import *

from graphics.cube import Cube
from graphics.camera import Camera

from config import BACKGROUND_COLOR


class Renderer:
    def __init__(self):
        self.cube = Cube()
        self.camera = Camera()

        self.rotation_angle = 0.0
        self.rotation_speed = 5.0  # degrees per second

        glClearColor(*BACKGROUND_COLOR)
        glEnable(GL_DEPTH_TEST)


    def render(self, delta_time, width, height):

        # Clear color and depth buffers
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # Update camera 
        self.camera.apply(width, height)
        
        # Frame-rate independent rotation
        self.rotation_angle += self.rotation_speed * delta_time

        self.rotation_angle %= 360.0  # Keep angle within [0, 360)

        # Save current transformation 
        glPushMatrix()

        # Rotate the cube
        glRotatef(self.rotation_angle, 0.0, 1.0, 0.0)

        glRotatef(15, 1.0, 0.0, 0.0)  # Slight tilt for better view


        # Render Cube
        self.cube.draw()

        # Restore previous transformation
        glPopMatrix()



        