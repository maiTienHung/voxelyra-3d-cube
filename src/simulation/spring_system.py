import math
import numpy as np

class SpringSystem:

    def __init__ (self, positions, frequency = 4.0):
        # Store each cube's original position
        self.home = np.asarray(positions, dtype = np.float64).copy()

        if self.home.ndim != 2 or self.home.shape[1] != 3:
            raise ValueError("Positions must contain (x, y, z) coordinates")

        if len(self.home) == 0:
            raise ValueError("Positions cannot be empty")

        if frequency <= 0:
            raise ValueError("Frequency must be positive")

        # Create independent position and celocity arrays
        self.position = self.home.copy()
        self.velocity = np.zeros_like(self.home)

        self.frequency = float(frequency)

    def scatter(self, strength = 7.0):

        # Calculate an outward direction from the grid center

        direction = self.home - self.home.mean(axis=0)
        length = np.linalg.norm(direction, axis = 1, keepdims = True)

        # Avoid division by zero for the center cube
        direction = direction / np.maximum(length, 1e-8)
        direction[length[:, 0] < 1e-8] = (0.0, 1.0, 0.0)

        # Apply a one-time velocity impulse
        self.velocity += direction * strength


    def apply_hover(self, index, delta_time, radius = 5.0, strength = 22.0):
        """Apply a repulsive force around the hovered cube."""
        
        if index is None or not 0 <= index < len(self.position):
            return

        # Limit the time step after a long pause 
        dt = max(0.0, min(float(delta_time), 0.05))

        # Use the selected cube as the center of the effect
        center = self.position[index].copy()

        # Calculate directions and distances from the selected cube
        delta = self.position - center 
        distances = np.linalg.norm(delta, axis = 1)

        # Avoid division by zerp 
        directions = delta / np.maximum(distances[:, None], 1e-8)

        # Give the selected cube an outward direction

        outward = self.home[index] - self.home.mean(axis=0)
        length = np.linalg.norm(outward)

        if length > 1e-8:
            directions[index] = outward / length
        else: 
            directions[index] = (0.0, 1.0, 0.0)


        # Cube closet to the cursor receive a stronger force
        falloff = np.maximum(0.0, 1.0 - distances / radius)

        # Apply force using the elapsed tinme
        self.velocity += directions * (strength * falloff * dt)[:, None]





    def update(self, delta_time):
        # Limit the time step after a long pause
        dt = max(0.0, min(float(delta_time), 0.05))

        omega = self.frequency
        decay = math.exp(-omega * dt)

        # Calculate displacement from the original position 
        offset = self.position - self.home

        # Update a critically damped spring 
        b = self.velocity + omega * offset 

        self.position = self.home + (offset + b * dt) * decay
        self.velocity = (self.velocity - omega * b * dt) * decay

    def reset(self):
        # Restore all cubes to their original positions
        self.position = self.home.copy()
        self.velocity = np.zeros_like(self.home)
        