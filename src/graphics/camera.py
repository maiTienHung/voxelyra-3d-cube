import math 

from OpenGL.GL import *
from OpenGL.GLU import *

class Camera:
    def __init__(self):
        self.distance = 15.0 # Distacne from origin
        self.yaw = 40.0
        self.pitch = 20.0


    def apply(self, width, height):

        height = max(1, height)

        # Set rendering area 
        glViewport(0, 0, width, height)

        # Persective projection
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()

        gluPerspective(45.0, width / height, 0.1, 100.0)

        # Camera position 

        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        yaw_rad = math.radians(self.yaw)
        pitch_rad = math.radians(self.pitch)

        x = self.distance * math.cos(pitch_rad) * math.sin(yaw_rad)
        y = self.distance * math.sin(pitch_rad)

        z = self.distance * math.cos(pitch_rad) * math.cos(yaw_rad)

        gluLookAt(x, y, z, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    # def orbit (self, dx, dy):
    #     self.yaw += dx
    #     self.pitch += dy
    #     # Clamp pitch to avoid flipping
    #     self.pitch = max(-89.0, min(89.0, self.pitch))

    def zoom(self, direction):
        self.distance -= direction * 0.5

        self.distance = max(3.0, min(20.0, self.distance))


    def reset(self):
        self.distance = 15.0
        self.yaw = 40.0
        self.pitch = 20.0
