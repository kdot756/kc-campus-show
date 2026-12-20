"""Convert between the original action frames and the revised dialogue timing."""
from bisect import bisect_right


class FrameMap:
    def __init__(self, anchors):
        self.old, self.new = zip(*anchors)
        if len(self.old) < 2 or any(b <= a for values in (self.old,self.new)
                                    for a,b in zip(values,values[1:])):
            raise ValueError("The original and revised timeline anchors must increase.")

    def mapped(self, frame):
        index = max(0,min(bisect_right(self.old,frame)-1,len(self.old)-2))
        first,last = self.old[index:index+2]
        a,b = self.new[index:index+2]
        return a + (frame-first) * (b-a) / (last-first)

    def __call__(self, frame):
        return round(self.mapped(frame))


def stretch_line(anchors, old_start, old_end, new_start, new_end, hold_tail):
    """Add time before a protected beat without stretching its physical action."""
    anchors[old_start] = new_start
    if hold_tail and new_end-new_start != old_end-old_start:
        assert hold_tail < old_end-old_start
        anchors[old_end-hold_tail] = new_end-hold_tail
    anchors[old_end] = new_end
