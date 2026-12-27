import xml.etree.ElementTree as ET


class XmlSolver:
    def __init__(self):
        self.mesh = None

    def read_xml_file(self, filename):
        tree = ET.parse(filename)
        root = tree.getroot()

        # Read the vertices
        vertices_w_m = []
        vertices_elem = root.find("Vertices")
        for vertex_elem in vertices_elem.findall("Vertex"):
            x = float(vertex_elem.find("X").text)
            y = float(vertex_elem.find("Y").text)
            material = vertex_elem.find("Material").text
            if material == 'None':
                material = None
            vertices_w_m.append({'vertex': [x, y], 'material': material})

        # Read the segments
        segments = []
        segments_elem = root.find("Segments")
        for segment_elem in segments_elem.findall("Segment"):
            start = int(segment_elem.find("Start").text)
            end = int(segment_elem.find("End").text)
            segments.append([start, end])

        # Read the triangles
        triangles = []
        triangles_elem = root.find("Triangles")
        for triangle_elem in triangles_elem.findall("Triangle"):
            v1 = int(triangle_elem.find("Vertex1").text)
            v2 = int(triangle_elem.find("Vertex2").text)
            v3 = int(triangle_elem.find("Vertex3").text)
            triangles.append([v1, v2, v3])

        self.mesh = {'vertices_w_m': vertices_w_m, 'segments': segments, 'triangles': triangles}

    def solve(self):
        # Solving is not implemented. The plan was an electromagnetic finite element simulation with FEniCS
        raise NotImplementedError('The solver is not implemented yet.')
