"""菜单按拦截、复制按焦点、冲突按检测、定位按锚点、删除按确认、快捷键按作用域。

初始版本仅保留契约，具体行为在这里实现。
"""

DEFAULT_MENU_ITEMS = ("复制", "粘贴", "删除", "属性")


def ctx_custom_intercept(event: object) -> dict:
    """拦截浏览器默认右键菜单，返回自定义菜单的打开决策。

    - 只有 ``contextmenu`` 事件里、且目标属于可交互列表项时才接管；
    - 非列表区域不拦截，让浏览器默认行为继续生效。
    """
    event_type = _field(event, "type", "")
    target = _field(event, "target", "")
    list_item = _field(event, "listItem", False)
    if event_type != "contextmenu":
        return {"intercepted": False, "reason": "非右键事件", "target": target}
    if not list_item:
        return {"intercepted": False, "reason": "目标不是列表项", "target": target}
    return {
        "intercepted": True,
        "reason": "自定义拦截",
        "target": target,
        "menuItems": list(DEFAULT_MENU_ITEMS),
        "preventDefault": True,
    }


def ctx_focus_copy(state: object) -> dict:
    """按焦点决定 Ctrl+C 复制什么：输入框内复制选中文本，否则复制列表项。"""
    ctrl_c = _field(state, "ctrlC", False)
    in_input = _field(state, "inInput", False)
    selection = _field(state, "selection", "")
    list_item = _field(state, "listItem", "")

    if not ctrl_c:
        return {"handled": False, "reason": "非复制快捷键", "copied": None}
    if in_input:
        copied = selection
        return {
            "handled": True,
            "reason": "焦点在输入框，复制选中文本",
            "copied": copied,
            "wholeCell": False,
        }
    copied = list_item if list_item else selection
    return {
        "handled": True,
        "reason": "焦点在单元格，复制列表项",
        "copied": copied,
        "wholeCell": bool(list_item),
    }


def ctx_conflict_check(binding: object) -> dict:
    """注册快捷键前检测冲突，系统截图键冲突时给出提示而不是静默覆盖。"""
    combo = _field(binding, "combo", "")
    system = _field(binding, "systemCombo", "")
    custom = _field(binding, "customCombo", "")

    if not (combo == system or combo == custom):
        return {
            "conflict": False,
            "combo": combo,
            "message": "",
            "action": "register",
        }
    if combo == system:
        return {
            "conflict": True,
            "combo": combo,
            "message": "与系统截图键冲突，请更换组合键",
            "action": "warn",
        }
    return {
        "conflict": True,
        "combo": combo,
        "message": "与自定义快捷键冲突，请确认覆盖",
        "action": "confirm",
    }


def ctx_anchor_follow(state: object) -> dict:
    """右键菜单打开后跟随锚点移动，页面滚动时按偏移重新定位。"""
    anchor_x = _field(state, "anchorX", 0)
    anchor_y = _field(state, "anchorY", 0)
    scroll_x = _field(state, "scrollX", 0)
    scroll_y = _field(state, "scrollY", 0)
    offset_x = _field(state, "offsetX", 0)
    offset_y = _field(state, "offsetY", 0)

    x = anchor_x - scroll_x + offset_x
    y = anchor_y - scroll_y + offset_y
    return {
        "x": x,
        "y": y,
        "followAnchor": True,
        "anchor": {"x": anchor_x, "y": anchor_y},
        "scroll": {"x": scroll_x, "y": scroll_y},
    }


def ctx_delete_confirm(action: object) -> dict:
    """删除操作必须二次确认，未确认前不执行。"""
    confirmed = _field(action, "confirmed", False)
    item = _field(action, "item", "")
    return {
        "requiresConfirm": True,
        "confirmed": bool(confirmed),
        "executed": bool(confirmed),
        "item": item,
        "dialog": None if confirmed else {"title": "删除确认", "target": item},
    }


def ctx_scope_restore(scope: object) -> dict:
    """自定义快捷键按作用域注册与恢复，离开作用域时恢复原快捷键。"""
    name = _field(scope, "name", "")
    active = _field(scope, "active", False)
    custom = _field(scope, "customCombo", "")
    previous = _field(scope, "previousCombo", "")
    return {
        "scope": name,
        "active": bool(active),
        "binding": custom if active else previous,
        "restored": not active,
        "previous": previous,
    }


