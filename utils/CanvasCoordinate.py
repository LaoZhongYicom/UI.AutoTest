from robot.api import logger
from robot.api.deco import keyword
import uiautomation as auto
from MouseEvent import MouseEvent
import re
import time

mouse = MouseEvent()

# 抠数字的正则
_NUMBER_RE = re.compile(r"[-+]?\d+(?:\.\d+)?")

def _move_mouse(dx:float|str, dy:float|str):
    auto.MoveTo(int(dx),int(dy),waitTime=0.5)

def _extract_numbers(text:str)->list:
    """从文本中抠出所有数值。"""
    return [float(item) for item in _NUMBER_RE.findall(text or "")]

def _read_numbers(control:auto.Control)->list:
    """
    先读取Name的值，抠不出数字再读Value的值
    """
    try:
        numbers = _extract_numbers(control.Name)
    except Exception:
        numbers = []
    if numbers:
        return numbers
    try:
        value = mouse.get_element_property_value(control)
    except Exception:
        return []
    if isinstance(value, (int, float)):
        return [float(value)]
    if value is not None:
        return _extract_numbers(str(value))
    return []

def _read_canvas_xy(TextX:auto.Control, TextY:auto.Control)->list:
    numbers_x = _read_numbers(TextX)
    # 未传 TextY、传入同一个控件、或单个控件里就带两个数值时，都只从这一处取值
    if TextY is None or TextX is TextY or len(numbers_x) >= 2:
        if len(numbers_x) < 2:
            raise Exception(f"[绘图区坐标解析失败]需要两个数值，实际读取: {numbers_x}；")
        return numbers_x[0], numbers_x[1]
    numbers_y = _read_numbers(TextY)
    if not numbers_x or not numbers_y:
        raise Exception(f"[绘图区坐标解析失败]X={numbers_x} Y={numbers_y}")
    return numbers_x[0], numbers_y[0]

def _move_mouse_return_position(dx:float|str, dy:float|str, TextX:auto.Control, TextY:auto.Control):
    _move_mouse(dx, dy)
    reslut = list(_read_canvas_xy(TextX, TextY))
    return reslut

def mm_to_pixel(transform:dict, coordinates):
    """
    可传list或嵌套list
    """
    ox, oy = transform["origin"]
    rx, ry = transform["ratioX"], transform["ratioY"]
    # [x, y] 里是两个数值 -> 单点
    is_pair = (
        isinstance(coordinates, list)
        and len(coordinates) == 2
        and all(isinstance(v, (int, float, str)) and not isinstance(v, bool) for v in coordinates)
    )
    if is_pair:
        return [round(ox + rx * float(coordinates[0])), round(oy + ry * float(coordinates[1]))]
    # 其余按列表逐项换算，保持原有层级
    if isinstance(coordinates, list):
        return [mm_to_pixel(transform, item) for item in coordinates]
    raise ValueError(f"[mm_to_pixel]坐标格式不正确: {coordinates!r}")

def find_canvas_xy_text(parent:auto.Control, search_depth:int=20)->auto.Control:
    #此方法用于找XY控件，可以不用
    candidates = mouse.get_element_in_control(
        parent=parent,
        property={"ControlType":"Text","searchDepth":str(search_depth)},
        find_all=True
    ) or []
    matched = []
    details = []
    for control in candidates:
        try:
            name = control.Name or ""
        except Exception:
            name = ""
        numbers = _read_numbers(control)
        details.append(f"{name!r}->{numbers}")
        if len(numbers) >= 2:
            matched.append((0 if ("X" in name and "Y" in name) else 1, control, name))
    if not matched:
        raise Exception(f"[未找到绘图区坐标控件]候选文本: {details}")
    matched.sort(key=lambda item: item[0])
    name = matched[0][2]
    return matched[0][1]

@keyword("标定绘图区域")
def get_canvas_transform(TextX:auto.Control, TextY:auto.Control=None, interval_length:int=20)->dict:
    start_point = [x // 2 for x in auto.GetScreenSize()]
    end_point = [x+interval_length for x in start_point]
    start_point_canvas = _move_mouse_return_position(*start_point, TextX, TextY)
    end_point_canvas = _move_mouse_return_position(*end_point, TextX, TextY)

    ratioX = abs((start_point[0]-end_point[0])/(start_point_canvas[0]-end_point_canvas[0]))
    # 屏幕 Y 向下增大、绘图区 Y 向上增大，这里必须保留负号，否则 Y 轴方向会画反
    ratioY = (start_point[1]-end_point[1])/(start_point_canvas[1]-end_point_canvas[1])
    origin = [
        start_point[0] - ratioX * start_point_canvas[0],
        start_point[1] - ratioY * start_point_canvas[1],
    ]
    one_pixel_mm = 1.0 / abs(ratioX)
    reslut = {
        "ratioX": ratioX,
        "ratioY": ratioY,
        "origin": origin,
        "one_pixel_mm": one_pixel_mm
    }
    return reslut