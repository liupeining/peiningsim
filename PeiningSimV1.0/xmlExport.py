# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

class XmlExport:
    def __init__(self):
        self.xml_root = ET.Element("root")

    def add_material(self, material_name, density, conductivity):
        material = ET.SubElement(self.xml_root, "Material")
        name = ET.SubElement(material, "Name")
        name.text = material_name
        dens = ET.SubElement(material, "Density")
        dens.text = str(density)
        cond = ET.SubElement(material, "Conductivity")
        cond.text = str(conductivity)

    def add_rect(self, x, y, width, height, material_name):
        rect = ET.SubElement(self.xml_root, "Rect")
        pos_x = ET.SubElement(rect, "PosX")
        pos_x.text = str(x)
        pos_y = ET.SubElement(rect, "PosY")
        pos_y.text = str(y)
        w = ET.SubElement(rect, "Width")
        w.text = str(width)
        h = ET.SubElement(rect, "Height")
        h.text = str(height)
        mat = ET.SubElement(rect, "Material")
        mat.text = material_name

    def add_line(self, start_x, start_y, end_x, end_y, material_name):
        line = ET.SubElement(self.xml_root, "Line")
        s_x = ET.SubElement(line, "StartX")
        s_x.text = str(start_x)
        s_y = ET.SubElement(line, "StartY")
        s_y.text = str(start_y)
        e_x = ET.SubElement(line, "EndX")
        e_x.text = str(end_x)
        e_y = ET.SubElement(line, "EndY")
        e_y.text = str(end_y)
        mat = ET.SubElement(line, "Material")
        mat.text = material_name

    def export_to_xml(self, file_name):
        tree = ET.ElementTree(self.xml_root)
        tree.write(file_name)
