from PyQt5.QtWidgets import QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout

class AddMaterialDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Add Material')
        
        self.material_label = QLabel('Material:')
        self.material_input = QLineEdit()
        self.add_button = QPushButton('Add')
        self.add_button.clicked.connect(self.accept)
        
        layout = QVBoxLayout()
        layout.addWidget(self.material_label)
        layout.addWidget(self.material_input)
        layout.addWidget(self.add_button)
        
        self.setLayout(layout)
        
    def add_material(self, selected_rect, mesh):
        if self.exec_() == QDialog.Accepted:
            material = self.material_input.text()
            x = selected_rect['x']
            y = selected_rect['y']
            width = selected_rect['width']
            height = selected_rect['height']
            
            for vertex in mesh:
                #print(vertex)
                #print(vertex['material'])
                point_x, point_y = vertex['vertex']
                if self.is_point_inside_rectangle(point_x, point_y, x, y, width, height):
                    # 给点赋予用户添加的材料属性
                    vertex['material'] = material
                    #print(vertex['material'])
    
    def is_point_inside_rectangle(self, point_x, point_y, rect_x, rect_y, rect_width, rect_height):
        return (
            rect_x <= point_x <= rect_x + rect_width and
            rect_y <= point_y <= rect_y + rect_height
        )