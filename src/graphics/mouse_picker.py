from OpenGL import GL
from OpenGL.GLU import gluUnProject


def intersect_segment_box(start, direction, center, half_size):
    # """
    # Check whether the mouse ray intersects a cube's bounding box.

    # Returns the relative distance along the ray if an intersection
    # exists, or None if there is no intersection.
    # """

    t_min = 0.0 
    t_max = 1.0

    for axis in range(3):
        lower = center[axis] - half_size
        upper = center[axis] + half_size

        # Check whether the ray is nearly parallel to this axis
        if abs(direction[axis]) < 1e-10:

            if start[axis] < lower or start [axis] > upper:
                return None
            continue

        t1 = (lower - start[axis]) / direction[axis]
        t2 = (upper - start[axis]) / direction[axis]

        t_min = max(t_min, min(t1, t2))
        t_max = min(t_max, max(t1, t2))

        if t_min > t_max:
            return None

    return t_min


def pick_cube(mouse_pos, window_size, positions, cube_size):
    # """
    # Return the index of the cube closest to the camera
    # that is currently under the mouse cursor.

    # Return None if the cursor is not over any cube.
    # """

    width, height = window_size
    mouse_x, mouse_y = mouse_pos

    if width <= 0 or height <= 0:
        return None

    if not (0 <= mouse_x < width and 0 <= mouse_y < height):
        return None

    # Get the current OpenGL matrices and viewport

    model = GL.glGetDoublev(GL.GL_MODELVIEW_MATRIX)
    projection = GL.glGetDoublev(GL.GL_PROJECTION_MATRIX)
    viewport = GL.glGetIntegerv(GL.GL_VIEWPORT)

    if viewport[2] <= 0 or viewport[3] <= 0:
        return None

    # Convert Pygame mouse coordinates to OpenGL viewport coordinates
    win_x = viewport[0] + mouse_x * viewport[2] / width
    win_y = viewport[1] + (height - 1 - mouse_y) * viewport[3] / height

    # Create two points on the mouse ray: near and far 
    near = gluUnProject(
        win_x, win_y, 0.0, model, projection, viewport)


    far = gluUnProject(
        win_x, win_y, 1.0, model, projection, viewport)


    direction = tuple(far[i] - near[i] for i in range(3))

    closest_index = None
    closest_t = float("inf")

    # Check the ray against each cube

    for index, center in enumerate(positions):
        t = intersect_segment_box(
            near, direction, center, cube_size / 2.0)

        # Keep the closest cube interected by the ray
        if t is not None and t < closest_t: 
            closest_t = t
            closest_index = index 

    return closest_index


def draw_selection(center, cube_size):
    """Draw a cyan outline around the selected cube."""

    # Make the outline slightly larger than the pick_cube
    h = cube_size * 0.515

    vertices = [
        (-h, -h, -h),
        ( h, -h, -h),
        ( h,  h, -h),
        (-h,  h, -h),
        (-h, -h,  h),
        ( h, -h,  h),
        ( h,  h,  h),
        (-h,  h,  h),
        ]

    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7),
        ]

    # Save the current color, enabled features, and line settings
    GL.glPushAttrib(
        GL.GL_CURRENT_BIT | GL.GL_ENABLE_BIT | GL.GL_LINE_BIT)

    GL.glDisable(GL.GL_LIGHTING)
    GL.glColor3f(0.0, 0.85, 1.0)
    GL.glLineWidth(3.0)

    GL.glPushMatrix()
    GL.glTranslatef(*center)

    GL.glBegin(GL.GL_LINES)

    for start, end in edges:
        GL.glVertex3f(*vertices[start])
        GL.glVertex3f(*vertices[end])

    GL.glEnd()
    GL.glPopMatrix()

    # Restore the previous OpenGL state 
    GL.glPopAttrib()


