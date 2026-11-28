import uiautomation as auto

def _pattern(element, pattern_id, name):
    """取 pattern，不支持时给出可读错误，而不是 NoneType.AttributeError"""
    pattern = element.GetPattern(pattern_id)
    if pattern is None:
        raise Exception(f"[不支持{name}]{element.Name}-{element.AutomationId}-{element.ControlTypeName}")
    return pattern

def set_value(element: auto.Control, value: str) -> auto.Control:
    _pattern(element, auto.PatternId.ValuePattern, "ValuePattern").SetValue(value)
    return element

def get_value(element: auto.Control) -> str:
    return _pattern(element, auto.PatternId.ValuePattern, "ValuePattern").Value

def set_checkbox_state( element: auto.Control, state:int|None = 1) -> None:
    """state: 0/False=未选中  1/True=选中（三态控件由 SetToggleState 内部循环处理）"""
    if state is None:
        return element
    pattern = _pattern(element, auto.PatternId.TogglePattern, "TogglePattern")
    if not pattern.SetToggleState(state):
        raise Exception(
            f"[复选框状态设置失败]{element.Name}-{element.AutomationId}: "
            f"期望={state} 实际={pattern.ToggleState}"
        )
    return element

def set_comboBox_state(element: auto.Control, type:int = 0) -> None:
    """type: 0=展开 1=折叠（保留旧参数名以兼容 Robot 调用）"""
    pattern = _pattern(element, auto.PatternId.ExpandCollapsePattern, "ExpandCollapsePattern")
    pattern.Expand() if type == 0 else pattern.Collapse()
    return element