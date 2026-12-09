import pygame as pg
import OpenGL.GL as GL 
import config as cfg

from graphics.renderer import Renderer
from ui.controls import ControlPanel
from graphics.mouse_picker import pick_visible_point



class Window:

     def __init__(self):
         
        # Initialize pygame
        pg.init()


        # Request a 24-bit depth buffer for 3D rendering
        pg.display.gl_set_attribute(
            pg.GL_DEPTH_SIZE, 24
        )

        # Configure the window
        flags = (
            pg.OPENGL | pg.DOUBLEBUF | pg.RESIZABLE
        )
        try:
            pg.display.gl_set_attribute(pg.GL_MULTISAMPLEBUFFERS, 1)
            pg.display.gl_set_attribute(pg.GL_MULTISAMPLESAMPLES, 4)
            pg.display.set_mode((cfg.WINDOW_WIDTH, cfg.WINDOW_HEIGHT), flags)
        except pg.error:
            pg.display.gl_set_attribute(pg.GL_MULTISAMPLEBUFFERS, 0)
            pg.display.gl_set_attribute(pg.GL_MULTISAMPLESAMPLES, 0)
            pg.display.set_mode((cfg.WINDOW_WIDTH, cfg.WINDOW_HEIGHT), flags)

        pg.display.set_caption(cfg.WINDOW_TITLE)


        self.renderer = Renderer()
        self.controls = ControlPanel(displacement = 3.0, intensity = 1.1)

        # Application state
        self.clock = pg.time.Clock()
        self.running = True

        self.dragging = False




     def handle_events(self):

         window_size = pg.display.get_window_size()


         for event in pg.event.get():

             if event.type == pg.QUIT:
                 self.running = False
                 continue

             # Let UI handle mouse events first unless cube rotation is already active
             if not self.dragging and self.controls.handle_event(event, window_size):
                if self.controls.consume_reset_request():
                    self.renderer.camera.reset()
                    self.renderer.rotation.reset()
                    self.renderer.spring.reset()
                    self.controls.reset_palette()
                continue

             if event.type == pg.KEYDOWN:
                 if event.key == pg.K_ESCAPE:
                     self.running = False

                 elif event.key == pg.K_r:
                     self.renderer.camera.reset()
                     self.renderer.rotation.reset()
                     self.renderer.spring.reset()
                     self.controls.reset_palette()
                

             elif event.type == pg.MOUSEBUTTONDOWN:
                 if event.button == 1:
                     if self.renderer.get_sphere_transition() > 0.01:
                         point = pick_visible_point(event.pos, window_size)
                         if self.renderer.stage.button_contains(point):
                             self.controls.toggle_plasma()
                             continue

                     self.dragging = True
                     self.renderer.rotation.begin_drag()

             elif event.type == pg.MOUSEBUTTONUP:
                 if event.button == 1 and self.dragging:
                     self.dragging = False
                     self.renderer.rotation.end_drag()

             elif event.type == pg.MOUSEMOTION:
                 if self.dragging:
                        dx, dy = event.rel
                        if self.renderer.get_sphere_transition() > 0.1:
                            self.renderer.camera.orbit(dx, dy)
                        else:
                            self.renderer.rotation.drag(dx, dy)

             elif event.type == pg.MOUSEWHEEL:
                 self.renderer.camera.zoom(event.y)


     def run (self):
         try: 
             while self.running:
                 delta_time = self.clock.tick(cfg.TARGET_FPS) / 1000.0

                 width, height = pg.display.get_window_size()
                 mouse_over_ui = self.controls.is_mouse_over(pg.mouse.get_pos(), (width, height))

                 self.renderer.render(delta_time, width, height, displacement = self.controls.get_value("displacement"),
                                      intensity = self.controls.get_value("intensity"), allow_mouse_interaction = not mouse_over_ui, 
                                      palette=self.controls.palette, plasma_active=self.controls.is_plasma_active())

                 self.handle_events()
                 self.controls.draw((width, height))

                 pg.display.flip()
  

                 fps = self.clock.get_fps()
                 pg.display.set_caption(f"{cfg.WINDOW_TITLE} - FPS: {fps:.0f}")

         finally:
                self.controls.cleanup()
                pg.quit()