from OpenGL.GL import *
from graphics.cube_grid import CubeGrid
from graphics.camera import Camera
from graphics.cube_rotation import CubeRotation
from graphics.mouse_picker import get_mouse_interaction_ray
from simulation.spring_system import SpringSystem
from graphics.glass_sphere import GlassSphere
from graphics.stage import Stage
from graphics.plasma import PlasmaBeams
from config import *
import pygame as pg
import math

class Renderer:
    def __init__(self):
        self.grid = CubeGrid(grid_size=GRID_SIZE, cube_size=CUBE_SIZE, cube_gap=CUBE_GAP)
        self.camera = Camera()
        self.rotation = CubeRotation()
        self.spring = SpringSystem(self.grid.position)
        self.glass_sphere = GlassSphere(radius=7.2)
        self.stage = Stage(table_y=-10.45, stand_top_y=-7.0)
        self.plasma = PlasmaBeams(len(self.grid.position))
        self._plasma_time = 0.0
        self._prev_plasma_active = False
        glLightfv(GL_LIGHT0, GL_SPECULAR, (1.0, 1.0, 1.0, 1.0))


        glClearColor(*BACKGROUND_COLOR)
        glEnable(GL_DEPTH_TEST)
        # glEnable(GL_MULTISAMPLE)

        # Bật ánh sáng 3D cho các mặt khối
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        glEnable(GL_NORMALIZE)

        glLightfv(GL_LIGHT0, GL_AMBIENT, (0.15, 0.18, 0.22, 1.0))
        glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.90, 0.92, 0.96, 1.0))

    def get_sphere_transition(self):
        # 0.0 when zoomed in (<= 15), smoothly reaches 1.0 at distance >= 22
        t = max(0.0, min(1.0, (self.camera.distance - 15.0) / 7.0))
        return t * t * (3.0 - 2.0 * t)


    def render(self, delta_time, width, height, displacement = 3.0, intensity = 1.1, 
               allow_mouse_interaction = True, palette=DEFAULT_PALETTE, plasma_active=False):

        zoom_t = self.get_sphere_transition()



        # Keep the camera do not crawl under the table when in the sphere status
        if zoom_t > 0.01 and self.camera.pitch < 6.0:
            self.camera.pitch = 6.0




        # Change the background color from black -> blue grey studio when zoom out 
        bg_r = 0.13 * zoom_t
        bg_g = 0.15 * zoom_t
        bg_b = 0.19 * zoom_t
        glClearColor(bg_r, bg_g, bg_b, 1.0)

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # Enable fog so the table edges blend smoothly into the background
        if zoom_t > 0.01:
            glEnable(GL_FOG)
            glFogi(GL_FOG_MODE, GL_LINEAR)
            glFogfv(GL_FOG_COLOR, (bg_r, bg_g, bg_b, 1.0))
            glFogf(GL_FOG_START, 24.0)
            glFogf(GL_FOG_END, 55.0)
        else:
            glDisable(GL_FOG)

        # Slightly lower the camera target to the midpoint between the sphere and the stand when zooming out.
        self.camera.apply(width, height, target_y=-2.0 * zoom_t)

        # Đặt nguồn sáng cố định theo góc camera (trên - phải - trước)
        glLightfv(GL_LIGHT0, GL_POSITION, (6.0, 10.0, 12.0, 0.0))

        # 1. Draw the table and a base of the sphere
        self.stage.draw(visibility=zoom_t)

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

        # Limited inside the sphere
        inner_limit = None

        if zoom_t > 0.01:
            cube_corner_radius = (self.grid.cube_size * 0.5) * math.sqrt(3.0)
            inner_limit = self.glass_sphere.radius - cube_corner_radius - 0.06

        self.spring.apply_mouse_field(
            ray_origin,
            ray_dir,
            displacement=displacement,
            intensity=intensity,
            max_radius=inner_limit,
        )
        self.spring.update(delta_time, max_radius=inner_limit)


        # trigger an immediate scatter() burst so cubes spring outward right away
        if plasma_active and not self._prev_plasma_active:
            self.spring.scatter(strength=8.0)
        self._prev_plasma_active = plasma_active


        # Spin the cubes inside the sphere when plasma_active is True
        if plasma_active:
            self._plasma_time += delta_time
            self.rotation.yaw = (self.rotation.yaw + 75.0 * delta_time) % 360.0
            self.rotation.pitch = (self.rotation.pitch + 20.0 * delta_time) % 360.0


        # Choose force field & keep inside inner_limit whenever the sphere is visible OR plasma is active
        inner_limit = None
        if zoom_t > 0.01 or plasma_active:
            cube_corner_radius = (self.grid.cube_size * 0.5) * math.sqrt(3.0)
            inner_limit = self.glass_sphere.radius - cube_corner_radius - 0.06

        if plasma_active:
            self.spring.apply_plasma_field(self._plasma_time, max_radius=inner_limit)
        else:
            self.spring.apply_mouse_field(
                ray_origin, ray_dir,
                displacement=displacement,
                intensity=intensity,
                max_radius=inner_limit,
            )
        self.spring.update(delta_time, max_radius=inner_limit)


        # Draw a cube inside
        self.grid.position[:] = [tuple(p) for p in self.spring.position]
        colors = self.spring.get_colors(palette)
        self.grid.draw(colors)

        if plasma_active:
            self.plasma.draw(
                positions=self.spring.position,
                home_positions=self.spring.home,
                base_color=palette[0],  # Matches the cube's Base color
                sphere_radius=self.glass_sphere.radius,
                time=self._plasma_time,
            )

        glPopMatrix()

        # Fade the glass sphere in as the camera zooms out (13.0 -> 20.0)
        t = max(0.0, min(1.0, (self.camera.distance - 13.0) / 7.0))
        sphere_opacity = t * t * (3.0 - 2.0 * t)
        self.glass_sphere.draw(opacity=sphere_opacity)

        glDisable(GL_FOG)
