"""VISCA protocol command builder for PTZ cameras (e.g. Sony SRG-120GH).

All commands target camera address 1 (first byte 0x81).
Commands end with 0xFF terminator.
"""


def _cmd(*args: int) -> bytes:
    return bytes(args)


# ── Pan / Tilt ────────────────────────────────────────────────────────────────

_PAN_DIR  = {'left': 0x01, 'right': 0x02, 'up': 0x03, 'down': 0x03, 'stop': 0x03}
_TILT_DIR = {'up': 0x01, 'down': 0x02, 'left': 0x03, 'right': 0x03, 'stop': 0x03}


def pan_tilt(direction: str, pan_speed: int = 0x10, tilt_speed: int = 0x10) -> bytes:
    """Pan/tilt drive command.

    direction:  'up' | 'down' | 'left' | 'right' | 'stop'
    pan_speed:  1–24  (0x01–0x18)
    tilt_speed: 1–23  (0x01–0x17)
    """
    d = direction.lower()
    if d == 'stop':
        pan_speed = tilt_speed = 0x00
    return _cmd(0x81, 0x01, 0x06, 0x01,
                pan_speed, tilt_speed,
                _PAN_DIR[d], _TILT_DIR[d],
                0xFF)


def home() -> bytes:
    """Return camera to home position."""
    return _cmd(0x81, 0x01, 0x06, 0x04, 0xFF)


# ── Zoom ──────────────────────────────────────────────────────────────────────

def zoom(direction: str, speed: int = 5) -> bytes:
    """Zoom command.

    direction: 'in' | 'out' | 'stop'
    speed:     0–7
    """
    d = direction.lower()
    speed = max(0, min(7, speed))
    if d == 'in':
        return _cmd(0x81, 0x01, 0x04, 0x07, 0x20 | speed, 0xFF)
    if d == 'out':
        return _cmd(0x81, 0x01, 0x04, 0x07, 0x30 | speed, 0xFF)
    return _cmd(0x81, 0x01, 0x04, 0x07, 0x00, 0xFF)  # stop


# ── Memory presets ────────────────────────────────────────────────────────────

def preset_recall(index: int) -> bytes:
    """Recall a stored preset position (index 0–5)."""
    return _cmd(0x81, 0x01, 0x04, 0x3F, 0x02, index & 0x0F, 0xFF)


def preset_save(index: int) -> bytes:
    """Save current camera position to a preset slot (index 0–5)."""
    return _cmd(0x81, 0x01, 0x04, 0x3F, 0x01, index & 0x0F, 0xFF)
