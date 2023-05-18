import pyqtgraph as pg
from PyQt5.QtWidgets import QApplication, QMenu, QMenuBar, QWidget, QPushButton, QLineEdit, QLabel, QVBoxLayout, QHBoxLayout, QListWidgetItem, QListWidget, QToolTip, QAction, QDialog, QInputDialog
from PyQt5.QtCore import Qt
import numpy as np

class DrawerInit(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        # 定义父组件
        self.parent = parent

        # 调用方法进行初始化
        self.initUI()

    def initUI(self):
        # 创建画布
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setFixedSize(1000, 400)
        self.plot_widget.setAspectLocked(True, ratio=1)
        self.rectangles = []
        self.lines = []

        # 封闭图形列表待判断/封闭多边形存储
        self.closed_lines = []
        self.closed_shapes = []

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
        self.mat_button = QPushButton('Add Material')
        self.export_button = QPushButton('Export XML')
        self.solve_button = QPushButton('Solve')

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

        self.input_layout = QVBoxLayout()
        self.input_layout.addLayout(x_layout)
        self.input_layout.addLayout(y_layout)
        self.input_layout.addLayout(width_layout)
        self.input_layout.addLayout(height_layout)

        self.button_layout = QHBoxLayout()
        self.button_layout.addWidget(self.draw_button)
        self.button_layout.addWidget(self.line_button)
        self.button_layout.addWidget(self.delete_button)
        self.button_layout.addWidget(self.change_button)
        self.button_layout.addWidget(self.triangulate_button)

        self.button_layout2 = QHBoxLayout()
        #button_layout2.addWidget(self.undo_button)
        #button_layout2.addWidget(self.redo_button)
        self.button_layout2.addWidget(self.mat_button)
        self.button_layout2.addWidget(self.export_button)

        self.list_layout = QVBoxLayout()
        self.item_list = QListWidget()
        self.list_layout.addWidget(self.item_list)

        # 创建布局
        self.layout = QVBoxLayout()
        self.layout.addWidget(self.plot_widget)
        self.layout.addLayout(self.input_layout)
        self.layout.addLayout(self.button_layout)
        self.layout.addLayout(self.button_layout2)
        self.layout.addLayout(self.list_layout)
        self.layout.addWidget(self.solve_button)
        self.setLayout(self.layout)


        
