from inspection_robot_bringup.safety_logic import safe_command


def test_forward_allowed_when_clear():
    assert safe_command(0.5, 0.2, False) == (0.5, 0.2)


def test_forward_blocked_but_turning_preserved():
    assert safe_command(0.5, 0.2, True) == (0.0, 0.2)


def test_reverse_allowed_when_blocked():
    assert safe_command(-0.3, 0.0, True) == (-0.3, 0.0)


def test_stale_scan_blocks_forward():
    assert safe_command(0.5, 0.0, False, False) == (0.0, 0.0)
