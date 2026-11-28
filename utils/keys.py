from __future__ import annotations

import time

import uiautomation as auto


def type_text(content: str, sleep: float = 0) -> None:
    if content is None:
        return
    auto.SendKeys("{Ctrl}A")
    auto.SendKeys(content)
    auto.SendKeys("{Tab}")
    if sleep:
        time.sleep(sleep)


def press(key: str, sleep: float = 0) -> None:
    auto.SendKeys(key)
    if sleep:
        time.sleep(sleep)