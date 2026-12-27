# -*- coding: utf-8 -*-
'''

Author: PeiningLiu
Date: 2023-03-13

Description: This program is a drawing application part for the simulation application implemented using PyQt5 and pyqtgraph.
It allows users to draw, delete, change, and highlight rectangles on a canvas. The rectangle information is displayed in a list widget, and can be modified through the text boxes.
To draw a rectangle, enter the x and y coordinates, width, and height of the rectangle in the text boxes, and click the "Rectangle" button.
To delete a rectangle, select a rectangle from the list widget and click the "Delete" button.
To modify a rectangle, select a rectangle from the list widget, modify the rectangle parameters in the text boxes, and click the "Change" button.
To highlight a rectangle, double-click on the rectangle in the list widget.

'''
import math

import pyqtgraph as pg
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QAction, QDialog, QFileDialog, QGraphicsLineItem, QGraphicsRectItem, QInputDialog,
                             QListWidgetItem, QMenu, QMenuBar, QMessageBox, QTextBrowser, QVBoxLayout, QWidget)

from addMaterialDialog import AddMaterialDialog, apply_material
from closedShape import ClosedShape
from drawerInit import DrawerInit
from meshTriangulate import MeshTriangulate
from xmlExport import XmlExport
from xmlSolver import XmlSolver


