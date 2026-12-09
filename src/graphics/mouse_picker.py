import numpy as np
import math
from OpenGL import GL
from OpenGL.GLU import gluUnProject


def intersect_ray_box(origin, direction, box_min, box_max):
    """Kiểm tra tia (origin + t * direction) cắt hộp AABB, trả về t gần nhất >= 0."""
    t_min = 0.0
    t_max = float("inf")

    for axis in range(3):
        if abs(direction[axis]) < 1e-10:
            if origin[axis] < box_min[axis] or origin[axis] > box_max[axis]:
                return None
            continue

        inv_d = 1.0 / direction[axis]
        t1 = (box_min[axis] - origin[axis]) * inv_d
        t2 = (box_max[axis] - origin[axis]) * inv_d

        t_min = max(t_min, min(t1, t2))
        t_max = min(t_max, max(t1, t2))

        if t_min > t_max:
            return None

    return t_min

def pick_visible_point(mouse_pos, window_size):
    width, height = window_size
    mx, my = mouse_pos

    if not (0 <= mx < width and 0 <= my < height):
        return None

    viewport = GL.glGetIntegerv(GL.GL_VIEWPORT)
    vx, vy, vw, vh = map(int, viewport)
    if vw <= 0 or vh <= 0:
        return None

    # Pygame measures Y from the top. OpenGL measures Y from the bottom.
    x = vx + int(mx * vw / width)
    y = vy + vh - 1 - int(my * vh / height)

    # Read the depth of the visible surface under the cursor.
    depth = np.empty(1, dtype=np.float32)
    GL.glReadPixels(x, y, 1, 1, GL.GL_DEPTH_COMPONENT, GL.GL_FLOAT, depth)
    if depth[0] >= 1.0:
        return None

    model = GL.glGetDoublev(GL.GL_MODELVIEW_MATRIX)
    projection = GL.glGetDoublev(GL.GL_PROJECTION_MATRIX)

    return np.array(gluUnProject(
        x + 0.5, y + 0.5, float(depth[0]),
        model, projection, viewport,
    ))


def get_mouse_ray(mouse_pos, window_size):
    """Chuyển tọa độ chuột 2D thành tia 3D (origin, unit_direction)."""
    width, height = window_size
    mouse_x, mouse_y = mouse_pos

    if width <= 0 or height <= 0:
        return None, None
    if not (0 <= mouse_x < width and 0 <= mouse_y < height):
        return None, None

    model = GL.glGetDoublev(GL.GL_MODELVIEW_MATRIX)
    projection = GL.glGetDoublev(GL.GL_PROJECTION_MATRIX)
    viewport = GL.glGetIntegerv(GL.GL_VIEWPORT)

    if viewport[2] <= 0 or viewport[3] <= 0:
        return None, None

    win_x = viewport[0] + mouse_x * viewport[2] / width
    win_y = viewport[1] + (height - 1 - mouse_y) * viewport[3] / height

    near = np.array(gluUnProject(win_x, win_y, 0.0, model, projection, viewport), dtype=np.float64)
    far = np.array(gluUnProject(win_x, win_y, 1.0, model, projection, viewport), dtype=np.float64)

    vec = far - near
    norm = np.linalg.norm(vec)
    if norm < 1e-10:
        return None, None

    return near, vec / norm


def get_mouse_interaction_point(mouse_pos, window_size, positions, cube_size, padding=1.2):
    """
    Trả về tọa độ 3D liên tục để đẩy các cube xung quanh chuột:
    - Nếu chuột trỏ trúng một cube: lấy điểm chạm trên bề mặt cube đó.
    - Nếu chuột lướt qua khe hở giữa các cube: lấy điểm gần nhất trên tia trong vùng bao quanh khối.
    - Nếu chuột ở hẳn bên ngoài khối: trả về None để các cube hồi về vị trí gốc.
    """
    origin, direction = get_mouse_ray(mouse_pos, window_size)
    if origin is None:
        return None

    positions = np.asarray(positions, dtype=np.float64)
    half = cube_size * 0.5

    # 1. Tìm cube gần camera nhất bị tia cắt trực tiếp
    closest_t = float("inf")
    for center in positions:
        t = intersect_ray_box(origin, direction, center - half, center + half)
        if t is not None and t < closest_t:
            closest_t = t

    if closest_t < float("inf"):
        return origin + direction * closest_t

    # 2. Nếu tia lọt qua khe giữa các cube, kiểm tra với vùng bao (bounding sphere) của cả cụm
    grid_center = positions.mean(axis=0)
    grid_radius = np.max(np.linalg.norm(positions - grid_center, axis=1)) + half + padding

    # Chiếu tâm cụm lên tia để tìm điểm gần nhất
    to_center = grid_center - origin
    t_proj = float(np.dot(to_center, direction))
    if t_proj < 0.0:
        return None

    closest_point = origin + direction * t_proj
    dist_to_center = np.linalg.norm(closest_point - grid_center)

    if dist_to_center <= grid_radius:
        # Đẩy điểm tương tác lùi nhẹ về phía camera để tạo lực đẩy từ bề mặt ngoài vào trong
        surface_offset = math.sqrt(max(0.0, grid_radius**2 - dist_to_center**2)) * 0.55
        return closest_point - direction * surface_offset

    return None


def get_mouse_interaction_ray(mouse_pos, window_size, positions, cube_size, padding=1.5):
    """Trả về tia 3D (origin, direction) nếu chuột nằm trong vùng bao quanh khối, ngược lại trả về (None, None)."""
    origin, direction = get_mouse_ray(mouse_pos, window_size)
    if origin is None:
        return None, None

    positions = np.asarray(positions, dtype=np.float64)
    grid_center = positions.mean(axis=0)
    grid_radius = np.max(np.linalg.norm(positions - grid_center, axis=1)) + cube_size * 0.5 + padding

    to_center = grid_center - origin
    t_proj = float(np.dot(to_center, direction))
    if t_proj < 0.0:
        return None, None

    closest_point = origin + direction * t_proj
    if np.linalg.norm(closest_point - grid_center) <= grid_radius:
        return origin, direction

    return None, None