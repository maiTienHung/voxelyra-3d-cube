import math


class CubeRotation:
    def __init__(self):
        self.sensitive = 0.35
        self.friction = 3.5
        self.reset()

    def reset(self):

        self.yaw = 40.0
        self.pitch = 20.0


        # Van toc xoay theo hai truc
        self.velocity_x = 0.0
        self.velocity_y = 0.0

        self.pending_dx = 0.0
        self.pending_dy = 0.0

        self.dragging = False

    def begin_drag(self):
        self.dragging = True

        # Ngừng quán tính cũ 
        
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        self.pending_dx = 0.0
        self.pending_dy = 0.0 

    def drag(self, dx, dy):
        self.pending_dx += dx
        self.pending_dy += dy

    def end_drag(self):
        self.dragging = False

    def update(self, delta_time):

        delta_time = max(0.0, min(delta_time,0.05))

        angle_x = self.pending_dy * self.sensitive
        angle_y = self.pending_dx * self.sensitive

        self.pending_dx = 0.0
        self.pending_dy = 0.0

        if angle_x != 0 or angle_y !=0 :
            # Xoay theo chuyển động chuột
            self.pitch += angle_x
            self.yaw += angle_y

            # Uoc luong van toc de tiep tuc xoay sau khi tha chuot

            interval = max(delta_time, 1/240)
            self.velocity_x = max(-720, min(720, angle_x / interval))            
            self.velocity_y = max(-720, min(720, angle_y / interval))

        elif not self.dragging:
            # Tiep tuc xoay roi giam dan van toc
            decay = math.exp(-self.friction * delta_time)
            elapsed = (1 - decay) / self.friction

            self.pitch += self.velocity_x * elapsed            
            self.yaw += self.velocity_y * elapsed

            self.velocity_x *= decay            
            self.velocity_y *= decay

        else: 
            # Khi giu chuot yen, van toc giam de tranh vang khi tha
            decay = math.exp(-8.0 * delta_time)
            self.velocity_x *= decay
            self.velocity_y *= decay 

        self.pitch %= 360        
        self.yaw %= 360