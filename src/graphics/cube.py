from OpenGL.GL import *

class Cube:
    def __init__(self):
        self.vertices = [
            (-1, -1, -1), ( 1, -1, -1), ( 1,  1, -1), (-1,  1, -1),
            (-1, -1,  1), ( 1, -1,  1), ( 1,  1,  1), (-1,  1,  1)
        ]

        self.faces = [
            (4, 5, 6, 7),  # Front
            (1, 0, 3, 2),  # Back
            (0, 4, 7, 3),  # Left
            (5, 1, 2, 6),  # Right
            (3, 7, 6, 2),  # Top
            (0, 1, 5, 4)   # Bottom
        ]

        self.normals = [
            ( 0,  0,  1),  # Front
            ( 0,  0, -1),  # Back
            (-1,  0,  0),  # Left
            ( 1,  0,  0),  # Right
            ( 0,  1,  0),  # Top
            ( 0, -1,  0),  # Bottom
        ]

        self.colors = [(0.6, 0.65, 0.7)] * 6

    def draw(self, color=None):
        glBegin(GL_QUADS)
        for i, face in enumerate(self.faces):
            glNormal3fv(self.normals[i])
            if color is None:
                glColor3fv(self.colors[i])
            else:
                glColor3f(float(color[0]), float(color[1]), float(color[2]))
            for vertex_index in face:
                glVertex3fv(self.vertices[vertex_index])
        glEnd()