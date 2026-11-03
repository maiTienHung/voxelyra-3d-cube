from OpenGL.GL import *

class Cube:
    def __init__(self):
        # 8 vertices of a cube
        self.vertices = [
            (-1, -1, -1),
            ( 1, -1, -1),
            ( 1,  1, -1),
            (-1,  1, -1),
            (-1, -1,  1),
            ( 1, -1,  1),
            ( 1,  1,  1),
            (-1,  1,  1)
        ]

        # Each face containe 4 vertex indices
        self.faces = [
            (4, 5, 6, 7),  # Front face
            (1, 0, 3, 2),  # Back face
            (0, 4, 7, 3),  # Left face
            (5, 1, 2, 6),  # Right face
            (3, 7, 6, 2),  # Top face
            (0, 1, 5, 4)   # Bottom face
        ]

        #RGB colors for each face
        self.colors = [
            (0.0, 0.85, 1.0),   # Cyan
            (0.4, 0.2, 0.9),    # Purple
            (0.1, 0.3, 0.8),    # Blue
            (0.9, 0.3, 0.6),    # Pink
            (0.3, 0.9, 0.7),    # Mint
            (0.2, 0.2, 0.5),    #Dark blue
        ]

        # 12 edges of the cube
        self.edges = [
            (0, 1), (1, 2), (2, 3), (3, 0),  # Bottom edges
            (4, 5), (5, 6), (6, 7), (7, 4),  # Top edges
            (0, 4), (1, 5), (2, 6), (3, 7)   # Side edges
        ]

    def draw(self):

        # Draw 6 colored faces
        glBegin(GL_QUADS)

        for i, face in enumerate(self.faces):
            glColor3fv(self.colors[i])  # Set color for the face

            for vertex_index in face:
                glVertex3fv(self.vertices[vertex_index])

        glEnd()

        # Draw bright outlines
        glLineWidth(2.0)
        glColor3f(1.0, 1.0, 1.0)  

        glBegin(GL_LINES)

        for edge in self.edges:
            for vertex_index in edge:
                glVertex3fv(self.vertices[vertex_index])

        glEnd()
