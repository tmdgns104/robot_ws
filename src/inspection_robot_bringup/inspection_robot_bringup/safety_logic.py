def safe_command(linear_x, angular_z, blocked, scan_fresh=True):
    """Return a command with unsafe forward motion suppressed."""
    if linear_x > 0.0 and (blocked or not scan_fresh):
        linear_x = 0.0
    return linear_x, angular_z
