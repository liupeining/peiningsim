class ClosedShape:

    @classmethod
    def add_closed_shape(cls, segments, closed_shapes):
        # Copy the list, so the polygon keeps its sides if the caller clears it later
        closed_shapes.append({'segments': list(segments)})

    @classmethod
    def connected_segments(cls, segments, start):
        # Find all lines connected to start, directly or through other lines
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

        # A closed shape has at least 3 points
        if len(segments) < 3:
            return False

        # Count how often each point appears
        point_count = {}
        for segment in segments:
            p1, p2 = segment
            point_count[p1] = point_count.get(p1, 0) + 1
            point_count[p2] = point_count.get(p2, 0) + 1

        # If a point appears an odd number of times, the shape is not closed
        for point, count in point_count.items():

            #print("point:", point)
            #print("count:", count)

            if count != 2:
                return False
        return True
