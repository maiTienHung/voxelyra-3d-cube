import math 

from OpenGL.GL import *
from OpenGL.GLU import *

class Camera:
    def __init__(self):
        self.distance = 15.0 # Distacne from origin
        self.yaw = 40.0
        self.pitch = 20.0


    def apply(self, width, height, target_y=0.0):
        height = max(1, height)
        glViewport(0, 0, width, height)

        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45.0, width / height, 0.1, 200.0)

        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        yaw_rad = math.radians(self.yaw)
        pitch_rad = math.radians(self.pitch)

        x = self.distance * math.cos(pitch_rad) * math.sin(yaw_rad)
        y = target_y + self.distance * math.sin(pitch_rad)
        z = self.distance * math.cos(pitch_rad) * math.cos(yaw_rad)

        gluLookAt(x, y, z, 0.0, target_y, 0.0, 0.0, 1.0, 0.0)

    def orbit(self, dx, dy, sensitivity=0.35, min_pitch=6.0, max_pitch=82.0):
        self.yaw = (self.yaw - dx * sensitivity) % 360.0
        self.pitch = max(min_pitch, min(max_pitch, self.pitch + dy * sensitivity))

    def zoom(self, direction):
        self.distance -= direction * 0.8
        self.distance = max(3.0, min(34.0, self.distance))


    def reset(self):
        self.distance = 15.0
        self.yaw = 40.0
        self.pitch = 20.0