class RectangleDrawer(QWidget):
    def __init__(self):
        super().__init__()

        # 实例化 DrawerInit 类
        self.drawer = DrawerInit(self)

        # 让界面填满窗口，并随窗口缩放
        self.setWindowTitle('PeiningSim')
        window_layout = QVBoxLayout(self)
        window_layout.setContentsMargins(0, 0, 0, 0)
        window_layout.addWidget(self.drawer)
        self.resize(1000, 800)

        # 当前的网格、画布上的网格图形，以及按添加顺序记录的材料
        self.mesh = None
        self.mesh_items = []
        self.materials = []

        # 连接按钮的点击事件
        self.drawer.draw_button.clicked.connect(self.draw_rectangle)
        self.drawer.delete_button.clicked.connect(self.delete_item)
        self.drawer.change_button.clicked.connect(self.change_rectangle)
        self.drawer.triangulate_button.clicked.connect(self.triangulate_items)
        self.drawer.line_button.clicked.connect(self.draw_line)
        self.drawer.mat_button.clicked.connect(self.add_material)
        #self.drawer.undo_button.clicked.connect(self.undo)
        #self.drawer.redo_button.clicked.connect(self.redo)
        self.drawer.export_button.clicked.connect(self.export_to_xml)
        self.drawer.solve_button.clicked.connect(self.solve_xml)

        # 连接列表项的双击事件
        self.drawer.item_list.itemDoubleClicked.connect(self.highlight_item)

        #创建帮助菜单栏
        menu_bar = QMenuBar()
        self.drawer.layout.setMenuBar(menu_bar)

        help_menu = QMenu('Help', self.drawer)
        menu_bar.addMenu(help_menu)

        about_action = QAction('About', self.drawer)
        about_action.triggered.connect(self.show_about_dialog)
        help_menu.addAction(about_action)

        handbook_action = QAction('Handbook', self.drawer)
        handbook_action.triggered.connect(self.show_handbook_dialog)
        help_menu.addAction(handbook_action)
   

    def warn(self, message):
        QMessageBox.warning(self, 'PeiningSim', message)

    def read_numbers(self):
        # 读取四个文本框，输入无效时提示用户并返回 None
        edits = (self.drawer.x_edit, self.drawer.y_edit, self.drawer.width_edit, self.drawer.height_edit)
        try:
            numbers = [float(edit.text()) for edit in edits]
        except ValueError:
            numbers = []
        if not numbers or not all(math.isfinite(number) for number in numbers):
            self.warn('Please enter a number in all four boxes.')
            return None
        return numbers

    def read_rectangle(self):
        numbers = self.read_numbers()
        if numbers and (numbers[2] <= 0 or numbers[3] <= 0):
            self.warn('Width and height must be greater than 0.')
            return None
        return numbers

    def selected(self):
        # 返回列表中选中项的类型和 ID
        item = self.drawer.item_list.currentItem()
        return item.data(Qt.UserRole) if item else (None, None)

    def selected_rectangle(self):
        selected_type, selected_id = self.selected()
        if selected_type == 'rect':
            for rect in self.drawer.rectangles:
                if rect['id'] == selected_id:
                    return rect
        return None

    def clear_mesh(self):
        # 图形改变后旧网格不再有效，将其从画布上移除
        for item in self.mesh_items:
            self.drawer.plot_widget.removeItem(item)
        self.mesh_items = []
        self.mesh = None

    def add_material(self):
        rect = self.selected_rectangle()
        if rect is None:
            self.warn('Please select a rectangle in the list first.')
            return

        material = AddMaterialDialog(self).get_material()
        if material is None:
            return

        # 重叠部分以最后添加的材料为准
        self.materials = [entry for entry in self.materials if entry[0] is not rect]
        self.materials.append((rect, material))
        rect['material'] = material
        self.apply_materials()
        self.refresh_item_list()

    def apply_materials(self):
        if self.mesh is None:
            return
        for vertex in self.mesh['vertices_w_m']:
            vertex['material'] = None
        for rect, material in self.materials:
            apply_material(self.mesh['vertices_w_m'], rect, material)

    def solve_xml(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Select XML file", "", "XML Files (*.xml)")
        if not filename:
            return

        xml_solver = XmlSolver()
        try:
            xml_solver.read_xml_file(filename)
        except (OSError, SyntaxError, AttributeError, TypeError, ValueError):
            self.warn('This file is not a mesh exported by PeiningSim.')
            return

        try:
            xml_solver.solve()
        except NotImplementedError as error:
            QMessageBox.information(self, 'PeiningSim',
                                    f'Read {len(xml_solver.mesh["vertices_w_m"])} vertices and '
                                    f'{len(xml_solver.mesh["triangles"])} triangles.\n{error}')

    def export_to_xml(self):
        if self.mesh is None:
            self.warn('Please click "Triangulate" to create a mesh first.')
            return

        filename, _ = QFileDialog.getSaveFileName(self, 'Export XML', '', 'XML Files (*.xml)')
        if filename:
            try:
                XmlExport(self.mesh).export_mesh_to_xml(filename)
            except OSError as error:
                self.warn(f'Could not save the file: {error}')

    def draw_rectangle(self):
        # 从文本框中获取矩形的位置和大小
        numbers = self.read_rectangle()
        if numbers is None:
            return
        x, y, width, height = numbers

        # 在画布上绘制矩形
        rect_item = QGraphicsRectItem(x, y, width, height)
        pen = pg.mkPen(color='w', width=2)
        rect_item.setPen(pen)
        self.drawer.plot_widget.addItem(rect_item)

        # 将新矩形的信息添加到列表中
        rect_dict = {
            'id': id(rect_item),
            'x': x,
            'y': y,
            'width': width,
            'height': height,
            'item': rect_item,
            'material': None
        }

        self.drawer.rectangles.append(rect_dict)
        self.clear_mesh()
        self.refresh_item_list()



    def draw_line(self):
        # 从文本框中获取线段的起始点和结束点
        numbers = self.read_numbers()
        if numbers is None:
            return
        start_x, start_y, end_x, end_y = numbers
        if (start_x, start_y) == (end_x, end_y):
            self.warn('The start and end of a line must be different.')
            return

        # 在画布上绘制线段
        line_item = QGraphicsLineItem(start_x, start_y, end_x, end_y)
        pen = pg.mkPen(color='w', width=2)
        line_item.setPen(pen)
        self.drawer.plot_widget.addItem(line_item)

        # 将新线段的信息添加到列表中
        line_dict = {
            'id': id(line_item),
            'start_x': start_x,
            'start_y': start_y,
            'end_x': end_x,
            'end_y': end_y,
            'item': line_item,
            'segment': ((start_x, start_y), (end_x, end_y))
        }
        self.drawer.lines.append(line_dict)
        # 将线段加入closed_lines列表中，并检查是否能构成封闭图形
        segment = line_dict['segment']
        self.drawer.closed_lines.append(segment)

        # 只检查与新线段相连的线段，其他没画完的图形不影响判断
        connected = ClosedShape.connected_segments(self.drawer.closed_lines, segment)
        if ClosedShape.is_closed_shape(connected):
            # 如果能构成封闭图形，则添加到closed_shapes中，并从closed_lines中移除
            ClosedShape.add_closed_shape(connected, self.drawer.closed_shapes)
            self.drawer.closed_lines = [other for other in self.drawer.closed_lines
                                        if not any(other is used for used in connected)]

        self.clear_mesh()
        self.refresh_item_list()



    def delete_item(self):
        # 从列表和画布中删除选定的项目
        selected_type, selected_id = self.selected()

        if selected_type == 'rect':
            rect = self.selected_rectangle()
            self.drawer.rectangles.remove(rect)
            self.materials = [entry for entry in self.materials if entry[0] is not rect]
            self.drawer.plot_widget.removeItem(rect['item'])
        elif selected_type == 'line':
            line = next(line for line in self.drawer.lines if line['id'] == selected_id)
            self.remove_line(line)
        elif selected_type == 'closed_shape':
            # 删除多边形时，同时删除它的所有边
            shape = next(shape for shape in self.drawer.closed_shapes if id(shape) == selected_id)
            self.drawer.closed_shapes.remove(shape)
            for line in self.lines_of(shape):
                self.remove_line(line)
        else:
            return

        self.clear_mesh()
        self.refresh_item_list()

    def lines_of(self, shape):
        return [line for line in self.drawer.lines
                if any(line['segment'] is segment for segment in shape['segments'])]

    def remove_line(self, line):
        self.drawer.lines.remove(line)
        self.drawer.plot_widget.removeItem(line['item'])
        segment = line['segment']

        # 如果线段属于某个多边形，该多边形不再封闭，其余的边放回closed_lines
        for shape in self.drawer.closed_shapes:
            if any(segment is side for side in shape['segments']):
                self.drawer.closed_shapes.remove(shape)
                self.drawer.closed_lines.extend(shape['segments'])
                break
        self.drawer.closed_lines = [other for other in self.drawer.closed_lines if other is not segment]

    def refresh_item_list(self):
        # 刷新项列表，并保留当前选中的项目
        selected = self.selected()
        self.drawer.item_list.clear()

        for i, line in enumerate(self.drawer.lines):
            self.add_list_item(f'Line {i + 1}: ({line["start_x"]}, {line["start_y"]}), '
                               f'({line["end_x"]}, {line["end_y"]})', ('line', line['id']), selected)

        for i, rect in enumerate(self.drawer.rectangles):
            material = f' [{rect["material"]}]' if rect['material'] else ''
            self.add_list_item(f'Rectangle {i + 1}: ({rect["x"]}, {rect["y"]}), '
                               f'({rect["width"]}, {rect["height"]}){material}', ('rect', rect['id']), selected)

        for i, shape in enumerate(self.drawer.closed_shapes):
            self.add_list_item(f'Polygon {i + 1}: {len(shape["segments"])} sides',
                               ('closed_shape', id(shape)), selected)

    def add_list_item(self, text, data, selected):
        list_item = QListWidgetItem(text)
        list_item.setData(Qt.UserRole, data)
        self.drawer.item_list.addItem(list_item)
        if data == selected:
            self.drawer.item_list.setCurrentItem(list_item)

    def highlight_item(self, item):
        # 获取当前选中项的ID和类型
        selected_id = item.data(Qt.UserRole)[1]
        item_type = item.data(Qt.UserRole)[0]

        # 遍历所有的矩形和线段
        for shape in self.drawer.rectangles + self.drawer.lines:
            if shape['id'] == selected_id:
                # 如果该形状是被选中的，将其颜色设为黄色
                shape['item'].setZValue(100)  # 设置较高的 z-value
                pen = pg.mkPen(color='y', width=2)
                shape['item'].setPen(pen)

                # 根据类型显示参数
                if item_type == 'line':
                    self.drawer.x_edit.setText(str(shape['start_x']))
                    self.drawer.y_edit.setText(str(shape['start_y']))
                    self.drawer.width_edit.setText(str(shape['end_x']))
                    self.drawer.height_edit.setText(str(shape['end_y']))
                elif item_type == 'rect':
                    self.drawer.x_edit.setText(str(shape['x']))
                    self.drawer.y_edit.setText(str(shape['y']))
                    self.drawer.width_edit.setText(str(shape['width']))
                    self.drawer.height_edit.setText(str(shape['height']))
            else:
                # 如果该形状不是被选中的，将其颜色设为白色
                pen = pg.mkPen(color='w', width=2)
                shape['item'].setPen(pen)



    def change_rectangle(self):
        # 获取当前选中的矩形
        rect = self.selected_rectangle()
        if rect is None:
            self.warn('Please select a rectangle in the list first.')
            return

        # 获取修改后的矩形参数
        numbers = self.read_rectangle()
        if numbers is None:
            return

        # 更新矩形信息，以及它在画布上的位置和大小
        rect['x'], rect['y'], rect['width'], rect['height'] = numbers
        rect['item'].setRect(*numbers)

        self.clear_mesh()
        self.refresh_item_list()

    def triangulate_items(self):
        # 调用QInputDialog获取用户输入
        area, ok = QInputDialog.getDouble(self, 'Input mesh area', 'Largest area allowed for one triangle', 0.01, 0.0001, 10, 4)
        if not ok: 
            return

        # 先移除旧网格，再生成新网格
        self.clear_mesh()
        mesh_triangulate = MeshTriangulate(self.drawer.plot_widget, self.drawer.rectangles, self.drawer.lines)
        self.mesh = mesh_triangulate.triangulate_items(area)
        self.mesh_items = mesh_triangulate.items
        if self.mesh is None:
            self.warn('Please draw a rectangle or a closed shape first.')
            return
        self.apply_materials()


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
                             '<p>To draw a rectangle, enter the x and y coordinates, width, and height of the rectangle in the text boxes, and click the "Rectangle" button.</p>'
                             '<p>To delete a rectangle, select a rectangle from the list widget and click the "Delete" button.</p>'
                             '<p>To modify a rectangle, select a rectangle from the list widget, modify the rectangle parameters in the text boxes, and click the "Change" button.</p>'
                             '<p>To highlight a rectangle, double-click on the rectangle in the list widget.</p>'
                             '<p>To draw a line, enter its start and end points and click the "Line" button. Lines that form a closed loop are listed as a polygon.</p>'
                             '<p>To set a material, select a rectangle and click the "Add Material" button. Where rectangles overlap, the last material added is used.</p>'
                             '<p>To create a mesh, click the "Triangulate" button and enter the largest triangle area. Changing any shape removes the mesh.</p>'
                             '<p>To save the mesh, click the "Export XML" button.</p>'
                             '<p>The "Solve" button only reads an exported file. The solver is not implemented yet.</p>')
        
        layout.addWidget(text_browser)
        dialog.setLayout(layout)
        dialog.exec_()
