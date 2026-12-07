"""
Script Editor tab drag-to-reorder – find QmayaTabBar by class name walk.
"""

'''
# userSetup.py
from maya import cmds

def _enable_se_tab_drag():
    try:
        import scriptEditorTabDrag
        scriptEditorTabDrag.enable_script_editor_tab_drag(force=True)
    except Exception:
        pass

cmds.evalDeferred(_enable_se_tab_drag, lowestPriority=True)
'''

from maya import cmds, mel
from maya import OpenMayaUI as omui
import warnings

try:
    from PySide6 import QtWidgets, QtCore
    import shiboken6 as shiboken
except ImportError:
    from PySide2 import QtWidgets, QtCore
    import shiboken2 as shiboken


_connected_bar = None


def _alive(obj):
    try:
        return obj is not None and shiboken.isValid(obj)
    except Exception:
        return False


def _class_name(obj):
    try:
        return obj.metaObject().className()
    except Exception:
        return type(obj).__name__


def _find_executer_tabs_name():
    for tl in (cmds.lsUI(type="tabLayout", long=True) or []):
        try:
            sc  = cmds.tabLayout(tl, q=True, selectCommand=True) or ""
            ntc = cmds.tabLayout(tl, q=True, newTabCommand=True) or ""
            ctc = cmds.tabLayout(tl, q=True, closeTabCommand=True) or ""
            if ("selectCurrentExecuterControl" in sc
                    or "addExecuterTab" in ntc
                    or "removeExecuterTab" in ctc):
                return tl
        except Exception:
            continue
    return None


def _walk(obj, depth=0, max_depth=10):
    if not _alive(obj) or depth > max_depth:
        return
    yield obj
    try:
        kids = obj.children() or []
    except Exception:
        return
    for ch in kids:
        for x in _walk(ch, depth + 1, max_depth):
            yield x


def _bar_count(bar):
    try:
        return int(bar.count())
    except Exception:
        return -1


def _get_tab_bar():
    tabs_name = _find_executer_tabs_name()
    if not tabs_name:
        return None, None

    ptr = omui.MQtUtil.findControl(tabs_name)
    if not ptr:
        return tabs_name, None

    try:
        root = shiboken.wrapInstance(int(ptr), QtWidgets.QWidget)
    except Exception:
        return tabs_name, None

    if not _alive(root):
        return tabs_name, None

    try:
        n_children = int(cmds.tabLayout(tabs_name, q=True, numberOfChildren=True) or 0)
    except Exception:
        n_children = 0

    candidates = []

    for w in _walk(root):
        try:
            cn = _class_name(w)
        except Exception:
            continue
        # QmayaTabBar or any *TabBar*
        if "TabBar" not in cn:
            continue
        c = _bar_count(w)
        if c <= 0:
            continue
        candidates.append((c, w, cn))

    print("[ScriptEditorTabDrag] TabBar candidates under control:",
          [(cn, c) for c, w, cn in candidates])

    if not candidates:
        # Last resort: search the whole Script Editor window
        win = tabs_name.split("|")[0]
        wptr = omui.MQtUtil.findWindow(win) or omui.MQtUtil.findControl(win)
        if wptr:
            try:
                wroot = shiboken.wrapInstance(int(wptr), QtWidgets.QWidget)
            except Exception:
                wroot = None
            if _alive(wroot):
                for w in _walk(wroot):
                    try:
                        cn = _class_name(w)
                    except Exception:
                        continue
                    if "TabBar" not in cn:
                        continue
                    c = _bar_count(w)
                    if c <= 0:
                        continue
                    try:
                        vis = w.isVisible()
                    except Exception:
                        vis = False
                    candidates.append((c, w, cn + (" vis" if vis else "")))
                print("[ScriptEditorTabDrag] TabBar candidates under window:",
                      [(cn, c) for c, w, cn in candidates])

    if not candidates:
        return tabs_name, None

    # Prefer count == n_children or n_children+1 (the "+" button)
    preferred = []
    for c, w, cn in candidates:
        if n_children and (c == n_children or c == n_children + 1):
            preferred.append((c, w, cn))
    pool = preferred or candidates

    # Largest count wins (executer strip, not the tiny sidebar)
    pool.sort(key=lambda t: t[0], reverse=True)
    best = pool[0][1]
    return tabs_name, best


def _safe_disconnect(bar):
    if not _alive(bar):
        return
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        try:
            bar.tabMoved.disconnect(_on_tab_moved)
        except (RuntimeError, TypeError):
            pass


def _on_tab_moved(from_idx, to_idx):
    print("[ScriptEditorTabDrag] moved {} -> {}".format(from_idx, to_idx))
    try:
        mel.eval(
            "syncExecuterTabsAfterQtMove({}, {})".format(from_idx + 1, to_idx + 1)
        )
    except Exception as e:
        cmds.warning("syncExecuterTabsAfterQtMove failed: {}".format(e))


def enable_script_editor_tab_drag(force=False):
    global _connected_bar

    tabs_name, bar = _get_tab_bar()
    print("[ScriptEditorTabDrag] tabLayout =", tabs_name)

    if not _alive(bar):
        cmds.warning(
            "Script Editor tab bar not found. "
            "Open the Script Editor, then run enable again."
        )
        _connected_bar = None
        return False

    try:
        count = bar.count()
        bar.setMovable(True)
        movable = bar.isMovable()
    except RuntimeError:
        cmds.warning("Tab bar C++ object deleted. Reopen Script Editor and retry.")
        _connected_bar = None
        return False

    if _connected_bar is bar and not force and _alive(_connected_bar):
        print("[ScriptEditorTabDrag] already connected | tabs:", count, "| movable:", movable)
        return True

    _safe_disconnect(_connected_bar)

    try:
        bar.tabMoved.connect(_on_tab_moved)
    except RuntimeError:
        cmds.warning("Could not connect tabMoved (object deleted).")
        _connected_bar = None
        return False

    _connected_bar = bar
    print("[ScriptEditorTabDrag] enabled | class:", _class_name(bar),
          "| tabs:", count, "| movable:", movable)
    return True


def disable_script_editor_tab_drag():
    global _connected_bar
    if _alive(_connected_bar):
        try:
            _connected_bar.setMovable(False)
        except Exception:
            pass
        _safe_disconnect(_connected_bar)
    _connected_bar = None