import numpy as np
import pyqtgraph as pg
import triangle
from PyQt5.QtCore import QPointF
from PyQt5.QtGui import QPolygonF
from PyQt5.QtWidgets import QGraphicsPolygonItem


class MeshTriangulate:

    def __init__(self, plot_widget, rectangles, lines):
        self.plot_widget = plot_widget
        self.rectangles = rectangles
        self.lines = lines
        self.items = []

    def collect_geometry(self):
        # Collect points and segments. Keep each point once, because duplicates crash the triangle library
        point_index = {}
        segments = set()

        def index(x, y):
            return point_index.setdefault((x, y), len(point_index))

        def add_segment(start, end):
            a, b = index(*start), index(*end)
            if a != b:
                segments.add((min(a, b), max(a, b)))

        for rect in self.rectangles:
            left, bottom = rect['x'], rect['y']
            right, top = left + rect['width'], bottom + rect['height']
            corners = [(left, bottom), (right, bottom), (right, top), (left, top)]
            for i in range(4):
                add_segment(corners[i], corners[(i + 1) % 4])

        for line in self.lines:
            add_segment((line['start_x'], line['start_y']), (line['end_x'], line['end_y']))

        return list(point_index), sorted(segments)

    def triangulate_items(self, area):
        points, segments = self.collect_geometry()
        if len(points) < 3:
            return None

        # Triangulate. p: keep the segments, j: drop unused points, a: largest area
        mesh = triangle.triangulate({'vertices': np.array(points), 'segments': np.array(segments)}, f'pja{area:.6f}')

        # No triangles are created if no shape is closed
        if 'triangles' not in mesh:
            return None

        # vertices_w_m stores the material of each vertex
        mesh['vertices_w_m'] = [{'vertex': vertex, 'material': None} for vertex in mesh['vertices']]

        # Draw the mesh on the canvas
        pen = pg.mkPen(color='y', width=1)
        for tri in mesh['triangles']:
            polygon = QPolygonF([QPointF(*mesh['vertices'][i]) for i in tri])
            tri_item = QGraphicsPolygonItem(polygon)
            tri_item.setPen(pen)
            self.plot_widget.addItem(tri_item)
            self.items.append(tri_item)

        return mesh
