"""Click through the app the way a user would. Run with: python -m pytest"""
import os
import sys
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'PeiningSimV1.0'))

import numpy as np
import pytest
from PyQt5.QtWidgets import (QApplication, QDialog, QFileDialog, QGraphicsLineItem, QGraphicsPolygonItem,
                             QInputDialog, QMessageBox)

import drawer as drawer_module
from drawer import RectangleDrawer
from xmlSolver import XmlSolver


@pytest.fixture(scope='session')
def qapp():
    yield QApplication.instance() or QApplication([])


@pytest.fixture
def messages(monkeypatch):
    shown = []
    monkeypatch.setattr(QMessageBox, 'warning', lambda parent, title, text: shown.append(text))
    monkeypatch.setattr(QMessageBox, 'information', lambda parent, title, text: shown.append(text))
    return shown


@pytest.fixture
def window(qapp, messages):
    window = RectangleDrawer()
    yield window
    window.close()


def fill(window, *values):
    ui = window.drawer
    for edit, value in zip((ui.x_edit, ui.y_edit, ui.width_edit, ui.height_edit), values):
        edit.setText(str(value))


def rectangle(window, *values):
    fill(window, *values)
    window.drawer.draw_button.click()


def line(window, *values):
    fill(window, *values)
    window.drawer.line_button.click()


def triangle_shape(window, x=0):
    line(window, x, 0, x + 4, 0)
    line(window, x + 4, 0, x + 4, 3)
    line(window, x + 4, 3, x, 0)


def names(window):
    items = window.drawer.item_list
    return [items.item(i).text() for i in range(items.count())]


def select(window, prefix):
    window.drawer.item_list.setCurrentRow(next(i for i, name in enumerate(names(window)) if name.startswith(prefix)))


def triangulate(window, monkeypatch, area=0.5):
    monkeypatch.setattr(QInputDialog, 'getDouble', lambda *args: (area, True))
    window.drawer.triangulate_button.click()
    return window.mesh


def mesh_area(mesh):
    a, b, c = (mesh['vertices'][mesh['triangles'][:, i]] for i in range(3))
    return abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]).sum() / 2


def add_material(window, monkeypatch, name):
    def answer(dialog):
        dialog.material_input.setText(name)
        return QDialog.Accepted
    monkeypatch.setattr(drawer_module.AddMaterialDialog, 'exec_', answer)
    window.drawer.mat_button.click()


@pytest.mark.parametrize('values', [('', '', '', ''), ('abc', 0, 1, 1), ('nan', 0, 1, 1), (0, 0, 0, 1), (0, 0, -1, 1)])
def test_invalid_rectangle_shows_a_message(window, messages, values):
    rectangle(window, *values)
    assert len(messages) == 1 and not window.drawer.rectangles


def test_every_button_is_safe_on_an_empty_canvas(window, messages, monkeypatch):
    monkeypatch.setattr(QFileDialog, 'getOpenFileName', lambda *args: ('', ''))
    triangulate(window, monkeypatch)
    ui = window.drawer
    for button in (ui.draw_button, ui.line_button, ui.delete_button, ui.change_button, ui.mat_button,
                   ui.export_button, ui.solve_button):
        button.click()
    assert messages


def test_change_and_delete_rectangle(window):
    rectangle(window, 0, 0, 4, 2)
    select(window, 'Rectangle 1')
    fill(window, 1, 1, 5, 3)
    window.drawer.change_button.click()
    item = window.drawer.rectangles[0]['item']
    assert item.rect().getRect() == (1, 1, 5, 3)
    window.drawer.delete_button.click()
    assert not names(window) and item.scene() is None


def test_changing_a_line_shows_a_message(window, messages):
    line(window, 0, 0, 1, 1)
    select(window, 'Line 1')
    window.drawer.change_button.click()
    assert len(messages) == 1


