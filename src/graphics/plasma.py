import math
import numpy as np
from OpenGL.GL import *


class PlasmaBeams:
    """Renders animated electrical plasma arcs from each cube center to the inner sphere wall."""

    def __init__(self, count, segments=6):
        self.segments = int(segments)
        rng = np.random.default_rng(7)
        self.phases = rng.uniform(0.0, 2.0 * math.pi, size=(count, 1))
        self.t_steps = np.linspace(0.0, 1.0, self.segments + 1, dtype=np.float32)
        self.envelope = np.sin(math.pi * self.t_steps)[None, :, None]  # 0 at ends, peak in middle

        # Five rings fade across the glass. Two smaller rings taper back into the arc.
        radii = np.array([0.0, 0.095, 0.26, 0.51, 0.84, 0.055, 0.018], dtype=np.float32)
        sectors = 20
        angles = np.arange(sectors) * (math.tau / sectors)
        phase = self.phases
        # Vary the shape of each contact patch.
        outline = 1 + 0.09 * np.sin(3 * angles + phase) + 0.05 * np.cos(5 * angles - phase)
        size = rng.uniform(0.76, 1.15, size=(count, 1)) * outline
        radius = radii[None, :, None] * size[:, None, :]
        self.contact_x = (radius * np.cos(angles)).astype(np.float32)
        self.contact_y = (radius * np.sin(angles) * 0.84).astype(np.float32)

        # RGBA colors fade from a bright center to a transparent outer edge.
        self.ring_colors = np.array([
            (1.00, 0.73, 0.90, 0.98),  # Hot pink-white center
            (1.00, 0.30, 0.66, 0.78),  # Bright pink inner ring
            (1.00, 0.10, 0.58, 0.40),  # Pink halo
            (0.76, 0.05, 0.54, 0.13),  # Soft violet halo
            (0.54, 0.04, 0.58, 0.00),  # Transparent outer edge
            (1.00, 0.23, 0.70, 0.45),  # Bright flare near the glass
            (0.80, 0.16, 0.88, 0.00),  # Flare fades into the beam
        ], dtype=np.float32)
        self.contact_colors = np.empty((count, len(radii), sectors, 4), dtype=np.float32)
        self.contact_colors[:] = self.ring_colors[None, :, None, :]

        # Connect neighboring rings so OpenGL interpolates their colors.
        triangles = []
        for inner, outer in ((0, 1), (1, 2), (2, 3), (3, 4), (1, 5), (5, 6)):
            for i in range(sectors):
                j = (i + 1) % sectors
                a, b = inner * sectors + i, inner * sectors + j
                c, d = outer * sectors + i, outer * sectors + j
                if inner != 0:  # The first ring is a single point.
                    triangles.append((a, d, b))
                triangles.append((a, c, d))
        offsets = np.arange(count, dtype=np.uint32) * (len(radii) * sectors)
        self.contact_indices = (np.asarray(triangles, dtype=np.uint32)
                                + offsets[:, None, None]).ravel()

    def _contact_vertices(self, end_pts, previous_pts, u, v, wall_radius, time):
        # Give each beam its own flicker phase.
        pulse = (0.78 + 0.16 * np.sin(4.2 * time + self.phases)
                 + 0.06 * np.sin(9.1 * time - self.phases)).astype(np.float32)
        # Spread the halo along the two tangent vectors at the contact point.
        offsets = (self.contact_x[..., None] * u[:, None, None, :]
                   + self.contact_y[..., None] * v[:, None, None, :])
        verts = end_pts[:, None, None, :] + offsets * (0.85 + 0.15 * pulse[:, :, None, None])
        # Project the halo onto the same curved inner wall as the beam endpoint.
        verts *= wall_radius / np.maximum(np.linalg.norm(verts, axis=-1, keepdims=True), 1e-5)

        # Follow the actual last segment so the pink flare joins the moving arc, even at the rim.
        along_arc = previous_pts - end_pts
        length = np.linalg.norm(along_arc, axis=1, keepdims=True)
        along_arc *= np.minimum(1.0, 0.72 / np.maximum(length, 1e-5))
        verts[:, 5] += 0.36 * along_arc[:, None, :]
        verts[:, 6] += along_arc[:, None, :]

        self.contact_colors[..., 3] = (pulse * self.ring_colors[:, 3])[:, :, None]
        return verts.reshape(-1, 3)

    def _build_vertices(self, positions, home_positions, sphere_radius, time):
        pos = np.asarray(positions, dtype=np.float32)
        home = np.asarray(home_positions, dtype=np.float32)

        # Outward radial direction from sphere center through each cube center
        norms = np.linalg.norm(pos, axis=1, keepdims=True)
        dirs = pos / np.maximum(norms, 1e-5)

        # Fallback direction if a cube passes right through (0, 0, 0)
        near_origin = norms[:, 0] < 1e-4
        if np.any(near_origin):
            h_norms = np.linalg.norm(home[near_origin], axis=1, keepdims=True)
            fallback = home[near_origin] / np.maximum(h_norms, 1e-5)
            fallback[h_norms[:, 0] < 1e-4] = (0.0, 1.0, 0.0)
            dirs[near_origin] = fallback

        wall_radius = float(sphere_radius - 0.08)
        end_pts = dirs * wall_radius

        # Build two axes perpendicular to each beam for electrical jitter
        ref = np.tile(np.array([0.0, 1.0, 0.0], dtype=np.float32), (len(pos), 1))
        almost_up = np.abs(dirs[:, 1]) > 0.9
        ref[almost_up] = (1.0, 0.0, 0.0)

        u = np.cross(dirs, ref)
        u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-5)
        v = np.cross(dirs, u)

        # Interpolate straight path: (N, segments+1, 3)
        t = self.t_steps[None, :, None]
        pts = pos[:, None, :] * (1.0 - t) + end_pts[:, None, :] * t

        # Add high-frequency crackle in the middle of each beam (0 at cube center & wall)
        wave = self.phases + time * 14.0 + t[:, :, 0] * 9.0
        jitter_u = np.sin(wave * 1.7) * 0.28 + np.sin(wave * 3.9) * 0.12
        jitter_v = np.cos(wave * 2.1) * 0.28 + np.cos(wave * 4.3) * 0.12

        pts += self.envelope * (
            u[:, None, :] * jitter_u[:, :, None] + v[:, None, :] * jitter_v[:, :, None]
        )

        # Convert polyline points into GL_LINES pairs
        pts[:, -1, :] = end_pts
        lines = np.stack([pts[:, :-1, :], pts[:, 1:, :]], axis=2).reshape(-1, 3)
        contacts = self._contact_vertices(end_pts, pts[:, -2, :], u, v, wall_radius, time)
        return lines, contacts

    def draw(self, positions, home_positions, base_color, sphere_radius, time):
        line_verts, contacts = self._build_vertices(positions, home_positions, sphere_radius, time)
        r, g, b = (float(c) for c in base_color)

        glPushAttrib(GL_ENABLE_BIT | GL_COLOR_BUFFER_BIT | GL_LINE_BIT | GL_LIGHTING_BIT
                     | GL_CURRENT_BIT | GL_DEPTH_BUFFER_BIT)
        glPushClientAttrib(GL_CLIENT_VERTEX_ARRAY_BIT)
        glDisable(GL_CULL_FACE)
        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE)  # Additive glow
        glDepthMask(GL_FALSE)

        glDisableClientState(GL_COLOR_ARRAY)
        glEnableClientState(GL_VERTEX_ARRAY)
        glVertexPointer(3, GL_FLOAT, 0, line_verts)

        # Pass 1: colored outer plasma glow matching the cube's Base color
        glLineWidth(2.6)
        glColor4f(r, g, b, 0.35)
        glDrawArrays(GL_LINES, 0, len(line_verts))

        # Pass 2: hot bright core tinted by the Base color
        glLineWidth(1.1)
        glColor4f(0.55 * r + 0.45, 0.55 * g + 0.45, 0.55 * b + 0.45, 0.78)
        glDrawArrays(GL_LINES, 0, len(line_verts))

        # Draw all contact flares in one batch with soft additive edges.
        glEnableClientState(GL_COLOR_ARRAY)
        glVertexPointer(3, GL_FLOAT, 0, contacts)
        glColorPointer(4, GL_FLOAT, 0, self.contact_colors)
        glDrawElements(GL_TRIANGLES, self.contact_indices.size, GL_UNSIGNED_INT, self.contact_indices)

        glPopClientAttrib()
        glPopAttrib()
