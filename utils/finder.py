import uiautomation as auto
import time


class ElementNotFound(Exception):
    """元素查找失败。"""

def visible(control) -> bool:
    """控件是否已布局且可见（宽高非 0）。对应原 filter_hidden_elements。"""
    try:
        rect = control.BoundingRectangle
        return rect.width() > 0 and rect.height() > 0
    except Exception:
        return False

class Finder:
    # 常用配置
    MAX_RETRY_TIMES = 10
    SEARCH_DEPTH = 10
    CHECK_INTERVAL = 0.05

    # 只用于日志/遍历控制，不参与控件属性比较
    META_KEYS = {"Description", "decription", "searchDepth"}

    def __init__(self):
        self.main_window:auto.Control = None

    def get_main_window(self, window_name:str=None):
        self.main_window = auto.WindowControl(searchDepth=1,RegexName=f".*{window_name}.*")

    def get_top_window(self)-> auto.Control:
        foreground_win = auto.GetForegroundControl()
        if not foreground_win:
            raise Exception("未找到前台窗口")
        return  foreground_win
    
    @classmethod
    def _match(cls, control:auto.Control, criteria:dict)-> bool:
        """所有条件都满足才算命中。"""
        for key, value in criteria.items():
            if key in cls.META_KEYS:
                continue
            # ControlType 写的是 "SplitButton"，控件属性是 "SplitButtonControl"
            # 值是 list 时表示任选其一，例如 ["Window", "Text"]
            if key == "ControlType":
                values = value if isinstance(value, (list, tuple)) else (value,)
                if control.ControlTypeName not in {f"{item}Control" for item in values}:
                    return False
                continue
            if getattr(control, key, None) != value:
                return False
        return True

    def get_element(self, parent:auto.Control|None=None, property:dict=None, find_all=False, depth: int = None)-> auto.Control|list[auto.Control]:
        parent = parent or self.get_top_window()
        criteria = property or {}
        depth = self.SEARCH_DEPTH if depth is None else depth
        if not any(key not in self.META_KEYS for key in criteria):
            raise ValueError(f"查找条件为空: {criteria}")
        result = []

        def walk(node:auto.Control, level:int)-> bool:
            if level >= depth:
                return False
            for child in node.GetChildren():
                if self._match(child, criteria):
                    result.append(child)
                    if not find_all:
                        return True
                if walk(child, level + 1):
                    return True
            return False

        walk(parent, 0)
        return result if find_all else (result[0] if result else None)

    def find_one(self, property:dict, parent:auto.Control|None=None,
                 depth:int=None, timeout:float=0.0, interval:float=None)-> auto.Control|None:
        """轮询直到找到或超时。timeout=0 只查一次。"""
        interval = self.CHECK_INTERVAL if interval is None else interval
        deadline = time.monotonic() + timeout
        while True:
            element = self.get_element(parent=parent, property=property, depth=depth)
            if element is not None:
                return element
            if time.monotonic() >= deadline:
                return None
            time.sleep(interval)

    def wait_gone(self, property:dict, parent:auto.Control|None=None,
                  depth:int=None, timeout:float=5.0, interval:float=None)-> bool:
        """轮询直到元素消失。True=已消失，False=超时仍在。"""
        interval = self.CHECK_INTERVAL if interval is None else interval
        deadline = time.monotonic() + timeout
        while True:
            if self.get_element(parent=parent, property=property, depth=depth) is None:
                return True
            if time.monotonic() >= deadline:
                return False
            time.sleep(interval)

    def sibling(self, element:auto.Control, offset:int=1, skip_hidden:bool=True)-> auto.Control:
        """取后续兄弟控件，默认跳过不可见的。对应原 Get Sibling Control。"""
        index = 0
        current = element
        while index < offset:
            current = current.GetNextSiblingControl()
            if current is None:
                raise ElementNotFound(f"[兄弟节点不存在] offset={offset}")
            if skip_hidden and not visible(current):
                continue
            index += 1
        return current