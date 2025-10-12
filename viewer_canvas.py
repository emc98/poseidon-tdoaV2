# viewer_canvas.py
from PySide6.QtWidgets import QWidget, QVBoxLayout
import pyqtgraph.opengl as gl
import numpy as np

class ViewerCanvas(QWidget):
    """
    A 3D OpenGL canvas using PyQtGraph (gl module) to visualize a 
    spherical coordinate space and track the calculated target position.
    """
    def __init__(self):
        super().__init__()

        # --- Main layout for the Viewer Canvas ---
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # --- OpenGL 3D View Widget ---
        self.gl_widget = gl.GLViewWidget(parent=self)
        self.gl_widget.setBackgroundColor((1.0, 1.0, 1.0, 1.0))  # White background

        # > Improved camera angle: look down toward negative Z (depth)
        self.gl_widget.setCameraPosition(distance=25, elevation=70, azimuth=45)

        # --- Grid Floor (represents water surface) ---
        grid = gl.GLGridItem()
        grid.setColor((0.0, 0.0, 0.0, 1.0))  # Black grid lines
        grid.translate(0, 0, -5)  # > Move grid down to see targets below z=0
        self.gl_widget.addItem(grid)

        # --- Reference Sphere (Boundary or detection area) ---
        md_sphere = gl.MeshData.sphere(rows=20, cols=40, radius=10)
        sphere = gl.GLMeshItem(
            meshdata=md_sphere,
            smooth=False,
            computeNormals=False,
            shader='shaded',
            color=(1.0, 1.0, 1.0, 0.05),  # Slight transparency
            drawFaces=True,
            drawEdges=True,
            edgeColor=(0.0, 0.0, 0.0, 0.5)
        )
        self.gl_widget.addItem(sphere)

        # --- Cartesian Axes ---
        axis_len = 15
        self.gl_widget.addItem(gl.GLLinePlotItem(pos=np.array([[0, 0, 0], [axis_len, 0, 0]]), color=(1, 0, 0, 1), width=4))  # X (Red)
        self.gl_widget.addItem(gl.GLLinePlotItem(pos=np.array([[0, 0, 0], [0, axis_len, 0]]), color=(0, 1, 0, 1), width=4))  # Y (Green)
        self.gl_widget.addItem(gl.GLLinePlotItem(pos=np.array([[0, 0, 0], [0, 0, axis_len]]), color=(0, 0, 1, 1), width=4))  # Z (Blue)

        # --- Target Marker (Tracked Object) ---
        self.tracked_point_md = gl.MeshData.cylinder(rows=16, cols=32, radius=[0.0, 0.6], length=2.0)
        self.tracked_point = gl.GLMeshItem(
            meshdata=self.tracked_point_md,
            smooth=True,
            color=(0.4, 0.7, 1.0, 0.9),  # light color vlue
            drawFaces=True,
            drawEdges=False
        )
        self.tracked_point.setGLOptions('additive')  # > Make the target glow
        self.gl_widget.addItem(self.tracked_point)

        # Start at origin
        self.tracked_point.translate(0, 0, 0)

        layout.addWidget(self.gl_widget)
        self.setLayout(layout)

    def update_data(self, x, y, z):
        """
        Receives Cartesian coordinates (x, y, z) and updates the 3D point's position.
        """
        # Reset transformation before updating position
        self.tracked_point.resetTransform()

        # Translate to new position
        self.tracked_point.translate(x, y, z)

        # Optional: debug log (uncomment if needed)
        # print(f"Updating target position: ({x:.2f}, {y:.2f}, {z:.2f})")

        # Redraw
        self.gl_widget.update()
