class ClosedShape:

    @classmethod
    def add_closed_shape(cls, segments, closed_shapes):
        # 复制一份线段列表，避免调用者之后清空列表时丢失多边形的边
        closed_shapes.append({'segments': list(segments)})

    @classmethod
    def connected_segments(cls, segments, start):
        # 找出与 start 直接或间接相连的所有线段
        connected = [start]
        points = set(start)
        remaining = [segment for segment in segments if segment is not start]
        found = True
        while found:
            found = False
            for segment in remaining:
                if points & set(segment):
                    connected.append(segment)
                    points |= set(segment)
                    remaining.remove(segment)
                    found = True
                    break
        return connected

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
