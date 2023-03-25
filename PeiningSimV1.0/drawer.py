'''

Author: PeiningLiu
Date: 2023-03-13

Description: This program is a drawing application part for the simulation application implemented using PyQt5 and pyqtgraph.
It allows users to draw, delete, change, and highlight rectangles on a canvas. The rectangle information is displayed in a list widget, and can be modified through the text boxes.
To draw a rectangle, enter the x and y coordinates, width, and height of the rectangle in the text boxes, and click the "Draw" button.
To delete a rectangle, select a rectangle from the list widget and click the "Delete" button.
To modify a rectangle, select a rectangle from the list widget, modify the rectangle parameters in the text boxes, and click the "Change" button.
To highlight a rectangle, double-click on the rectangle in the list widget.

'''
import pyqtgraph as pg
from PyQt5.QtWidgets import QApplication, QMenu, QMenuBar, QWidget, QPushButton, QLineEdit, QLabel, QVBoxLayout, QHBoxLayout, QListWidgetItem, QListWidget, QToolTip, QAction, QDialog, QInputDialog
from PyQt5.QtCore import Qt
from pyqtgraph.Point import Point
from pyqtgraph.graphicsItems.ROI import Handle
import numpy as np
import triangle


class RectangleDrawer(QWidget):
    def __init__(self):
        super().__init__()

        # 创建画布
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setFixedSize(1800, 1000)
        self.plot_widget.setAspectLocked(True, ratio=1)
        self.rectangles = []
        self.lines = []

        # 创建文本框和按钮
        self.x_edit = QLineEdit()
        self.y_edit = QLineEdit()
        self.width_edit = QLineEdit()
        self.height_edit = QLineEdit()
        self.draw_button = QPushButton('Rectangle')
        self.delete_button = QPushButton('Delete')
        self.change_button = QPushButton('Change')
        self.triangulate_button = QPushButton('Triangulate')
        self.line_button = QPushButton('Line')
        #self.undo_button = QPushButton('Undo')
        #self.redo_button = QPushButton('Redo')

        # 创建标签
        x_label = QLabel('X(start_x):')
        y_label = QLabel('Y(start_y):')
        width_label = QLabel('Width(end_x):')
        height_label = QLabel('Height(end_y):')

        # 创建布局
        x_layout = QHBoxLayout()
        x_layout.addWidget(x_label)
        x_layout.addWidget(self.x_edit)

        y_layout = QHBoxLayout()
        y_layout.addWidget(y_label)
        y_layout.addWidget(self.y_edit)

        width_layout = QHBoxLayout()
        width_layout.addWidget(width_label)
        width_layout.addWidget(self.width_edit)

        height_layout = QHBoxLayout()
        height_layout.addWidget(height_label)
        height_layout.addWidget(self.height_edit)

        input_layout = QVBoxLayout()
        input_layout.addLayout(x_layout)
        input_layout.addLayout(y_layout)
        input_layout.addLayout(width_layout)
        input_layout.addLayout(height_layout)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.draw_button)
        button_layout.addWidget(self.line_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addWidget(self.change_button)
        button_layout.addWidget(self.triangulate_button)

        #button_layout2 = QHBoxLayout()
        #button_layout2.addWidget(self.undo_button)
        #button_layout2.addWidget(self.redo_button)

        list_layout = QVBoxLayout()
        self.item_list = QListWidget()
        list_layout.addWidget(self.item_list)

        main_layout = QVBoxLayout()
        main_layout.addWidget(self.plot_widget)
        main_layout.addLayout(input_layout)
        main_layout.addLayout(button_layout)
        main_layout.addLayout(list_layout)

        self.setLayout(main_layout)

        # 连接按钮的点击事件
        self.draw_button.clicked.connect(self.draw_rectangle)
        self.delete_button.clicked.connect(self.delete_item)
        self.change_button.clicked.connect(self.change_rectangle)
        self.triangulate_button.clicked.connect(self.triangulate_items)
        self.line_button.clicked.connect(self.draw_line)
        #self.undo_button.clicked.connect(self.undo)
        #self.redo_button.clicked.connect(self.redo)

        # 连接列表项的双击事件
        self.item_list.itemDoubleClicked.connect(self.highlight_item)

        #创建帮助菜单栏
        menu_bar = QMenuBar()
        main_layout.setMenuBar(menu_bar)

        help_menu = QMenu('Help', self)
        menu_bar.addMenu(help_menu)

        about_action = QAction('About', self)
        about_action.triggered.connect(self.show_about_dialog)
        help_menu.addAction(about_action)

        handbook_action = QAction('Handbook', self)
        handbook_action.triggered.connect(self.show_handbook_dialog)
        help_menu.addAction(handbook_action)


    def draw_rectangle(self):
        # 从文本框中获取矩形的位置和大小
        x = float(self.x_edit.text())
        y = float(self.y_edit.text())
        width = float(self.width_edit.text())
        height = float(self.height_edit.text())

        # 在画布上绘制矩形
        rect_item = pg.QtGui.QGraphicsRectItem(x, y, width, height)
        pen = pg.mkPen(color='w', width=2)
        rect_item.setPen(pen)
        self.plot_widget.addItem(rect_item)

        # 将新矩形的信息添加到列表中
        rect_dict = {
            'id': id(rect_item),
            'x': x,
            'y': y,
            'width': width,
            'height': height,
            'item': rect_item,
            'name': f'Rectangle {len(self.rectangles) + 1}: ({x}, {y}), ({width}, {height})'
        }

        self.rectangles.append(rect_dict)
        self.refresh_item_list()



    def draw_line(self):
        # 从文本框中获取线段的起始点和结束点
        start_x = float(self.x_edit.text())
        start_y = float(self.y_edit.text())
        end_x = float(self.width_edit.text())
        end_y = float(self.height_edit.text())

        # 在画布上绘制线段
        line_item = pg.QtGui.QGraphicsLineItem(start_x, start_y, end_x, end_y)
        pen = pg.mkPen(color='w', width=2)
        line_item.setPen(pen)
        self.plot_widget.addItem(line_item)

        # 将新线段的信息添加到列表中
        line_dict = {
            'id': id(line_item),
            'start_x': start_x,
            'start_y': start_y,
            'end_x': end_x,
            'end_y': end_y,
            'item': line_item,
            'name': f'Line {len(self.lines) + 1}: ({start_x}, {start_y}), ({end_x}, {end_y})'
        }
        self.lines.append(line_dict)
        self.refresh_item_list()



    def delete_item(self):
        # 从列表中删除选定的项目
        current_row = self.item_list.currentRow()
        if current_row < 0:
            return

        selected_item = self.item_list.currentItem()
        selected_id = selected_item.data(Qt.UserRole)[1]
        selected_type = selected_item.data(Qt.UserRole)[0]

        if selected_type == 'line':
            for i, line in enumerate(self.lines):
                if line['id'] == selected_id:
                    self.lines.pop(i)
                    break
        elif selected_type == 'rect':
            for i, rect in enumerate(self.rectangles):
                if rect['id'] == selected_id:
                    self.rectangles.pop(i)
                    break

        self.refresh_item_list()

        # 从画布上删除选定的矩形或线段
        for item in self.plot_widget.items():
            if id(item) == selected_id:
                self.plot_widget.removeItem(item)
                break



    def refresh_item_list(self):
        # 刷新项列表
        self.item_list.clear()

        # 列出所有项（矩形和线段）
        items = self.lines + self.rectangles

        # 分类显示项
        for i, item in enumerate(items):
            # 创建一个QListWidgetItem对象，包含项信息的字符串
            if 'x' in item:
                # 如果是矩形，则将其与QListWidgetItem关联
                item_str = f'Rectangle {i+1}: ({item["x"]}, {item["y"]}), ({item["width"]}, {item["height"]})'
                item_data = ('rect', item["id"])
            else:
                # 如果是线段，则将其与QListWidgetItem关联
                item_str = f'Line {i+1}: ({item["start_x"]}, {item["start_y"]}), ({item["end_x"]}, {item["end_y"]})'
                item_data = ('line', item["id"])

            list_item = QListWidgetItem(item_str)
            list_item.setData(Qt.UserRole, item_data)
            list_item.setData(Qt.DisplayRole, item_str)
            self.item_list.addItem(list_item)


    def highlight_item(self, item):
        # 获取当前选中项的ID和类型
        selected_id = item.data(Qt.UserRole)[1]
        item_type = item.data(Qt.UserRole)[0]

        # 遍历所有的矩形和线段
        for shape in self.rectangles + self.lines:
            if shape['id'] == selected_id:
                # 如果该形状是被选中的，将其颜色设为黄色
                shape['item'].setZValue(100)  # 设置较高的 z-value
                pen = pg.mkPen(color='y', width=2)
                shape['item'].setPen(pen)

                # 根据类型显示参数
                if item_type == 'line':
                    self.x_edit.setText(str(shape['start_x']))
                    self.y_edit.setText(str(shape['start_y']))
                    self.width_edit.setText(str(shape['end_x']))
                    self.height_edit.setText(str(shape['end_y']))
                elif item_type == 'rect':
                    self.x_edit.setText(str(shape['x']))
                    self.y_edit.setText(str(shape['y']))
                    self.width_edit.setText(str(shape['width']))
                    self.height_edit.setText(str(shape['height']))
            else:
                # 如果该形状不是被选中的，将其颜色设为白色
                pen = pg.mkPen(color='w', width=2)
                shape['item'].setPen(pen)



    def change_rectangle(self):
        # 获取当前选中的矩形信息
        current_row = self.rectangles_list.currentRow()
        if current_row < 0:
            return

        selected_item = self.rectangles_list.currentItem()
        selected_id = selected_item.data(Qt.UserRole)
        for rect in self.rectangles:
            if rect['id'] == selected_id:
                selected_rect = rect
                break

        # 获取修改后的矩形参数
        x = float(self.x_edit.text())
        y = float(self.y_edit.text())
        width = float(self.width_edit.text())
        height = float(self.height_edit.text())

        # 更新矩形信息
        selected_rect['x'] = x
        selected_rect['y'] = y
        selected_rect['width'] = width
        selected_rect['height'] = height

        # 更新矩形在画布上的位置和大小
        selected_rect['item'].setRect(x, y, width, height)

        # 更新矩形列表中的显示信息
        selected_rect['name'] = f'Rectangle {current_row + 1}: ({x}, {y}), ({width}, {height})'
        self.refresh_rectangles_list()



    def show_about_dialog(self):
        about_dialog = QDialog(self)
        about_dialog.setWindowTitle('About')
        about_dialog.resize(900, 500)
        about_layout = QVBoxLayout()
        about_text_browser = QTextBrowser()
        about_text_browser.setOpenExternalLinks(True)

        about_text_browser.setHtml('<h2>Rectangle Drawer</h2>'
                             '<p>Version 1.0</p>'
                             '<p>This program is a drawing application part for the simulation application implemented using PyQt5 and pyqtgraph.</p>'
                             '<p>Author: PeiningLiu</p>'
                             '<p>Date: 2023-03-13</p>'
                             '<p>GitHub: <a href="https://github.com/liupeining/peiningsim">https://github.com/liupeining/peiningsim</a></p>'
                             '<p>private repository</p>')
        
        about_layout.addWidget(about_text_browser)
        about_dialog.setLayout(about_layout)
        about_dialog.exec_()



    def show_handbook_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle('Handbook')
        dialog.resize(1200, 700)
        layout = QVBoxLayout()
        text_browser = QTextBrowser()
        text_browser.setOpenExternalLinks(True)

        text_browser.setHtml('<h2>Rectangle Drawer User Handbook</h2>'
                             '<h3>Getting Started</h3>'
                             '<p>To draw a rectangle, enter the x and y coordinates, width, and height of the rectangle in the text boxes, and click the "Draw" button.</p>'
                             '<p>To delete a rectangle, select a rectangle from the list widget and click the "Delete" button.</p>'
                             '<p>To modify a rectangle, select a rectangle from the list widget, modify the rectangle parameters in the text boxes, and click the "Change" button.</p>'
                             '<p>To highlight a rectangle, double-click on the rectangle in the list widget.</p>')
        
        layout.addWidget(text_browser)
        dialog.setLayout(layout)
        dialog.exec_()



    def triangulate_items(self):
        # 调用QInputDialog获取用户输入
        area, ok = QInputDialog.getDouble(None, 'Input mesh area', 'Please enter the size of mesh area', 0.01, 0.0001, 10, 4)

        if not ok: 
            return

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
                start_index = len(points)
                points.extend([(start.x(), start.y()), (end.x(), end.y())])
                segments.add((start_index, start_index + 1))

        # 将points和segments转换为numpy.array类型
        points = np.array(points)
        segments = np.array(list(segments))

        # 调用triangle库进行网格分割
        mesh = triangle.triangulate({'vertices': points, 'segments': segments}, f'pa{area}')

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



