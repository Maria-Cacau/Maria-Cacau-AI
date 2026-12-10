"""Capture helpers for evidence images of Qt widgets, rendered offscreen.

Import it from the throwaway script that builds the widgets of one PR:

    import sys; sys.path.insert(0, "<this folder>")
    from evidence_capture import app, capture, capture_gif, max_difference

Run the script from the app worktree with the app's venv:

    QT_FONT_DPI=72 QT_QPA_PLATFORM=offscreen PYTHONPATH=. <venv>/bin/python render.py
"""
from PyQt6.QtCore import QEventLoop, QTimer
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QApplication

SCALE = 2  # retina: images stay sharp in Notion


_APP = None


def app() -> QApplication:
    # Kept at module level: a QApplication nobody references is collected and widgets then crash.
    global _APP
    _APP = QApplication.instance() or _APP or QApplication([])
    return _APP


def _grab(widget) -> QPixmap:
    pixmap = QPixmap(widget.size() * SCALE)
    pixmap.setDevicePixelRatio(SCALE)
    widget.render(pixmap)
    return pixmap


def capture(widget, path: str) -> str:
    """Saves one 2x PNG of `widget` (laid out and shown offscreen first)."""
    widget.adjustSize()
    widget.show()
    app().processEvents()
    _grab(widget).save(path)
    return path


def capture_gif(widget, path: str, seconds: float = 2.0, frame_ms: int = 40) -> str:
    """Records `widget` running its real event loop (animations, blinking) into a looping GIF."""
    from PIL import Image
    from PyQt6.QtCore import QBuffer, QIODevice

    widget.adjustSize()
    widget.show()
    frames = []

    def take():
        buffer = QBuffer()
        buffer.open(QIODevice.OpenModeFlag.ReadWrite)
        _grab(widget).save(buffer, "PNG")
        from io import BytesIO

        frames.append(Image.open(BytesIO(bytes(buffer.data()))).convert("RGB"))

    timer = QTimer()
    timer.timeout.connect(take)
    timer.start(frame_ms)
    loop = QEventLoop()
    QTimer.singleShot(int(seconds * 1000), loop.quit)
    loop.exec()
    timer.stop()
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=frame_ms, loop=0)
    return path


def max_difference(before: str, after: str) -> int:
    """Largest per-channel pixel difference between two images; 0 means identical."""
    from PIL import Image, ImageChops

    a, b = Image.open(before).convert("RGBA"), Image.open(after).convert("RGBA")
    if a.size != b.size:
        return 255
    extrema = ImageChops.difference(a, b).getextrema()
    return max(high for _, high in extrema)
