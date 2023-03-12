import pyqtgraph as pg
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QLineEdit, QLabel, QVBoxLayout, QHBoxLayout, QListWidgetItem, QListWidget
from PyQt5.QtCore import Qt

#这是一个名为 RectangleDrawer 的类，它是从 QWidget 类继承而来。在 __init__ 方法中，它创建了一个画布、四个文本框、两个按钮、四个标签和三个布局。
class RectangleDrawer(QWidget):
    def __init__(self):
        super().__init__()

        # 创建画布
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setFixedSize(800, 800)
        self.rectangles = []

        # 创建文本框和按钮
        self.x_edit = QLineEdit()
        self.y_edit = QLineEdit()
        self.width_edit = QLineEdit()
        self.height_edit = QLineEdit()
        self.draw_button = QPushButton('Draw')
        self.delete_button = QPushButton('Delete')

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

        # 连接列表项的双击事件
        self.rectangles_list.itemDoubleClicked.connect(self.highlight_rectangle)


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
                'name': f'Rectangle {len(self.rectangles) + 1}'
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
            else:
                pen = pg.mkPen(color='w', width=2)
                rect['item'].setPen(pen)

if __name__ == '__main__':
    app = QApplication([])
    window = RectangleDrawer()
    window.show()
    app.exec_()
