import numpy as np
from OpenGL.GL import *


class GlassSphere:
    """Translucent glass sphere with Fresnel rim and specular highlight."""

    def __init__(self, radius=6.2, stacks=36, slices=48):
        self.radius = float(radius)
        self.vertices, self.normals, self.indices = self._build_sphere(stacks, slices)

    @staticmethod
    def _build_sphere(stacks, slices):
        phi = np.linspace(0.0, np.pi, stacks + 1)
        theta = np.linspace(0.0, 2.0 * np.pi, slices + 1)
        phi_grid, theta_grid = np.meshgrid(phi, theta, indexing="ij")

        nx = np.sin(phi_grid) * np.cos(theta_grid)
        ny = np.cos(phi_grid)
        nz = np.sin(phi_grid) * np.sin(theta_grid)

        normals = np.stack([nx, ny, nz], axis=-1).reshape(-1, 3).astype(np.float32)
        indices = []
        stride = slices + 1
        for i in range(stacks):
            for j in range(slices):
                a = i * stride + j
                b = a + stride
                indices.append((a, b, b + 1, a + 1))
        return normals, normals, np.asarray(indices, dtype=np.int32)

    def draw(self, opacity=1.0, tint=(0.72, 0.88, 1.0)):
        if opacity <= 0.01:
            return

        mv = np.asarray(glGetDoublev(GL_MODELVIEW_MATRIX), dtype=np.float64)
        n_eye_z = (self.normals @ mv[:3, :3])[:, 2]
        ndotv = np.clip(np.abs(n_eye_z), 0.0, 1.0)
        fresnel = (1.0 - ndotv) ** 2.6

        # Clear center (0.04), glowing glass rim (0.46)
        alphas = (0.04 + 0.42 * fresnel) * opacity
        verts = self.vertices * self.radius

        glPushAttrib(GL_ENABLE_BIT | GL_COLOR_BUFFER_BIT | GL_POLYGON_BIT | GL_LIGHTING_BIT)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDepthMask(GL_FALSE)
        glEnable(GL_CULL_FACE)

        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (1.0, 1.0, 1.0, 1.0))
        glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 96.0)

        glEnableClientState(GL_VERTEX_ARRAY)
        glEnableClientState(GL_NORMAL_ARRAY)
        glEnableClientState(GL_COLOR_ARRAY)

        colors = np.empty((len(verts), 4), dtype=np.float32)
        colors[:, :3] = tint

        glVertexPointer(3, GL_FLOAT, 0, verts)
        glNormalPointer(GL_FLOAT, 0, self.normals)

        # Back faces first, then front faces
        colors[:, 3] = alphas * 0.4
        glColorPointer(4, GL_FLOAT, 0, colors)
        glCullFace(GL_FRONT)
        glDrawElements(GL_QUADS, self.indices.size, GL_UNSIGNED_INT, self.indices)

        colors[:, 3] = alphas
        glColorPointer(4, GL_FLOAT, 0, colors)
        glCullFace(GL_BACK)
        glDrawElements(GL_QUADS, self.indices.size, GL_UNSIGNED_INT, self.indices)

        glDisableClientState(GL_COLOR_ARRAY)
        glDisableClientState(GL_NORMAL_ARRAY)
        glDisableClientState(GL_VERTEX_ARRAY)

        glDepthMask(True)
        glPopAttrib()