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

        # Build the interface
        self.drawer = DrawerInit(self)

        # Let the interface fill the window and resize with it
        self.setWindowTitle('PeiningSim')
        window_layout = QVBoxLayout(self)
        window_layout.setContentsMargins(0, 0, 0, 0)
        window_layout.addWidget(self.drawer)
        self.resize(1000, 800)

        # The current mesh, its items on the canvas, and the materials in the order they were added
        self.mesh = None
        self.mesh_items = []
        self.materials = []

        # Connect the buttons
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

        # Connect double-clicks in the list
        self.drawer.item_list.itemDoubleClicked.connect(self.highlight_item)

        # Create the Help menu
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
        # Read the four boxes. If the input is invalid, tell the user and return None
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
        # Return the type and ID of the selected list item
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
        # A mesh is outdated once a shape changes, so remove it from the canvas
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

        # Where shapes overlap, the material added last wins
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
        # Read the position and size of the rectangle from the boxes
        numbers = self.read_rectangle()
        if numbers is None:
            return
        x, y, width, height = numbers

        # Draw the rectangle on the canvas
        rect_item = QGraphicsRectItem(x, y, width, height)
        pen = pg.mkPen(color='w', width=2)
        rect_item.setPen(pen)
        self.drawer.plot_widget.addItem(rect_item)

        # Add the new rectangle to the list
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
        # Read the start and end point of the line from the boxes
        numbers = self.read_numbers()
        if numbers is None:
            return
        start_x, start_y, end_x, end_y = numbers
        if (start_x, start_y) == (end_x, end_y):
            self.warn('The start and end of a line must be different.')
            return

        # Draw the line on the canvas
        line_item = QGraphicsLineItem(start_x, start_y, end_x, end_y)
        pen = pg.mkPen(color='w', width=2)
        line_item.setPen(pen)
        self.drawer.plot_widget.addItem(line_item)

        # Add the new line to the list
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
        # Add the line to closed_lines, then check whether it completes a closed shape
        segment = line_dict['segment']
        self.drawer.closed_lines.append(segment)

        # Only check lines connected to the new one, so other unfinished shapes do not interfere
        connected = ClosedShape.connected_segments(self.drawer.closed_lines, segment)
        if ClosedShape.is_closed_shape(connected):
            # If it does, move the lines from closed_lines to closed_shapes
            ClosedShape.add_closed_shape(connected, self.drawer.closed_shapes)
            self.drawer.closed_lines = [other for other in self.drawer.closed_lines
                                        if not any(other is used for used in connected)]

        self.clear_mesh()
        self.refresh_item_list()



    def delete_item(self):
        # Delete the selected item from the list and the canvas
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
            # Deleting a polygon also deletes all of its sides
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

        # If the line belonged to a polygon, the polygon is open now. Put its other sides back into closed_lines
        for shape in self.drawer.closed_shapes:
            if any(segment is side for side in shape['segments']):
                self.drawer.closed_shapes.remove(shape)
                self.drawer.closed_lines.extend(shape['segments'])
                break
        self.drawer.closed_lines = [other for other in self.drawer.closed_lines if other is not segment]

    def refresh_item_list(self):
        # Refresh the list and keep the current selection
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
        # Get the ID and type of the selected item
        selected_id = item.data(Qt.UserRole)[1]
        item_type = item.data(Qt.UserRole)[0]

        # Go through all rectangles and lines
        for shape in self.drawer.rectangles + self.drawer.lines:
            if shape['id'] == selected_id:
                # Show the selected shape in yellow
                shape['item'].setZValue(100)  # draw it above the others
                pen = pg.mkPen(color='y', width=2)
                shape['item'].setPen(pen)

                # Show its numbers in the boxes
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
                # Show all other shapes in white
                pen = pg.mkPen(color='w', width=2)
                shape['item'].setPen(pen)



    def change_rectangle(self):
        # Get the selected rectangle
        rect = self.selected_rectangle()
        if rect is None:
            self.warn('Please select a rectangle in the list first.')
            return

        # Read the new values
        numbers = self.read_rectangle()
        if numbers is None:
            return

        # Update the stored values and the rectangle on the canvas
        rect['x'], rect['y'], rect['width'], rect['height'] = numbers
        rect['item'].setRect(*numbers)

        self.clear_mesh()
        self.refresh_item_list()

    def triangulate_items(self):
        # Ask for the largest triangle area
        area, ok = QInputDialog.getDouble(self, 'Input mesh area', 'Largest area allowed for one triangle', 0.01, 0.0001, 10, 4)
        if not ok: 
            return

        # Remove the old mesh, then build the new one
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
