from OpenGL.GL import *

from graphics.cube import Cube

class CubeGrid:

    def __init__ (self, grid_size = 5, cube_size = 1.0, cube_gap = 0.16):
            self.grid_size = grid_size
            self.cube_size = cube_size
            self.cube_gap = cube_gap


            self.spacing = self.cube_size + self.cube_gap  


            self.cubes = Cube()  # Single cube instance to be reused for drawing

            # self.cubes.colors = [
            #    (0.70, 0.75, 0.81),
            #    (0.35, 0.39, 0.46),
            #    (0.47, 0.52, 0.60),
            #    (0.62, 0.68, 0.76),
            #    (0.83, 0.87, 0.92),
            #    (0.40, 0.44, 0.51),
            #     ]

            self.position = []
            
            self.create_grid()


    def create_grid(self):
            self.position.clear()

            # Center the entire grid around the origin
            offset = (self.grid_size - 1) / 2

            for x in range(self.grid_size):
                for y in range(self.grid_size):
                    for z in range(self.grid_size):
                        pos_x = (x - offset) * self.spacing
                        pos_y = (y - offset) * self.spacing
                        pos_z = (z - offset) * self.spacing
                        self.position.append((pos_x, pos_y, pos_z))

            print(f"Created grid with {len(self.position)} cubes."
                  f"({self.grid_size}x"
                  f"{self.grid_size}x"
                  f"{self.grid_size})")

            print("Number of cubes:", len(self.position))
            print("Number of unique positions:", len(set(self.position)))

    def draw(self, colors=None):

        # Scale from original Cube [-1, 1] vertices
        scale = self.cube_size / 2.0

        for i, (x, y, z) in enumerate(self.position):


            # Save current transformation
            glPushMatrix()

            # Move cube to its assigned position
            glTranslatef(x, y, z)

            # Scale the cube to the desired size
            glScalef(scale, scale, scale)

            # Get the color for this cube if a color array is provided
            cube_color = colors[i] if colors is not None else None

            # Draw the cube
            self.cubes.draw(cube_color)

            # Restore previous transformation
            glPopMatrix()


