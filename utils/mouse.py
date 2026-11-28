import uiautomation as auto
from enum import Enum

class Mouse:

    class CLICK_TYPE(Enum):
        CLICK = 1
        DOUBLE_CLICK = 2
        RIGHT_CLICK = 3

    def click_element(self, element:auto.Control|None=None, click_type:int=1, dx:int=0, dy:int=0,waitTime:float=0.5):
        """
            @param: click_type:点击类型  1[单击]    2[双击]     3[右击]
            @return: position
        """
        if element:
            position = self.get_position(element=element, dx=dx, dy=dy)
        else:
            position = (dx,dy)
        match click_type:
            case self.CLICK_TYPE.CLICK.value:
                auto.Click(position[0], position[1], waitTime=waitTime)
            case self.CLICK_TYPE.RIGHT_CLICK.value:
                auto.RightClick(position[0], position[1], waitTime)
            case self.CLICK_TYPE.DOUBLE_CLICK.value:
                auto.Click(position[0], position[1], 0.1)
                auto.Click(position[0], position[1], waitTime)
        return position
    def get_position(self, element:auto.Control, dx: int=0, dy: int=0)->tuple[int,int]:
        """
            元素中心 + (dx, dy) 偏移，纯计算，不移动鼠标。
        """
        rect = element.BoundingRectangle
        if rect.width() <= 0 or rect.height() <= 0:
            raise Exception(f"[元素不可点击]BoundingRectangle为空: {element}")
        return rect.left + rect.width() // 2 + dx, rect.top + rect.height() // 2 + dy
    
    def drag_drop(self, x1:int=0, y1:int=0, x2:int=0, y2:int=0, element:auto.Control|None=None)->bool:
        if element:
            position = self.get_position(element=element, dx=x1, dy=y1)
        else:
            position = (x1,y1)
        auto.DragDrop(position[0],position[1], x2, y2, moveSpeed=0.1)

    def wheel_element()->bool:
        pass
   