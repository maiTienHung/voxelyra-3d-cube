import pygame as pg
import OpenGL.GL as GL 
import config as cfg

from graphics.renderer import Renderer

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

        # Application state
        self.clock = pg.time.Clock()
        self.running = True

        self.dragging = False


     def handle_events(self):
         for event in pg.event.get():

             # Press T to test the spring animation
             if event.type == pg.KEYDOWN and event.key == pg.K_t:
                 self.renderer.spring.scatter()

             if event.type == pg.QUIT:
                 self.running = False

             elif event.type == pg.KEYDOWN:
                 if event.key == pg.K_ESCAPE:
                     self.running = False

                 elif event.key == pg.K_r:
                     self.renderer.camera.reset()
                     self.renderer.rotation.reset()
                     self.renderer.spring.reset()
      

             elif event.type == pg.MOUSEBUTTONDOWN:
                 if event.button == 1:  # Left mouse button
                     self.dragging = True
                     self.renderer.rotation.begin_drag()

             elif event.type == pg.MOUSEBUTTONUP:
                 if event.button == 1:  # Left mouse button
                     self.dragging = False
                     self.renderer.rotation.end_drag()

             elif event.type == pg.MOUSEMOTION:
                 if self.dragging:
                        dx, dy = event.rel
                        self.renderer.rotation.drag(dx, dy)

             elif event.type == pg.MOUSEWHEEL:
                 self.renderer.camera.zoom(event.y)


     def run (self):
         try: 
             while self.running:
                 delta_time = self.clock.tick(cfg.TARGET_FPS) / 1000.0

                 self.handle_events()

                 width, height = pg.display.get_window_size()

                 self.renderer.render(delta_time, width, height)

                 pg.display.flip()
  

                 fps = self.clock.get_fps()
                 pg.display.set_caption(f"{cfg.WINDOW_TITLE} - FPS: {fps:.0f}")

         finally:
                pg.quit()