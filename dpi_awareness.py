"""Make the process DPI-aware on Windows so the projector image is not blurred.

With display scaling above 100% (Dell G7 laptops default to 150%), Windows treats a DPI-unaware app as if the
screen were smaller (1280x720 instead of 1920x1080 at 150%) and stretches its bitmap to fit, which blurs text and
edges. Call make_dpi_aware() before the first pygame or OpenCV window is created.
"""

import sys


def make_dpi_aware():
    if sys.platform != "win32":
        return
    import ctypes

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # per-monitor aware (Windows 8.1+)
    except (AttributeError, OSError):
        try:
            ctypes.windll.user32.SetProcessDPIAware()  # system aware (older Windows)
        except (AttributeError, OSError):
            pass
