from OpenGL.GL import *
from graphics.cube_grid import CubeGrid
from graphics.camera import Camera
from graphics.cube_rotation import CubeRotation
from graphics.mouse_picker import get_mouse_interaction_ray
from simulation.spring_system import SpringSystem
from config import *
import pygame as pg

class Renderer:
    def __init__(self):
        self.grid = CubeGrid(grid_size=GRID_SIZE, cube_size=CUBE_SIZE, cube_gap=CUBE_GAP)
        self.camera = Camera()
        self.rotation = CubeRotation()
        self.spring = SpringSystem(self.grid.position)

        glClearColor(*BACKGROUND_COLOR)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_MULTISAMPLE)

        # Bật ánh sáng 3D cho các mặt khối
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        glEnable(GL_NORMALIZE)

        glLightfv(GL_LIGHT0, GL_AMBIENT, (0.15, 0.18, 0.22, 1.0))
        glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.90, 0.92, 0.96, 1.0))



    def render(self, delta_time, width, height, displacement = 3.0, intensity = 1.1, allow_mouse_interaction = True, palette=DEFAULT_PALETTE,):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        self.camera.apply(width, height)

        # Đặt nguồn sáng cố định theo góc camera (trên - phải - trước)
        glLightfv(GL_LIGHT0, GL_POSITION, (6.0, 10.0, 12.0, 0.0))

        self.rotation.update(delta_time)

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()

        glRotatef(self.rotation.pitch, 1.0, 0.0, 0.0)
        glRotatef(self.rotation.yaw, 0.0, 1.0, 0.0)

        ray_origin, ray_dir = None, None
        if allow_mouse_interaction and pg.mouse.get_focused() and not pg.mouse.get_pressed()[0]:
            ray_origin, ray_dir = get_mouse_interaction_ray(
                mouse_pos=pg.mouse.get_pos(),
                window_size=(width, height),
                positions=self.spring.home,
                cube_size=self.grid.cube_size,
            )

        self.spring.apply_mouse_field(ray_origin, ray_dir, displacement = displacement, intensity = intensity)
        self.spring.update(delta_time)

        self.grid.position[:] = [tuple(p) for p in self.spring.position]
        colors = self.spring.get_colors(palette)
        self.grid.draw(colors)

        glPopMatrix()