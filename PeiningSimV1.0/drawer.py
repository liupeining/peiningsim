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
from PyQt5.QtWidgets import QApplication, QMenu, QMenuBar, QWidget, QPushButton, QLineEdit, QLabel, QVBoxLayout, QHBoxLayout, QListWidgetItem, QListWidget, QToolTip, QAction, QDialog, QTextBrowser
from PyQt5.QtCore import Qt
from pyqtgraph.graphicsItems.ROI import Handle


class RectangleDrawer(QWidget):
    def __init__(self):
        super().__init__()

        # 创建画布
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setFixedSize(1800, 1000)
        self.rectangles = []

        # 创建文本框和按钮
        self.x_edit = QLineEdit()
        self.y_edit = QLineEdit()
        self.width_edit = QLineEdit()
        self.height_edit = QLineEdit()
        self.draw_button = QPushButton('Draw')
        self.delete_button = QPushButton('Delete')
        self.change_button = QPushButton('Change')

        # 创建标签
        x_label = QLabel('X:')
        y_label = QLabel('Y:')
        width_label = QLabel('Width:')
        height_label = QLabel('Height:')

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
        button_layout.addWidget(self.delete_button)
        button_layout.addWidget(self.change_button)

        list_layout = QVBoxLayout()
        self.rectangles_list = QListWidget()
        list_layout.addWidget(self.rectangles_list)

        main_layout = QVBoxLayout()
        main_layout.addWidget(self.plot_widget)
        main_layout.addLayout(input_layout)
        main_layout.addLayout(button_layout)
        main_layout.addLayout(list_layout)

        self.setLayout(main_layout)

        # 连接按钮的点击事件
        self.draw_button.clicked.connect(self.draw_rectangle)
        self.delete_button.clicked.connect(self.delete_rectangle)
        self.change_button.clicked.connect(self.change_rectangle)

        # 连接列表项的双击事件
        self.rectangles_list.itemDoubleClicked.connect(self.highlight_rectangle)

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
        self.refresh_rectangles_list()

    def delete_rectangle(self):
        # 从列表中删除选定的矩形
        current_row = self.rectangles_list.currentRow()
        if current_row < 0:
            return
        selected_item = self.rectangles_list.currentItem()
        selected_id = selected_item.data(Qt.UserRole)
        for i, rect in enumerate(self.rectangles):
            if rect['id'] == selected_id:
                self.rectangles.pop(i)
                break
        self.refresh_rectangles_list()

        # 从画布上删除选定的矩形
        for item in self.plot_widget.items():
            if id(item) == selected_id:
                self.plot_widget.removeItem(item)
                break

    def refresh_rectangles_list(self):
        # 刷新矩形列表
        self.rectangles_list.clear()
        for rect in self.rectangles:
            # 创建一个QListWidgetItem对象，包含矩形信息的字符串
            item = QListWidgetItem(str(rect['name']))
            item.setData(Qt.UserRole, rect['id'])
            item.setData(Qt.DisplayRole, rect['name'])
            self.rectangles_list.addItem(item)

    def highlight_rectangle(self, item):
        # 在画布上高亮选定的矩形
        selected_id = item.data(Qt.UserRole)
        for rect in self.rectangles:
            if rect['id'] == selected_id:
                pen = pg.mkPen(color='y', width=2)
                rect['item'].setPen(pen)

                # 将矩形参数显示在文本框中
                self.x_edit.setText(str(rect['x']))
                self.y_edit.setText(str(rect['y']))
                self.width_edit.setText(str(rect['width']))
                self.height_edit.setText(str(rect['height']))
            else:
                pen = pg.mkPen(color='w', width=2)
                rect['item'].setPen(pen)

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