import math
import numpy as np
from OpenGL.GL import *


class Stage:
    """Table surface and tapered 4-sided stand supporting the glass sphere."""

    def __init__(self, table_y=-10.45, stand_top_y=-5.75):
        self.table_y = float(table_y)
        self.stand_top_y = float(stand_top_y)
        self.table_verts, self.table_indices = self._build_table(size=70.0, divisions=36)
        self.stand_faces = self._build_stand_faces()

        self.button_lift = 0.015
        self.button_height = 0.10
        self.button_face_radius = 0.44
        self.button_outer_radius = 0.54

    def _build_table(self, size, divisions):
        half = size * 0.5
        coords = np.linspace(-half, half, divisions + 1)
        gx, gz = np.meshgrid(coords, coords, indexing="ij")
        gy = np.full_like(gx, self.table_y)
        verts = np.stack([gx, gy, gz], axis=-1).reshape(-1, 3).astype(np.float32)

        indices = []
        stride = divisions + 1
        for i in range(divisions):
            for j in range(divisions):
                a = i * stride + j
                b = a + stride
                indices.append((a, a + 1, b + 1, b))
        return verts, np.asarray(indices, dtype=np.int32)

    def _build_stand_faces(self):
        # 4-sided tapered frustum + thin bottom plinth sitting flush on table_y
        top_y = self.stand_top_y
        plinth_top_y = self.table_y + 0.25
        bottom_y = self.table_y

        top_r = 1.95
        mid_r = 3.95
        base_r = 4.25

        def ring(y, r):
            return [(-r, y, r), (r, y, r), (r, y, -r), (-r, y, -r)]

        def quad_normal(p0, p1, p2):
            v1 = np.subtract(p1, p0)
            v2 = np.subtract(p2, p0)
            n = np.cross(v1, v2)
            norm = np.linalg.norm(n)
            return tuple((n / max(norm, 1e-8)).tolist())

        faces = []
        for upper, lower in ((ring(top_y, top_r), ring(plinth_top_y, mid_r)),
                             (ring(plinth_top_y, base_r), ring(bottom_y, base_r))):
            for i in range(4):
                j = (i + 1) % 4
                quad = (lower[i], lower[j], upper[j], upper[i])
                faces.append((quad_normal(quad[0], quad[1], quad[2]), quad))

        # Top cap of plinth lip
        lip = ring(plinth_top_y, base_r)
        faces.append(((0.0, 1.0, 0.0), (lip[0], lip[1], lip[2], lip[3])))
        return faces



    def _draw_collar(self, radius=2.35, height=0.35, segments=36):
        """Circular ring at the top of the stand where the glass sphere rests."""
        y_top = self.stand_top_y + height * 0.5
        y_bot = self.stand_top_y - height * 0.5

        glBegin(GL_QUAD_STRIP)
        for i in range(segments + 1):
            angle = 2.0 * math.pi * i / segments
            cx, cz = math.cos(angle), math.sin(angle)
            glNormal3f(cx, 0.15, cz)
            glVertex3f(cx * radius, y_bot, cz * radius)
            glVertex3f(cx * (radius * 0.96), y_top, cz * (radius * 0.96))
        glEnd()

    def _draw_shadow(self, radius=5.6, segments=36):
        """Soft contact shadow on the table beneath the stand."""
        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDepthMask(GL_FALSE)

        y = self.table_y + 0.015
        glBegin(GL_TRIANGLE_FAN)
        glColor4f(0.0, 0.0, 0.0, 0.65)
        glVertex3f(0.0, y, 0.0)
        glColor4f(0.0, 0.0, 0.0, 0.0)
        for i in range(segments + 1):
            a = 2.0 * math.pi * i / segments
            glVertex3f(math.cos(a) * radius, y, math.sin(a) * radius)
        glEnd()

        glDepthMask(True)
        glDisable(GL_BLEND)
        glEnable(GL_LIGHTING)

    def button_contains(self, point):
        if point is None:
            return False

        # Measure the point relative to the sloped front face of the stand.
        normal, quad = self.stand_faces[0]
        normal = np.asarray(normal)
        delta = point - np.mean(quad, axis=0)

        axial = np.dot(delta, normal)
        height = axial - self.button_lift
        tolerance = 0.004

        if not -tolerance <= height <= self.button_height + tolerance:
            return False

        # The silver rim narrows toward the blue face of the button.
        t = np.clip(height / self.button_height, 0.0, 1.0)
        radius = (1.0 - t) * self.button_outer_radius + t * self.button_face_radius
        radial_distance = np.linalg.norm(delta - axial * normal)

        return radial_distance <= radius + tolerance


    def _draw_button(self, visibility):
        
        normal, quad = self.stand_faces[0]
        x, y, z = np.mean(quad, axis=0)
        tilt = math.degrees(math.atan2(normal[1], normal[2]))

        glPushMatrix()
        glTranslatef(x, y, z)           # Place the button at the center of the base's surface
        glRotatef(-tilt, 1, 0, 0)       # Tilt the button to match the slope of the base
        glTranslatef(0, 0, self.button_lift)

        segments = 32
        outer_radius = self.button_outer_radius
        face_radius = self.button_face_radius
        height = self.button_height

        # A beveled silver rim rising from the base to the top of the button
        glColor3f(0.45 * visibility, 0.50 * visibility, 0.55 * visibility)
        glBegin(GL_QUAD_STRIP)
        for i in range(segments + 1):
            angle = math.tau * i / segments
            c, s = math.cos(angle), math.sin(angle)
            glNormal3f(c, s, 1.0)
            glVertex3f(face_radius * c, face_radius * s, height)
            glVertex3f(outer_radius * c, outer_radius * s, 0.0)
        glEnd()

        # A circular blue face sitting on top of the rim
        glColor3f(0.12 * visibility, 0.78 * visibility, 0.95 * visibility)
        glBegin(GL_TRIANGLE_FAN)
        glNormal3f(0, 0, 1)
        glVertex3f(0, 0, height)
        for i in range(segments + 1):
            angle = math.tau * i / segments
            glVertex3f(
                face_radius * math.cos(angle),
                face_radius * math.sin(angle),
                height,
            )
        glEnd()

        glPopMatrix()


    def draw(self, visibility=1.0):
        if visibility <= 0.01:
            return

        glPushAttrib(GL_ENABLE_BIT | GL_LIGHTING_BIT | GL_CURRENT_BIT)

        # Draw subdivided glossy dark table
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.35, 0.38, 0.42, 1.0))
        glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 36.0)
        glColor3f(0.11 * visibility, 0.12 * visibility, 0.14 * visibility)

        glNormal3f(0.0, 1.0, 0.0)
        glEnableClientState(GL_VERTEX_ARRAY)
        glVertexPointer(3, GL_FLOAT, 0, self.table_verts)
        glDrawElements(GL_QUADS, self.table_indices.size, GL_UNSIGNED_INT, self.table_indices)
        glDisableClientState(GL_VERTEX_ARRAY)

        self._draw_shadow()

        # Draw dark matte-satin stand
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.22, 0.24, 0.28, 1.0))
        glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 24.0)
        glColor3f(0.09 * visibility, 0.09 * visibility, 0.11 * visibility)

        glBegin(GL_QUADS)
        for normal, quad in self.stand_faces:
            glNormal3fv(normal)
            for v in quad:
                glVertex3fv(v)
        glEnd()

        self._draw_collar()
        self._draw_button(visibility)
        glPopAttrib()