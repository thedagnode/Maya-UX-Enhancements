import maya.cmds as mc
import maya.mel as mel

# SELECTION

'''
import dag_selection_utils
from importlib import reload
reload(dag_selection_utils)
dag_selection_utils.toggle_selection_constraint()
'''

def sel_children():
    mc.select(hierarchy=True)
    transSelArray = mc.ls(selection=True, long=True, type='transform')
    mc.select(transSelArray)
    if len(transSelArray) > 1:
        mc.select(transSelArray[0], deselect=True)
'''
    """Select the hierarchy below the current selection, then deselect the first transform."""
    mc.SelectHierarchy()

    trans_sel = mc.ls(long=True, type="transform", selection=True)
    if not trans_sel:
        return

    mc.select(trans_sel, replace=True)

    if len(trans_sel) > 1:
        mc.select(trans_sel[0], deselect=True)
'''

        
def sel_jnt_hi():
    """Select the joint hierarchy of the first selected joint, minus the last joint in the list."""
    hiSel = mc.ls(selection=True, type='joint')
    if not hiSel:
        raise RuntimeError("You must select a joint")
    else:
        mc.select(hiSel[0], hierarchy=True)
        hiSel = mc.ls(selection=True, long=True, type='joint')
        mc.select(hiSel)
        # Deselect last joint (end joint)
        mc.select(hiSel[-1], deselect=True)

    
def toggle_selection_constraint():
    angle_val = 45
    if not mc.optionVar(exists="angleConstrainBool"):
        mc.optionVar(intValue=("angleConstrainBool", 0))
    if mc.optionVar(q="angleConstrainBool") == 0:
        mc.dR_DoCmd("selConstraintAngle")
        mc.optionVar(iv=("angleConstrainBool", 1))
        mc.inViewMessage( amg='Selection Constraint Angle: <hl>On</hl>', fts=12, pos='midCenter', fade=True )
    else:
        mc.dR_DoCmd("selConstraintOff")
        mc.optionVar(iv=("angleConstrainBool", 0))
        mc.inViewMessage( amg='Selection Constraint Angle: <hl>Off</hl>', fts=12, pos='midCenter', fade=True )

    # Check if Tool Settings window exists and is visible
    tool_settings_exists = mc.window("ToolSettings", exists=True) and mc.window("ToolSettings", query=True, visible=True)

    # Check if the current tool is the Select Tool
    is_select_tool = mc.currentCtx() == 'selectSuperContext'

    if tool_settings_exists and is_select_tool:
        #print("Tool Settings is open and Select Tool is active.")
        # set the attribute value and update the tool window
        mc.polySelectConstraint(at=angle_val)
        mel.eval("deleteUI ToolSettings|MainToolSettingsLayout|tabLayout1|selectTool;")
        mc.toolPropertyWindow(inMainWindow=True)

    else:
        pass
        #print("Either Tool Settings is not open or Select Tool is not active.")


    



# cycle transform constraints
def cycle_transfom_constraint():
    value = mc.optionVar(q='trsManipsXformConstraint')
    if value == 'none':
        value = 'surface'
        mc.inViewMessage( amg='Transform Constraint: <hl>Surface</hl>', fts=12, pos='midCenter', fade=True )

    elif value == 'surface':
        value= 'edge'
        mc.inViewMessage( amg='Transform Constraint: <hl>Edge</hl>', fts=12, pos='midCenter', fade=True )
        
    elif value == 'edge':
        value = 'none'
        mc.inViewMessage( amg='Transform Constraint: <hl>Off</hl>', fts=12, pos='midCenter', fade=True )

    mel.eval(f'setXformConstraint {value}')