class AddMaterial:
    @classmethod
    def add_material(cls, selected_type, selected_id, drawer, mesh):
        # 获取用户选择的材料类型和材料ID
        material_type, material_id = cls.get_material_selection()
        
        # 遍历所有的节点，判断节点是否在用户选择的矩形或多边形内部
        for triangle in mesh['triangles']:
            p1 = mesh['vertices'][triangle[0]]
            p2 = mesh['vertices'][triangle[1]]
            p3 = mesh['vertices'][triangle[2]]
            polygon = QPolygonF([QPointF(p1[0], p1[1]),
                                 QPointF(p2[0], p2[1]),
                                 QPointF(p3[0], p3[1])])
            for item in drawer.items():
                if isinstance(item, (QGraphicsPolygonItem, QGraphicsRectItem)):
                    # 判断节点是否在该形状内部
                    if polygon.containsPoint(item.pos(), Qt.OddEvenFill):
                        # 如果该节点已经有了材料，则后赋给的材料能够覆盖之前的材料
                        if 'material' in item.data():
                            item.data()['material'] = {'id': material_id, 'type': material_type}
                        else:
                            item.setData({'material': {'id': material_id, 'type': material_type}})
        
        # 之后将这个三角形网格和对应的材料信息导出xml格式，这里可以稍后实现
        cls.export_to_xml(mesh, drawer)
    
    @staticmethod
    def get_material_selection():
        # 调用QInputDialog获取用户输入
        material_type, ok = QInputDialog.getText(None, 'Input material type', 'Please enter the material type')
        if not ok:
            material_type = 'default'
        material_id, ok = QInputDialog.getInt(None, 'Input material ID', 'Please enter the material ID')
        if not ok:
            material_id = 0
        return material_type, material_id
    
    @staticmethod
    def export_to_xml(mesh, drawer):
        # 将网格和对应的材料信息导出为xml格式，实现该方法
        pass
