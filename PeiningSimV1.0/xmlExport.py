import xml.etree.ElementTree as ET


# Example
# xml_exporter = XmlExport(mesh)
# xml_exporter.export_mesh_to_xml("mesh.xml")

class XmlExport:
    def __init__(self, mesh):
        self.mesh = mesh

    def export_mesh_to_xml(self, filename):
        # Create the root element
        root = ET.Element("Mesh")

        # Add the vertices
        vertices_elem = ET.SubElement(root, "Vertices")
        for vertex_data in self.mesh['vertices_w_m']:
            vertex = vertex_data['vertex']
            material = vertex_data['material']
            vertex_elem = ET.SubElement(vertices_elem, "Vertex")
            ET.SubElement(vertex_elem, "X").text = str(vertex[0])
            ET.SubElement(vertex_elem, "Y").text = str(vertex[1])
            ET.SubElement(vertex_elem, "Material").text = str(material)

        # Add the segments
        segments_elem = ET.SubElement(root, "Segments")
        for segment in self.mesh['segments']:
            segment_elem = ET.SubElement(segments_elem, "Segment")
            ET.SubElement(segment_elem, "Start").text = str(segment[0])
            ET.SubElement(segment_elem, "End").text = str(segment[1])

        # Add the triangles
        triangles_elem = ET.SubElement(root, "Triangles")
        for triangle in self.mesh['triangles']:
            triangle_elem = ET.SubElement(triangles_elem, "Triangle")
            ET.SubElement(triangle_elem, "Vertex1").text = str(triangle[0])
            ET.SubElement(triangle_elem, "Vertex2").text = str(triangle[1])
            ET.SubElement(triangle_elem, "Vertex3").text = str(triangle[2])

        # Create the XML document
        xml_tree = ET.ElementTree(root)

        # Write it to the file
        xml_tree.write(filename, encoding="utf-8", xml_declaration=True)