def test_polygon_keeps_its_sides_and_ignores_unfinished_lines(window):
    line(window, 10, 10, 11, 11)
    triangle_shape(window)
    assert [len(shape['segments']) for shape in window.drawer.closed_shapes] == [3]
    assert 'Polygon 1: 3 sides' in names(window)


def test_delete_polygon_and_reopen_when_a_side_is_deleted(window):
    triangle_shape(window)
    select(window, 'Line 1')
    window.drawer.delete_button.click()
    assert not window.drawer.closed_shapes and len(window.drawer.lines) == 2
    line(window, 0, 0, 4, 0)
    assert len(window.drawer.closed_shapes) == 1
    select(window, 'Polygon 1')
    window.drawer.delete_button.click()
    assert not names(window)


def test_mesh_covers_the_shapes_and_is_replaced(window, monkeypatch):
    rectangle(window, 0, 0, 4, 2)
    triangle_shape(window, x=10)
    first = triangulate(window, monkeypatch)
    assert mesh_area(first) == pytest.approx(4 * 2 + 4 * 3 / 2)
    second = triangulate(window, monkeypatch)
    assert len(first['triangles']) == len(second['triangles'])
    drawn = [item for item in window.drawer.plot_widget.items() if isinstance(item, QGraphicsPolygonItem)]
    assert len(drawn) == len(second['triangles'])
    assert len([i for i in window.drawer.plot_widget.items() if isinstance(i, QGraphicsLineItem)
                and any(i is line['item'] for line in window.drawer.lines)]) == 3


def test_touching_rectangles_share_vertices(window, monkeypatch):
    for x in (0, 4, 8):
        rectangle(window, x, 0, 4, 2)
    mesh = triangulate(window, monkeypatch)
    assert mesh_area(mesh) == pytest.approx(24)
    assert len(np.unique(mesh['vertices'], axis=0)) == len(mesh['vertices'])


def test_open_lines_do_not_make_a_mesh(window, messages, monkeypatch):
    line(window, 0, 0, 4, 0)
    line(window, 4, 0, 4, 3)
    assert triangulate(window, monkeypatch) is None and len(messages) == 1


def test_changing_shapes_removes_the_old_mesh(window, monkeypatch):
    rectangle(window, 0, 0, 4, 2)
    triangulate(window, monkeypatch)
    rectangle(window, 5, 0, 1, 1)
    assert window.mesh is None and not window.mesh_items


def test_materials_survive_a_new_mesh_and_an_export(window, messages, monkeypatch, tmp_path):
    rectangle(window, 0, 0, 4, 2)
    rectangle(window, 10, 0, 4, 2)
    select(window, 'Rectangle 1')
    add_material(window, monkeypatch, 'copper')
    assert 'copper' in names(window)[0]
    triangulate(window, monkeypatch)
    triangulate(window, monkeypatch, area=0.2)

    path = str(tmp_path / 'mesh.xml')
    monkeypatch.setattr(QFileDialog, 'getSaveFileName', lambda *args: (path, ''))
    window.drawer.export_button.click()
    solver = XmlSolver()
    solver.read_xml_file(path)
    for vertex in solver.mesh['vertices_w_m']:
        assert vertex['material'] == ('copper' if vertex['vertex'][0] <= 4 else None)
    assert solver.mesh['triangles'] == window.mesh['triangles'].tolist()

    monkeypatch.setattr(QFileDialog, 'getOpenFileName', lambda *args: (path, ''))
    window.drawer.solve_button.click()
    assert 'not implemented' in messages[-1]


@pytest.mark.parametrize('content', ['', 'not xml', '<Mesh/>'])
def test_solve_rejects_other_files(window, messages, monkeypatch, tmp_path, content):
    path = tmp_path / 'other.xml'
    path.write_text(content)
    monkeypatch.setattr(QFileDialog, 'getOpenFileName', lambda *args: (str(path), ''))
    window.drawer.solve_button.click()
    assert messages == ['This file is not a mesh exported by PeiningSim.']
