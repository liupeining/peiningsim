import pyqtgraph as pg
from PyQt5.QtWidgets import QApplication, QMenu, QMenuBar, QWidget, QPushButton, QLineEdit, QLabel, QVBoxLayout, QHBoxLayout, QListWidgetItem, QListWidget, QToolTip, QAction, QDialog, QInputDialog
import numpy as np
import triangle


class MeshTriangulate:

    def __init__(self, plot_widget, rectangles):
        self.plot_widget = plot_widget
        self.rectangles = rectangles

    def triangulate_items(self, area):
        # 获取点集和线段集
        points = []
        segments = set()
        for rect in self.rectangles:
            points.extend([(rect['x'], rect['y']),
                           (rect['x'] + rect['width'], rect['y']),
                           (rect['x'] + rect['width'], rect['y'] + rect['height']),
                           (rect['x'], rect['y'] + rect['height'])])

            segments.update([(len(points) - 4, len(points) - 3),
                             (len(points) - 3, len(points) - 2),
                             (len(points) - 2, len(points) - 1),
                             (len(points) - 1, len(points) - 4)])

        for item in self.plot_widget.items():
            if isinstance(item, pg.QtGui.QGraphicsLineItem):
                start = item.line().p1()
                end = item.line().p2()
                if (start.x(), start.y()) not in points:
                    points.append((start.x(), start.y()))
                if (end.x(), end.y()) not in points:
                    points.append((end.x(), end.y()))
                segments.add((points.index((start.x(), start.y())), points.index((end.x(), end.y()))))

        points = np.array(points)
        segments = np.array(list(segments))

        #--测试--
        # print("points:", points)
        # print("segments:", segments)

        # 调用triangle库进行网格分割
        mesh = triangle.triangulate({'vertices': points, 'segments': segments}, f'pa{area}')

        # 创建vertices_w_m标签
        vertices_w_m = []
        for vertex in mesh['vertices']:
            vertices_w_m.append({'vertex': vertex, 'material': None})

        # 将vertices_w_m标签添加到mesh中
        mesh['vertices_w_m'] = vertices_w_m

        # 在画布上绘制三角网格
        lines = mesh['segments']
        tris = mesh['triangles']
        pen = pg.mkPen(color='y', width=1)

        for line in lines:
            start = mesh['vertices'][line[0]]
            end = mesh['vertices'][line[1]]
            line_item = pg.QtGui.QGraphicsLineItem(start[0], start[1], end[0], end[1])
            line_item.setPen(pen)
            self.plot_widget.addItem(line_item)

        for tri in tris:
            p1 = mesh['vertices'][tri[0]]
            p2 = mesh['vertices'][tri[1]]
            p3 = mesh['vertices'][tri[2]]
            polygon = pg.QtGui.QPolygonF([pg.QtCore.QPointF(p1[0], p1[1]),
                                          pg.QtCore.QPointF(p2[0], p2[1]),
                                          pg.QtCore.QPointF(p3[0], p3[1])])
            tri_item = pg.QtGui.QGraphicsPolygonItem(polygon)
            tri_item.setPen(pen)
            self.plot_widget.addItem(tri_item)

        return mesh

