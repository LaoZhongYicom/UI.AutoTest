"""基于 OpenCV 的图片查找与点击。"""
import time

import cv2
import numpy as np
import uiautomation as auto

from utils.logger import get_logger

LOGGER = get_logger(__name__)

MIX_CONFIDENCE = 0.6


def _screenshot() -> np.ndarray:
    """截取整个桌面。"""
    bitmap = auto.Bitmap.FromControl(auto.GetRootControl())
    try:
        png = bytes(bitmap.ToBytes("png"))
    finally:
        bitmap.Release()
    return cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR)


def getPosition(target_path: str, source_path: str | None = None) -> list:
    """在源图（默认当前桌面截图）中查找目标图，返回 [left, top, right, bottom, confidence]。"""
    template = cv2.imread(target_path)
    if template is None:
        raise FileNotFoundError(f"[error] 目标图片不存在或无法读取: {target_path}")
    source = cv2.imread(source_path) if source_path else _screenshot()
    if source is None:
        raise FileNotFoundError(f"[error] 源图片不存在或无法读取: {source_path}")

    result = cv2.matchTemplate(source, template, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(result)
    template_h, template_w = template.shape[:2]
    left, top = max_loc
    confidence = float(max_val) if np.isfinite(max_val) else 0.0
    res = [left, top, left + template_w, top + template_h, confidence]
    if res[4] < MIX_CONFIDENCE:
        LOGGER.warning(f"[warn] 截图区域可信度太低{res[4]:.3f},请检查")
    return res

def click_by_image(target_path: str, source_path: str | None = None,
                   dx: int | None = None, dy: int | None = None, click_type: int = 0, wait_time: float = 1):
    """
    通过图片点击 点击类型 0 单击 1双击 TODO
    """
    time.sleep(wait_time)
    res = getPosition(target_path, source_path)
    if dx is None:
        x = int((res[0] + res[2]) / 2)
    else:
        x = (res[0] if (dx >= 0) else res[2]) + dx
    if dy is None:
        y = int((res[1] + res[3]) / 2)
    else:
        y = (res[1] if (dy >= 0) else res[3]) + dy
    auto.MoveTo(x, y)
    if int(click_type) == 0:
        auto.Click(x, y)
    else:
        auto.Click(x, y, 0.05)
        auto.Click(x, y)
