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

    def get_material(self):
        # Return the material name, or None if the user cancels or leaves it empty
        if self.exec_() == QDialog.Accepted:
            return self.material_input.text().strip() or None
        return None


def apply_material(vertices, rect, material):
    # Assign the material to every vertex inside or on the edge of the rectangle
    for vertex in vertices:
        point_x, point_y = vertex['vertex']
        if is_point_inside_rectangle(point_x, point_y, rect['x'], rect['y'], rect['width'], rect['height']):
            vertex['material'] = material


def is_point_inside_rectangle(point_x, point_y, rect_x, rect_y, rect_width, rect_height):
    # Allow a small margin, because points on the edge can have rounding errors
    margin = 1e-9 * max(1, abs(rect_x), abs(rect_y), rect_width, rect_height)
    return (
        rect_x - margin <= point_x <= rect_x + rect_width + margin and
        rect_y - margin <= point_y <= rect_y + rect_height + margin
    )
