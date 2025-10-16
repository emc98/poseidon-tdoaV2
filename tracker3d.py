from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
import numpy as np
import pyqtgraph as pg
import pyqtgraph.opengl as gl

def _sphere(radius=1.6, color=(0.05, 0.49, 0.85, 1.0), rows=24, cols=24):
    md = gl.MeshData.sphere(rows, cols, radius=radius)
    return gl.GLMeshItem(meshdata=md, smooth=True, color=color, shader='shaded', drawEdges=False)

def _pyramid(scale=3.2, color=(0.00, 0.90, 0.35, 1.0)):
    v = np.array([[0, 0, 1], [-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], float) * scale
    f = np.array([[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1], [1, 2, 3], [1, 3, 4]])
    md = gl.MeshData(vertexes=v, faces=f)
    return gl.GLMeshItem(meshdata=md, smooth=False, color=color, shader='shaded')

class Tracker3D(QWidget):
    """Green pyramid = us; Multi-target support with trails and HUD."""
    def __init__(self, parent=None, world_size=200.0, ring_radius=50.0):
        super().__init__(parent)
        self.world_size = world_size
        self.view = gl.GLViewWidget()
        self.view.setBackgroundColor((20, 20, 20))
        self.view.opts.update(distance=world_size*1.25, elevation=25, azimuth=40)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.view)

        grid = gl.GLGridItem()
        grid.setSize(world_size, world_size)
        grid.setSpacing(world_size/20, world_size/20)
        grid.setDepthValue(1)
        self.view.addItem(grid)
        self.axes = gl.GLAxisItem(size=pg.Vector(30, 30, 30))
        self.view.addItem(self.axes)

        self.us = _pyramid()
        self.view.addItem(self.us)
        self.ring = self._ring(ring_radius)
        self.view.addItem(self.ring)

        # Multi-target support
        self._targets = []
        
        # HUD overlay for coordinates (meters)
        self.hud = QLabel(self.view)
        self.hud.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.hud.move(12, 12)
        self.hud.setStyleSheet("""
        QLabel {
            background: rgba(0,0,0,140);
            color: #e8f1ff;
            padding: 6px 8px;
            border-radius: 6px;
            font-family: Menlo, Consolas, monospace;
            font-size: 12px;
        }
        """)
        self.hud.setText("x=0.00 m  y=0.00 m  z=0.00 m")
        self.hud.adjustSize()
        self.hud.raise_()

    def set_origin(self, x=0.0, y=0.0, z=0.0):
        self.us.resetTransform()
        self.us.translate(float(x), float(y), float(z))

    def set_ring_radius(self, r=50.0):
        self.view.removeItem(self.ring)
        self.ring = self._ring(r)
        self.view.addItem(self.ring)

    def add_target(self, color=(0.05, 0.49, 0.85, 1.0), radius=1.6):
        """Add a new target and return its ID."""
        mesh = _sphere(radius=radius, color=color)
        trail = gl.GLLinePlotItem(width=2.0, antialias=True, color=(*color[:3], 0.7))
        self.view.addItem(mesh)
        self.view.addItem(trail)
        self._targets.append({
            "mesh": mesh,
            "trail": trail,
            "path": [],
            "color": color,
            "pos": (0.0, 0.0, 0.0)
        })
        return len(self._targets) - 1

    def update_target_i(self, i, x, y, z, add_to_trail=True, max_trail=1000):
        """Update target i with new position."""
        if i >= len(self._targets):
            return
        t = self._targets[i]
        t["mesh"].resetTransform()
        t["mesh"].translate(float(x), float(y), float(z))
        if add_to_trail:
            t["path"].append([x, y, z])
            if len(t["path"]) > max_trail:
                t["path"] = t["path"][-max_trail:]
            t["trail"].setData(pos=np.asarray(t["path"], float))
        t["pos"] = (x, y, z)
        
        # Update HUD for first target
        if i == 0:
            self.hud.setText(f"x={x:.2f} m  y={y:.2f} m  z={z:.2f} m")
            self.hud.adjustSize()

    def clear_all_trails(self):
        """Clear all target trails."""
        for t in self._targets:
            t["path"] = []
            t["trail"].setData(pos=np.zeros((0, 3)))

    def zoom(self, factor=0.9):
        """Zoom in (factor<1) or out (factor>1)."""
        d = self.view.opts['distance']
        self.view.opts['distance'] = max(5.0, d * factor)

    def reset_view(self, distance=None, elev=25, az=40):
        """Reset camera to default view."""
        if distance is None:
            distance = self.world_size * 1.25
        self.view.opts.update(distance=distance, elevation=elev, azimuth=az)

    def fit_to_content(self, margin=20):
        """Fit camera to show all targets."""
        items = []
        for t in self._targets:
            if t["path"]:
                items.extend(t["path"])
        extent = 100
        if items:
            arr = np.array(items, float)
            r = np.linalg.norm(arr[:, :2], axis=1).max(initial=1.0) + margin
            extent = max(50, r * 2)
        self.view.opts.update(distance=extent)

    def _ring(self, radius=50.0, z=0.02, color=(0.2, 0.6, 1.0, 0.08), segments=128):
        th = np.linspace(0, 2*np.pi, segments, endpoint=True)
        pts = np.c_[radius*np.cos(th), radius*np.sin(th), np.full_like(th, z)]
        return gl.GLLinePlotItem(pos=pts, mode='line_strip', width=1.5, color=color, antialias=True)
