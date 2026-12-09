import pygame as pg
from OpenGL.GL import *

from tkinter import Tk, colorchooser
from config import DEFAULT_PALETTE

class ControlPanel:
    """Floating 2D OpenGL overlay panel for tuning displacement and intensity."""

    def __init__(self, displacement=3.0, intensity=1.1):
        self.width = 270
        self.margin = 12
        self.row_height = 30
        self.padding = 10
        self.collapsed = False
        self.colors_expanded = False
        self.palette = list(DEFAULT_PALETTE)

        # Data-driven slider definitions so rendering and drag logic stay shared
        self.sliders = [
            {"key": "displacement", "label": "displacement", "min": 0.5, "max": 8.0, "default": float(displacement), "value": float(displacement), "fmt": "{:.1f}"},
            {"key": "intensity",    "label": "intensity",    "min": 0.1, "max": 2.0, "default": float(intensity),    "value": float(intensity),    "fmt": "{:.2f}"},
        ]

        self.active_slider = None
        self.reset_requested = False

        self.active_slider = None
        self.reset_requested = False
        self.plasma_active = False  

        self.font = pg.font.SysFont('consolas,segoeui,arial', 14)
        self._surface = None
        self._dirty = True
        self._texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, self._texture_id)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glBindTexture(GL_TEXTURE_2D, 0)

    def get_value(self, key):
        for s in self.sliders:
            if s["key"] == key:
                return s["value"]
        raise KeyError(key)

    def reset_values(self):
        for s in self.sliders:
            s["value"] = s["default"]
        self._dirty = True

    def reset_palette(self):
        self.palette = list(DEFAULT_PALETTE)
        self._dirty = True


    def consume_reset_request(self):
        requested = self.reset_requested
        self.reset_requested = False
        return requested

    def is_plasma_active(self):
        return self.plasma_active

    def toggle_plasma(self):
        self.plasma_active = not self.plasma_active
        self._dirty = True

    def reset_plasma(self):
        if self.plasma_active:
            self.plasma_active = False
            self._dirty = True

    def _plasma_row(self):
        extra_rows = 2 if self.colors_expanded else 0
        return len(self.sliders) + 1 + extra_rows

    def _panel_rect(self, window_size):
        win_w, _ = window_size
        if self.collapsed:
            h = self.row_height
        else:
            # 2 sliders + Reset Cubes button + Close Controls button
            h = self.padding * 2 + (self._reset_row() + 2) * self.row_height
        x = max(self.margin, win_w - self.width - self.margin)
        y = self.margin
        return pg.Rect(x, y, self.width, h)

    def _slider_track_rect(self, panel_rect, index):
        y = panel_rect.y + self.padding + index * self.row_height + 6
        track_x = panel_rect.x + 108
        track_w = self.width - 108 - 54
        return pg.Rect(track_x, y, track_w, 18)

    def _button_rect(self, panel_rect, row_index):
        if self.collapsed:
            return pg.Rect(panel_rect.x, panel_rect.y, self.width, self.row_height)
        y = panel_rect.y + self.padding + row_index * self.row_height + 2
        return pg.Rect(panel_rect.x + 8, y, self.width - 16, self.row_height - 4)

    def _reset_row(self):
        return self._plasma_row() + 1

    def _swatches(self, panel):
        row = self._button_rect(panel, len(self.sliders) + 1)
        width = row.width // 3
        return [
            pg.Rect(row.x + i * width, row.y, width - 4, row.height)
            for i in range(3)
        ]

    def _rgb8(self, index):
        # OpenGL use RGB from 0 to 1, Pygame use RGB from 0 to 255.
        return tuple(round(channel * 255) for channel in self.palette[index])

    def _choose_color(self, index):
        initial = "#%02x%02x%02x" % self._rgb8(index)
        title = ("Base color", "Mid color", "Peak color")[index]

        root = Tk()
        root.withdraw()
        try:
            root.attributes("-topmost", True)
            _, selected = colorchooser.askcolor(
                color=initial,
                title=title,
                parent=root,
            )
        finally:
            root.destroy()

        if selected:
            color = pg.Color(selected)
            self.palette[index] = tuple(channel / 255 for channel in color[:3])
            self._dirty = True

    def _draw_colors(self, surf, panel):
        # surf in the left side control panel.
        local = pg.Rect(0, 0, panel.width, panel.height)
        header = self._button_rect(local, len(self.sliders))
        text_color = (220, 225, 235)
        title = "Colors [-]" if self.colors_expanded else "Colors [+]"
        image = self.font.render(title, True, text_color)
        surf.blit(image, (header.x + 4, header.y + 4))

        if not self.colors_expanded:
            return

        # Draw Base, Mid, Peak colors
        labels = ("Base", "Mid", "Peak")
        for i, rect in enumerate(self._swatches(local)):
            chip = pg.Rect(rect.x + 2, rect.y + 3, 20, rect.height - 6)
            pg.draw.rect(surf, self._rgb8(i), chip)
            pg.draw.rect(surf, (145, 150, 160), chip, 1)
            image = self.font.render(labels[i], True, text_color)
            surf.blit(image, (chip.right + 4, rect.y + 4))

        # Draw sliders.
        bar = self._button_rect(local, len(self.sliders) + 2).inflate(0, -12)
        base, mid, peak = [pg.Color(*self._rgb8(i)) for i in range(3)]

        for x in range(bar.width):
            t = x / (bar.width - 1)
            if t < 0.5:
                color = base.lerp(mid, t * 2)
            else:
                color = mid.lerp(peak, (t - 0.5) * 2)

            pg.draw.line(
                surf, color,
                (bar.x + x, bar.top),
                (bar.x + x, bar.bottom - 1),
            )

    def _update_slider_from_x(self, slider, mouse_x, track_rect):
        t = (mouse_x - track_rect.x) / max(1, track_rect.width)
        t = max(0.0, min(1.0, t))
        new_val = slider["min"] + t * (slider["max"] - slider["min"])
        if abs(new_val - slider["value"]) > 1e-6:
            slider["value"] = new_val
            self._dirty = True

    def is_mouse_over(self, mouse_pos, window_size):
        return self._panel_rect(window_size).collidepoint(mouse_pos)

    def handle_event(self, event, window_size):
        """Return True if the panel consumed the event so 3D rotation is suppressed."""
        panel = self._panel_rect(window_size)

        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if not panel.collidepoint(event.pos):
                return False

            if not self.collapsed:
                for i, slider in enumerate(self.sliders):
                    track = self._slider_track_rect(panel, i)
                    if track.collidepoint(event.pos):
                        self.active_slider = slider
                        self._update_slider_from_x(slider, event.pos[0], track)
                        return True

                colors_btn = self._button_rect(panel, len(self.sliders))
                if colors_btn.collidepoint(event.pos):
                    self.colors_expanded = not self.colors_expanded
                    self._dirty = True
                    return True

                if self.colors_expanded:
                    for i, rect in enumerate(self._swatches(panel)):
                        if rect.collidepoint(event.pos):
                            self._choose_color(i)
                            return True

                # Detect click on the plasma button
                plasma_btn = self._button_rect(panel, self._plasma_row())
                if plasma_btn.collidepoint(event.pos):
                    self.toggle_plasma()
                    return True

                reset_btn = self._button_rect(panel, self._reset_row())


                if reset_btn.collidepoint(event.pos):
                    self.reset_requested = True
                    return True

            toggle_btn = self._button_rect(panel, self._reset_row() + 1)
            if toggle_btn.collidepoint(event.pos):
                self.collapsed = not self.collapsed
                self._dirty = True
                return True

            return True  # Consume clicks on the panel background

        if event.type == pg.MOUSEMOTION and self.active_slider is not None:
            idx = self.sliders.index(self.active_slider)
            track = self._slider_track_rect(panel, idx)
            self._update_slider_from_x(self.active_slider, event.pos[0], track)
            return True

        if event.type == pg.MOUSEBUTTONUP and event.button == 1:
            if self.active_slider is not None:
                self.active_slider = None
                return True

        return False

    def _redraw_surface(self, window_size):
        panel = self._panel_rect(window_size)
        surf = pg.Surface((panel.width, panel.height), pg.SRCALPHA)

        # Panel background and border
        pg.draw.rect(surf, (24, 26, 32, 225), surf.get_rect(), border_radius=4)
        pg.draw.rect(surf, (65, 70, 82, 255), surf.get_rect(), width=1, border_radius=4)

        if not self.collapsed:
            for i, slider in enumerate(self.sliders):
                row_y = self.padding + i * self.row_height

                # Parameter label
                label_img = self.font.render(slider["label"], True, (220, 225, 235))
                surf.blit(label_img, (10, row_y + 7))

                # Slider track and active fill bar
                local_track = self._slider_track_rect(panel, i).move(-panel.x, -panel.y)
                pg.draw.rect(surf, (46, 50, 58), local_track, border_radius=2)

                ratio = (slider["value"] - slider["min"]) / (slider["max"] - slider["min"])
                fill_w = max(2, int(local_track.width * ratio))
                fill_rect = pg.Rect(local_track.x, local_track.y, fill_w, local_track.height)
                pg.draw.rect(surf, (45, 152, 218), fill_rect, border_radius=2)

                # Numeric readout box on the right
                val_box = pg.Rect(local_track.right + 6, local_track.y, 40, local_track.height)
                pg.draw.rect(surf, (38, 41, 48), val_box, border_radius=2)
                val_text = slider["fmt"].format(slider["value"])
                val_img = self.font.render(val_text, True, (125, 210, 255))
                surf.blit(val_img, (val_box.x + 5, val_box.y + 2))


            self._draw_colors(surf, panel)

            # Draw the Plasma button
            plasma_rect = self._button_rect(panel, self._plasma_row()).move(-panel.x, -panel.y)
            bg = (32, 68, 86) if self.plasma_active else (36, 39, 46)
            accent = (75, 225, 255) if self.plasma_active else (95, 110, 130)
            label = "Plasma: ON" if self.plasma_active else "Plasma: OFF"
            pg.draw.rect(surf, bg, plasma_rect, border_radius=3)
            pg.draw.rect(surf, accent, (plasma_rect.x, plasma_rect.y, 3, plasma_rect.height))
            plasma_img = self.font.render(label, True, (230, 234, 240))
            surf.blit(plasma_img, (plasma_rect.x + 12, plasma_rect.y + 5))


            # Reset Cubes button
            reset_rect = self._button_rect(panel, self._reset_row()).move(-panel.x, -panel.y)
            pg.draw.rect(surf, (36, 39, 46), reset_rect, border_radius=3)
            pg.draw.rect(surf, (220, 60, 80), (reset_rect.x, reset_rect.y, 3, reset_rect.height))
            reset_img = self.font.render("Reset Cubes", True, (230, 234, 240))
            surf.blit(reset_img, (reset_rect.x + 12, reset_rect.y + 5))

            toggle_rect = self._button_rect(panel, self._reset_row() + 1).move(-panel.x, -panel.y)
            toggle_label = "Close Controls"
        else:
            toggle_rect = surf.get_rect()
            toggle_label = "Open Controls"

        # Collapse/expand button
        toggle_img = self.font.render(toggle_label, True, (185, 192, 205))
        surf.blit(
            toggle_img,
            (
                toggle_rect.centerx - toggle_img.get_width() // 2,
                toggle_rect.centery - toggle_img.get_height() // 2,
            ),
        )

        self._surface = surf
        raw = pg.image.tobytes(surf, "RGBA", False)
        glBindTexture(GL_TEXTURE_2D, self._texture_id)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, panel.width, panel.height, 0, GL_RGBA, GL_UNSIGNED_BYTE, raw)
        glBindTexture(GL_TEXTURE_2D, 0)
        self._dirty = False

    def draw(self, window_size):
        """Render the cached UI texture over the 3D scene using 2D orthographic projection."""
        if self._dirty or self._surface is None:
            self._redraw_surface(window_size)

        panel = self._panel_rect(window_size)
        win_w, win_h = window_size
        if win_w <= 0 or win_h <= 0:
            return

        glPushAttrib(GL_ENABLE_BIT | GL_COLOR_BUFFER_BIT | GL_TEXTURE_BIT)
        glDisable(GL_LIGHTING)
        glDisable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self._texture_id)
        glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_REPLACE)

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, win_w, win_h, 0, -1, 1)

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        x1, y1 = panel.x, panel.y
        x2, y2 = panel.right, panel.bottom
        glBegin(GL_QUADS)
        glTexCoord2f(0.0, 0.0); glVertex2f(x1, y1)
        glTexCoord2f(1.0, 0.0); glVertex2f(x2, y1)
        glTexCoord2f(1.0, 1.0); glVertex2f(x2, y2)
        glTexCoord2f(0.0, 1.0); glVertex2f(x1, y2)
        glEnd()

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glPopAttrib()

    def cleanup(self):
        if self._texture_id:
            glDeleteTextures([self._texture_id])
            self._texture_id = 0