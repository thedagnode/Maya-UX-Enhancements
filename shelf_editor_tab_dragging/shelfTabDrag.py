"""
Shelf tab drag-to-reorder.
Find the QmayaTabBar under $gShelfTopLevel and make it movable.
"""

import maya.mel as mel
import maya.cmds as mc
import maya.OpenMayaUI as omui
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


def _walk(obj, depth=0, max_depth=12):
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


def _get_shelf_tab_bar():
    # Prefer the global
    try:
        #tabs_name = mel.eval('global string $gShelfTopLevel; $gShelfTopLevel;')
        tabs_name = mel.eval("$temp = $gShelfTopLevel")
    except Exception:
        tabs_name = None

    if not tabs_name or not mc.shelfTabLayout(tabs_name, exists=True):
        # fallback search
        for tl in (mc.lsUI(type="shelfTabLayout", long=True) or []):
            if "ShelfLayout" in tl or "shelf" in tl.lower():
                tabs_name = tl
                break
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
        n_children = int(mc.shelfTabLayout(tabs_name, q=True, numberOfChildren=True) or 0)
    except Exception:
        n_children = 0

    candidates = []
    for w in _walk(root):
        try:
            cn = _class_name(w)
        except Exception:
            continue
        if "TabBar" not in cn:
            continue
        c = _bar_count(w)
        if c <= 0:
            continue
        candidates.append((c, w, cn))

    if not candidates:
        # last-resort: search whole main window
        win = "MayaWindow"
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
                    candidates.append((c, w, cn))

    if not candidates:
        return tabs_name, None

    # Prefer count that matches number of shelves (or +1 for possible extra UI)
    preferred = [t for t in candidates if n_children and (t[0] == n_children or t[0] == n_children + 1)]
    pool = preferred or candidates
    pool.sort(key=lambda t: t[0], reverse=True)
    return tabs_name, pool[0][1]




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
    print("[ShelfTabDrag] moved {} -> {}".format(from_idx, to_idx))
    try:
        # Qt indices are 0-based; MEL expects 1-based
        mel.eval("syncShelfTabsAfterQtMove({}, {})".format(from_idx + 1, to_idx + 1))
    except Exception as e:
        mc.warning("syncShelfTabsAfterQtMove failed: {}".format(e))


def enable_shelf_tab_drag(force=False):
    global _connected_bar

    tabs_name, bar = _get_shelf_tab_bar()
    print("[ShelfTabDrag] shelfTabLayout =", tabs_name)

    if not _alive(bar):
        mc.warning(
            "Shelf tab bar not found. "
            "Make sure the Shelf is visible, then run enable_shelf_tab_drag() again."
        )
        _connected_bar = None
        return False

    try:
        count = bar.count()
        bar.setMovable(True)
        movable = bar.isMovable()
    except RuntimeError:
        mc.warning("Tab bar C++ object deleted. Reopen Shelf / restart Maya and retry.")
        _connected_bar = None
        return False

    if _connected_bar is bar and not force and _alive(_connected_bar):
        print("[ShelfTabDrag] already connected | tabs:", count, "| movable:", movable)
        return True

    _safe_disconnect(_connected_bar)

    try:
        bar.tabMoved.connect(_on_tab_moved)
    except RuntimeError:
        mc.warning("Could not connect tabMoved (object deleted).")
        _connected_bar = None
        return False

    _connected_bar = bar
    print("[ShelfTabDrag] enabled | class:", _class_name(bar),
          "| tabs:", count, "| movable:", movable)
    return True


def disable_shelf_tab_drag():
    global _connected_bar
    if _alive(_connected_bar):
        try:
            _connected_bar.setMovable(False)
        except Exception:
            pass
        _safe_disconnect(_connected_bar)
    _connected_bar = None