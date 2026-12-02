import math
import numpy as np


def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

class SpringSystem:



    def __init__ (self, positions, frequency = 10):
        # Store each cube's original position
        self.home = np.asarray(positions, dtype = np.float64).copy()

        if self.home.ndim != 2 or self.home.shape[1] != 3:
            raise ValueError("Positions must contain (x, y, z) coordinates")

        if len(self.home) == 0:
            raise ValueError("Positions cannot be empty")

        if frequency <= 0:
            raise ValueError("Frequency must be positive")

        # Create independent position and velocity arrays
        self.position = self.home.copy()
        self.velocity = np.zeros_like(self.home)
        self.influence = np.zeros(len(self.home), dtype = np.float64) 
        self.target = self.home.copy()  # Target positions for spring dynamics  

        self.frequency = float(frequency)
        self.grid_center = self.home.mean(axis=0)  # Center of the grid for outward forces


    def scatter(self, strength = 7.0):

        # Calculate an outward direction from the grid center

        direction = self.home - self.grid_center
        length = np.linalg.norm(direction, axis = 1, keepdims = True)

        # Avoid division by zero for the center cube
        direction = direction / np.maximum(length, 1e-8)
        direction[length[:, 0] < 1e-8] = (0.0, 1.0, 0.0)

        # Apply a one-time velocity impulse
        self.velocity += direction * strength


    def apply_mouse_field(self, ray_origin, ray_direction, radius = 2.6, displacement = 3, intensity = 1.1):

        """ Create 3D cursor repulsion force field"""
        if ray_origin is None or ray_direction is None:
            self.target = self.home.copy()
            return

        origin = np.asarray(ray_origin, dtype = np.float64)
        direction = np.asarray(ray_direction, dtype = np.float64)

        # Chiếu từng cube (vị trí home) lên tia chuột để lấy vector đẩy vuông góc với tia nhìn
        to_home = self.home - origin
        proj = np.dot(to_home, direction)[:, None]
        closest_on_ray = origin + proj * direction

        perp = self.home - closest_on_ray
        distances = np.linalg.norm(perp, axis=1)
        perp_dir = perp / np.maximum(distances[:, None], 1e-8)

        # Nếu cube nằm trùng tâm tia chuột, đẩy sang ngang (vuông góc với tia)
        zero_mask = distances < 1e-6
        if np.any(zero_mask):
            fallback = np.cross(direction, np.array([0.0, 1.0, 0.0]))
            if np.linalg.norm(fallback) < 1e-6:
                fallback = np.cross(direction, np.array([1.0, 0.0, 0.0]))
            fallback /= np.linalg.norm(fallback)
            perp_dir[zero_mask] = fallback

        # Pha thêm hướng tỏa ra từ tâm khối để các lớp tạo thành vỏ cầu tròn đều
        outward = self.home - self.grid_center
        out_len = np.linalg.norm(outward, axis=1, keepdims=True)
        outward_dir = outward / np.maximum(out_len, 1e-8)

        push_dir = perp_dir * 0.72 + outward_dir * 0.28
        push_len = np.linalg.norm(push_dir, axis=1, keepdims=True)
        push_dir = push_dir / np.maximum(push_len, 1e-8)

        falloff = smoothstep(radius, 0.0, distances)
        factor = falloff * intensity
        self.target = self.home + push_dir * (displacement * factor)[:, None]




    def update(self, delta_time):
        # Limit the time step after a long pause
        dt = max(0.0, min(float(delta_time), 0.05))

        omega = self.frequency
        decay = math.exp(-omega * dt)

        # Calculate displacement from the original position 
        offset = self.position - self.target        

        # Update a critically damped spring 
        b = self.velocity + omega * offset 

        self.position = self.target + (offset + b * dt) * decay
        self.velocity = (self.velocity - omega * b * dt) * decay


        # Tính mức độ lệch thực tế để tô màu (0.0 = xám, 1.0 = xanh ngọc sáng)
        disp = np.linalg.norm(self.position - self.home, axis=1)
        self.influence = np.clip(disp / 3.8, 0.0, 1.0)

    def get_colors(self):
        """Trả về mảng màu RGB (N, 3) chuyển từ xám -> xanh dương -> xanh ngọc sáng."""
        base = np.array([0.55, 0.62, 0.70])       # Xám xanh dịu
        mid = np.array([0.25, 0.65, 0.96])        # Xanh dương
        peak = np.array([0.62, 0.97, 1.00])       # Xanh ngọc phát sáng ở đỉnh

        t = self.influence[:, None]
        colors = np.where(
            t < 0.5,
            base + (mid - base) * (t * 2.0),
            mid + (peak - mid) * ((t - 0.5) * 2.0),
        )
        return colors


    def reset(self):
        # Restore all cubes to their original positions
        self.position = self.home.copy()
        self.target = self.home.copy()
        self.velocity = np.zeros_like(self.home)
        self.influence = np.zeros(len(self.home), dtype=np.float64)

