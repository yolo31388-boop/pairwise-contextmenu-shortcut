import pytest
import desktop.ctxmenu as mod

CASES = [
    ("ctx_custom_intercept", (1,)),
    ("ctx_focus_copy", (1,)),
    ("ctx_conflict_check", (1,)),
    ("ctx_anchor_follow", (1,)),
    ("ctx_delete_confirm", (1,)),
    ("ctx_scope_restore", (1,)),
    ("load_ctxmenu", (1,)),
    ("build_ctxmenu", (1,)),
    ("render_ctxmenu", (1,)),
    ("validate_ctxmenu", (1,)),
    ("metrics_ctxmenu", (1,)),
    ("audit_ctxmenu", (1,)),
    ("fallback_ctxmenu", (1,)),
    ("determinism_ctxmenu", (1,)),
    ("replay_ctxmenu", (1,)),
]

@pytest.mark.parametrize("fn_name,args", CASES)
def test_contract(fn_name, args):
    fn = getattr(mod, fn_name)
    assert fn(*args) is not None
