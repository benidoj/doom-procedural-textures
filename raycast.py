import math


def cast_ray(px, py, ray_angle, grid, map_w, map_h, ray_dir_x=None, ray_dir_y=None):
    # Ray direction
    if ray_dir_x is None or ray_dir_y is None:
        ray_dir_x = math.cos(ray_angle)
        ray_dir_y = math.sin(ray_angle)

    map_x = int(px)
    map_y = int(py)

    # Length of ray from one x/y side to next x/y side
    delta_dist_x = abs(1.0 / ray_dir_x) if ray_dir_x != 0 else float('inf')
    delta_dist_y = abs(1.0 / ray_dir_y) if ray_dir_y != 0 else float('inf')

    # Step direction and initial side distances
    if ray_dir_x < 0:
        step_x = -1
        side_dist_x = (px - map_x) * delta_dist_x
    else:
        step_x = 1
        side_dist_x = (map_x + 1.0 - px) * delta_dist_x

    if ray_dir_y < 0:
        step_y = -1
        side_dist_y = (py - map_y) * delta_dist_y
    else:
        step_y = 1
        side_dist_y = (map_y + 1.0 - py) * delta_dist_y

    hit = False
    side = 0
    wall_type = -1
    max_steps = 1000  # Prevent infinite loops
    steps = 0

    while not hit and steps < max_steps:
        steps += 1
        if side_dist_x < side_dist_y:
            side_dist_x += delta_dist_x
            map_x += step_x
            side = 0
        else:
            side_dist_y += delta_dist_y
            map_y += step_y
            side = 1
        if map_x < 0 or map_x >= map_w or map_y < 0 or map_y >= map_h:
            return float('inf'), side, wall_type, None, None
        if grid[map_y][map_x] > 0:
            hit = True
            v = grid[map_y][map_x]
            if v <= 6:
                wall_type = v - 1
            else:
                wall_type = 0

    if side == 0:
        perp_wall_dist = (map_x - px + (1 - step_x) / 2) / ray_dir_x
    else:
        perp_wall_dist = (map_y - py + (1 - step_y) / 2) / ray_dir_y

    if perp_wall_dist <= 0:
        perp_wall_dist = 0.0001

    # Hit point in world coords
    if side == 0:
        hit_x = map_x
        hit_y = py + perp_wall_dist * ray_dir_y
    else:
        hit_x = px + perp_wall_dist * ray_dir_x
        hit_y = map_y

    return perp_wall_dist, side, wall_type, hit_x, hit_y