def load_ctxmenu(config: object = None) -> dict:
    """加载菜单配置；无配置时使用默认菜单。"""
    config = config if isinstance(config, dict) else {}
    items = config.get("items", list(DEFAULT_MENU_ITEMS))
    return {"items": list(items), "loaded": True, "count": len(items)}


def build_ctxmenu(config: object = None) -> dict:
    """根据配置构建菜单模型，补齐默认项与交互能力。"""
    config = config if isinstance(config, dict) else {}
    items = list(config.get("items", DEFAULT_MENU_ITEMS))
    capabilities = {
        "intercept": True,
        "focusCopy": True,
        "conflictCheck": True,
        "anchorFollow": True,
        "deleteConfirm": True,
        "scopeRestore": True,
    }
    return {"items": items, "capabilities": capabilities, "built": True}


def render_ctxmenu(model: object = None) -> dict:
    """渲染菜单为可视结构，删除项显式标注需要确认。"""
    model = model if isinstance(model, dict) else {}
    items = list(model.get("items", DEFAULT_MENU_ITEMS))
    rows = [
        {"label": item, "requiresConfirm": item == "删除"}
        for item in items
    ]
    return {"rendered": True, "rows": rows, "count": len(rows)}


def validate_ctxmenu(model: object = None) -> dict:
    """校验菜单模型：拦截、复制、冲突、定位、删除、作用域六项能力齐全。"""
    model = model if isinstance(model, dict) else {}
    capabilities = model.get("capabilities", {})
    required = ("intercept", "focusCopy", "conflictCheck",
                "anchorFollow", "deleteConfirm", "scopeRestore")
    missing = [key for key in required if not capabilities.get(key)]
    return {
        "valid": not missing,
        "missing": missing,
        "checked": len(required),
    }


def metrics_ctxmenu(model: object = None) -> dict:
    """统计菜单规模指标。"""
    model = model if isinstance(model, dict) else {}
    items = list(model.get("items", DEFAULT_MENU_ITEMS))
    has_delete = "删除" in items
    return {
        "itemCount": len(items),
        "hasDelete": has_delete,
        "hasDeleteConfirm": has_delete,
        "labels": list(items),
    }


def audit_ctxmenu(events: object = None) -> dict:
    """审计操作流水，标出未确认的删除与未检测的冲突。"""
    events = events if isinstance(events, list) else []
    problems = []
    for event in events:
        kind = _field(event, "kind", "")
        if kind == "delete" and not _field(event, "confirmed", False):
            problems.append({"kind": kind, "issue": "删除未经二次确认"})
        elif kind == "shortcut" and not _field(event, "conflictChecked", False):
            problems.append({"kind": kind, "issue": "快捷键冲突未检测"})
    return {"audited": len(events), "problems": problems, "clean": not problems}


def fallback_ctxmenu(error: object = None) -> dict:
    """出错时回退到安全默认：拦截默认菜单并保留删除确认。"""
    return {
        "fallback": True,
        "reason": str(error) if error is not None else "",
        "items": list(DEFAULT_MENU_ITEMS),
        "deleteConfirm": True,
    }


def determinism_ctxmenu(seed: int = 0) -> dict:
    """给定种子生成稳定菜单顺序，保证可复现。"""
    items = list(DEFAULT_MENU_ITEMS)
    offset = int(seed) % len(items) if items else 0
    ordered = items[offset:] + items[:offset]
    return {"seed": seed, "items": ordered, "stable": True}


def replay_ctxmenu(log: object = None) -> dict:
    """回放操作日志，返回事件序列摘要。"""
    log = log if isinstance(log, list) else []
    kinds = [_field(event, "kind", "") for event in log]
    return {
        "replayed": len(log),
        "kinds": kinds,
        "ok": all(_field(event, "ok", True) for event in log),
    }


def _field(obj, name, default):
    """同时支持 dict、对象属性与 __getitem__ 的取值。"""
    if isinstance(obj, dict):
        return obj.get(name, default)
    value = getattr(obj, name, default)
    if value is default:
        try:
            return obj[name]
        except (KeyError, TypeError, IndexError):
            return default
    return value
