import pygame as pg
import OpenGL.GL as GL 
import config as cfg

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

        pg.display.set_mode(
            (cfg.WINDOW_WIDTH, cfg.WINDOW_HEIGHT),
            flags
        )

        pg.display.set_caption(cfg.WINDOW_TITLE)

        #Initialize OpenGL
        GL.glViewport(0, 0, cfg.WINDOW_WIDTH, cfg.WINDOW_HEIGHT)
        GL.glClearColor(*cfg.BACKGROUND_COLOR)
        GL.glEnable(GL.GL_DEPTH_TEST)

        # Application state 
        self.clock = pg.time.Clock()
        self.running = True


     def handle_events(self):
         for event in pg.event.get():
             if event.type == pg.QUIT:
                 self.running = False
             elif event.type == pg.KEYDOWN:
                 if event.key == pg.K_ESCAPE:
                     self.running = False
             elif event.type in (pg.VIDEORESIZE,pg.WINDOWRESIZED,):
                 width, height = pg.display.get_window_size()
                 GL.glViewport(0, 0, width, height)

     def render (self):
         # Clear the previous frame
         GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
         

         # Display the rendered frame
         pg.display.flip()


     def run (self):
         try: 
             while self.running:
                 self.handle_events()
                 self.render()
                 self.clock.tick(cfg.TARGET_FPS)

                 fps = self.clock.get_fps()
                 pg.display.set_caption(f"{cfg.WINDOW_TITLE} - FPS: {fps:.0f}")

         finally:
                pg.quit()