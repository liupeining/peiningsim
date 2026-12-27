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
        # 获取点集和线段集。相同的点只保留一个，重复的点会使 triangle 库崩溃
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

        # 调用 triangle 库进行三角剖分。p: 保留线段，j: 去掉没有用到的点，a: 最大面积
        mesh = triangle.triangulate({'vertices': np.array(points), 'segments': np.array(segments)}, f'pja{area:.6f}')

        # 图形没有封闭时不会生成三角形
        if 'triangles' not in mesh:
            return None

        # 添加 vertices_w_m 标签，记录每个点的材料
        mesh['vertices_w_m'] = [{'vertex': vertex, 'material': None} for vertex in mesh['vertices']]

        # 在画布上绘制三角剖分
        pen = pg.mkPen(color='y', width=1)
        for tri in mesh['triangles']:
            polygon = QPolygonF([QPointF(*mesh['vertices'][i]) for i in tri])
            tri_item = QGraphicsPolygonItem(polygon)
            tri_item.setPen(pen)
            self.plot_widget.addItem(tri_item)
            self.items.append(tri_item)

        return mesh
