from pyqtgraph.Point import Point


class ClosedShape:

    @classmethod
    #待完成：记得删除线段时也要从closed_line里删除对应的线段。
    def add_closed_shape(cls, segments, closed_shapes):
        name = f'Polygon {len(closed_shapes) + 1}'
        polygon = {'name': name, 'segments': segments}
        closed_shapes.append(polygon)

    @classmethod
    def is_closed_shape(cls, segments):

        # 检查多边形的点数，如果小于3个则不是封闭图形
        if len(segments) < 3:
            return False

        # 记录每个点出现的次数
        point_count = {}
        for segment in segments:
            p1, p2 = segment
            point_count[p1] = point_count.get(p1, 0) + 1
            point_count[p2] = point_count.get(p2, 0) + 1

        # 检查每个点出现的次数，如果不是偶数则不是封闭图形
        for point, count in point_count.items():

            #--测试--
            #print("point:", point)
            #print("count:", count)

            if count != 2:
                return False
        return True
