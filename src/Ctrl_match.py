import maya.cmds as mc
from PySide6 import QtWidgets, QtCore, QtGui
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

class SimpleSnapTool(MayaQWidgetDockableMixin, QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setWindowTitle("Simple Matcher")
        self.setFixedSize(320, 200)
        
        self.setWindowFlags(self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint)

        self.driver = ""
        self.driven = ""
        
        self.init_ui()

    def init_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        grid = QtWidgets.QGridLayout()

        # Driver
        grid.addWidget(QtWidgets.QLabel("Driver (Source):"), 0, 0)
        self.txt_driver = QtWidgets.QLineEdit()
        self.txt_driver.setPlaceholderText("Target position...")
        btn_driver = QtWidgets.QPushButton("<<<")
        btn_driver.clicked.connect(self.load_driver)
        grid.addWidget(self.txt_driver, 0, 1)
        grid.addWidget(btn_driver, 0, 2)

        # Driven
        grid.addWidget(QtWidgets.QLabel("Driven (Move this):"), 1, 0)
        self.txt_driven = QtWidgets.QLineEdit()
        self.txt_driven.setPlaceholderText("Object to snap...")
        btn_driven = QtWidgets.QPushButton("<<<")
        btn_driven.clicked.connect(self.load_driven)
        grid.addWidget(self.txt_driven, 1, 1)
        grid.addWidget(btn_driven, 1, 2)

        layout.addLayout(grid)

        self.chk_rot = QtWidgets.QCheckBox("Match Rotation")
        self.chk_rot.setChecked(True)
        layout.addWidget(self.chk_rot)

        self.btn_snap = QtWidgets.QPushButton("SNAP / MATCH")
        self.btn_snap.setFixedHeight(50)
        self.btn_snap.setStyleSheet("""
            background-color: #444; 
            color: white; 
            font-weight: bold; 
            font-size: 14px;
        """)
        self.btn_snap.clicked.connect(self.run_snap)
        layout.addWidget(self.btn_snap)

    def load_driver(self):
        sel = mc.ls(sl=True, long=True)
        if sel:
            self.driver = sel[0]
            self.txt_driver.setText(sel[0])

    def load_driven(self):
        sel = mc.ls(sl=True, long=True)
        if sel:
            self.driven = sel[0]
            self.txt_driven.setText(sel[0])

    def run_snap(self):
        src = self.txt_driver.text()
        tgt = self.txt_driven.text()

        if not mc.objExists(src) or not mc.objExists(tgt):
            mc.warning("Select both Driver and Driven objects")
            return

        do_rot = self.chk_rot.isChecked()

        mc.undoInfo(openChunk=True)
        try:
            #world pos snap
            world_pos = mc.xform(src, q=True, ws=True, t=True)
            mc.xform(tgt, ws=True, t=world_pos)
            
            #Match transform
            mc.matchTransform(tgt, src, pos=True, rot=do_rot)
            
            print(f"Success: Snapped {tgt} to {src}")
            
        except Exception as e:
            mc.error(f"Snap Failed: {str(e)}")
        finally:
            mc.undoInfo(closeChunk=True)

if __name__ == "__main__":
    snap_tool_win = SimpleSnapTool()
    snap_tool_win.show(show_floating=True)