from PySide6.QtWidgets import QWidget, QVBoxLayout
import numpy as np
import pyqtgraph as pg
import pyqtgraph.opengl as gl

def _sphere(radius=2.6, color=(0.05, 0.49, 0.85, 1.0), rows=24, cols=24):
    md = gl.MeshData.sphere(rows, cols, radius=radius)
    return gl.GLMeshItem(meshdata=md, smooth=True, color=color, shader='shaded', drawEdges=False)

def _pyramid(scale=3.2, color=(0.12, 0.65, 0.28, 1.0)):
    v = np.array([[0, 0, 1], [-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], float) * scale
    f = np.array([[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1], [1, 2, 3], [1, 3, 4]])
    md = gl.MeshData(vertexes=v, faces=f)
    return gl.GLMeshItem(meshdata=md, smooth=False, color=color, shader='shaded')

class Tracker3D(QWidget):
    """Green pyramid = us; Blue sphere = target; Blue line = trail."""
    def __init__(self, parent=None, world_size=200.0, ring_radius=50.0):
        super().__init__(parent)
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

        self.target = _sphere()
        self.view.addItem(self.target)
        self._trail = []
        self.trail = gl.GLLinePlotItem(width=2.0, antialias=True, color=(0.2, 0.6, 1.0, 0.7))
        self.view.addItem(self.trail)

    def set_origin(self, x=0.0, y=0.0, z=0.0):
        self.us.resetTransform()
        self.us.translate(float(x), float(y), float(z))

    def set_ring_radius(self, r=50.0):
        self.view.removeItem(self.ring)
        self.ring = self._ring(r)
        self.view.addItem(self.ring)

    def update_target(self, x, y, z, add_to_trail=True, max_trail=1000):
        self.target.resetTransform()
        self.target.translate(float(x), float(y), float(z))
        if add_to_trail:
            self._trail.append([x, y, z])
            if len(self._trail) > max_trail:
                self._trail = self._trail[-max_trail:]
            self.trail.setData(pos=np.asarray(self._trail, float))

    def clear_trail(self):
        self._trail = []
        self.trail.setData(pos=np.zeros((0, 3)))

    def _ring(self, radius=50.0, z=0.02, color=(0.2, 0.6, 1.0, 0.08), segments=128):
        th = np.linspace(0, 2*np.pi, segments, endpoint=True)
        pts = np.c_[radius*np.cos(th), radius*np.sin(th), np.full_like(th, z)]
        return gl.GLLinePlotItem(pos=pts, mode='line_strip', width=1.5, color=color, antialias=True)
