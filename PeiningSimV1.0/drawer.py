# -*- coding: utf-8 -*-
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
from PyQt5.QtWidgets import QMenu, QMenuBar, QWidget, QVBoxLayout, QListWidgetItem, QAction, QDialog, QInputDialog, QTextBrowser
from PyQt5.QtCore import Qt
from meshTriangulate import MeshTriangulate
from drawerInit import DrawerInit
from closedShape import ClosedShape
from addMaterial import AddMaterial
from addMaterialDialog import AddMaterialDialog
from xmlExport import XmlExport
from PyQt5.QtWidgets import QFileDialog
from xmlSolver import XmlSolver


class RectangleDrawer(QWidget):
    def __init__(self):
        super().__init__()

        # 实例化 DrawerInit 类
        self.drawer = DrawerInit(self)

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
   

    def add_material(self):
        if self.mesh:
            selected_item = self.drawer.item_list.currentItem()
            selected_id = selected_item.data(Qt.UserRole)[1]
            selected_type = selected_item.data(Qt.UserRole)[0]

            selected_rect = None
            for rect in self.drawer.rectangles:
                if rect['id'] == selected_id:
                    selected_rect = rect
                    break

            if selected_rect:
                dialog = AddMaterialDialog(self)
                #print(selected_rect)
                dialog.add_material(selected_rect, self.mesh['vertices_w_m'])

    def solve_xml(self):
        file_dialog = QFileDialog()
        filename, _ = file_dialog.getOpenFileName(None, "Select XML file", "", "XML Files (*.xml)")

        if filename:
            xml_solver = XmlSolver(filename)
            xml_solver.read_xml_file()
            xml_solver.solve()
        

    def export_to_xml(self):
        self.xml_exporter = XmlExport(self.mesh)
        filename, _ = QFileDialog.getSaveFileName(self, 'Export XML', '', 'XML Files (*.xml)')
        if filename:
            self.xml_exporter.export_mesh_to_xml(filename)



    def draw_rectangle(self):
        # 从文本框中获取矩形的位置和大小
        x = float(self.drawer.x_edit.text())
        y = float(self.drawer.y_edit.text())
        width = float(self.drawer.width_edit.text())
        height = float(self.drawer.height_edit.text())

        # 在画布上绘制矩形
        rect_item = pg.QtGui.QGraphicsRectItem(x, y, width, height)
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
            'name': f'Rectangle {len(self.drawer.rectangles) + 1}: ({x}, {y}), ({width}, {height})'
        }

        self.drawer.rectangles.append(rect_dict)
        self.refresh_item_list()



    def draw_line(self):
        # 从文本框中获取线段的起始点和结束点
        start_x = float(self.drawer.x_edit.text())
        start_y = float(self.drawer.y_edit.text())
        end_x = float(self.drawer.width_edit.text())
        end_y = float(self.drawer.height_edit.text())

        # 在画布上绘制线段
        line_item = pg.QtGui.QGraphicsLineItem(start_x, start_y, end_x, end_y)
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
            'name': f'Line {len(self.drawer.lines) + 1}: ({start_x}, {start_y}), ({end_x}, {end_y})'
        }
        self.drawer.lines.append(line_dict)
        # 将线段加入closed_lines列表中，并检查是否能构成封闭图形
        self.drawer.closed_lines.append(((start_x, start_y), (end_x, end_y)))

        #--测试--
        # print(ClosedShape.is_closed_shape(self.drawer.closed_lines))

        if ClosedShape.is_closed_shape(self.drawer.closed_lines):
            # 如果能构成封闭图形，则添加到closed_shapes中，并清空closed_lines
            ClosedShape.add_closed_shape(self.drawer.closed_lines, self.drawer.closed_shapes)
            self.drawer.closed_lines.clear()

        self.refresh_item_list()



    def delete_item(self):
        # 从列表中删除选定的项目
        current_row = self.drawer.item_list.currentRow()
        if current_row < 0:
            return

        selected_item = self.drawer.item_list.currentItem()
        selected_id = selected_item.data(Qt.UserRole)[1]
        selected_type = selected_item.data(Qt.UserRole)[0]

        if selected_type == 'line':
            for i, line in enumerate(self.drawer.lines):
                if line['id'] == selected_id:
                    self.drawer.lines.pop(i)
                    # 在 closed_lines 列表中查找对应的线段，然后删除它
                    for j, closed_line in enumerate(self.drawer.closed_lines):
                        if (line['start_x'], line['start_y']) in closed_line and (line['end_x'], line['end_y']) in closed_line:
                            self.drawer.closed_lines.pop(j)
                            break
                    break
        elif selected_type == 'rect':
            for i, rect in enumerate(self.drawer.rectangles):
                if rect['id'] == selected_id:
                    self.drawer.rectangles.pop(i)
                    break

        self.refresh_item_list()

        # 从画布上删除选定的矩形或线段
        for item in self.drawer.plot_widget.items():
            if id(item) == selected_id:
                self.drawer.plot_widget.removeItem(item)
                break



    def refresh_item_list(self):
        # 刷新项列表
        self.drawer.item_list.clear()

        # 列出所有项（矩形和线段）
        items = self.drawer.lines + self.drawer.rectangles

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
            self.drawer.item_list.addItem(list_item)

        # 显示self.drawer.closed_shapes里面的内容
        for shape in self.drawer.closed_shapes:
            item_str = f'{shape["name"]}'
            list_item = QListWidgetItem(item_str)
            list_item.setData(Qt.UserRole, ('closed_shape', shape["name"]))
            list_item.setData(Qt.DisplayRole, item_str)
            self.drawer.item_list.addItem(list_item)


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
        # 获取当前选中的矩形信息
        current_row = self.drawer.item_list.currentRow()
        if current_row < 0:
            return

        selected_item = self.drawer.item_list.currentItem()
        selected_id = selected_item.data(Qt.UserRole)[1]
        for rect in self.drawer.rectangles:
            if rect['id'] == selected_id:
                selected_rect = rect
                break

        # 获取修改后的矩形参数
        x = float(self.drawer.x_edit.text())
        y = float(self.drawer.y_edit.text())
        width = float(self.drawer.width_edit.text())
        height = float(self.drawer.height_edit.text())

        # 更新矩形信息
        selected_rect['x'] = x
        selected_rect['y'] = y
        selected_rect['width'] = width
        selected_rect['height'] = height

        # 更新矩形在画布上的位置和大小
        selected_rect['item'].setRect(x, y, width, height)

        # 更新矩形列表中的显示信息0
        selected_rect['name'] = f'Rectangle {current_row + 1}: ({x}, {y}), ({width}, {height})'
        self.refresh_item_list()


    def triangulate_items(self):
        # 调用QInputDialog获取用户输入
        area, ok = QInputDialog.getDouble(None, 'Input mesh area', 'Please enter the size of mesh area', 0.01, 0.0001, 10, 4)
        if not ok: 
            return

        # 创建MeshTriangulate对象
        mesh_triangulate = MeshTriangulate(self.drawer.plot_widget, self.drawer.rectangles)
        # 调用MeshTriangulate对象的方法获取三角网格信息
        self.mesh = mesh_triangulate.triangulate_items(area)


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



