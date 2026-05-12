import socket

MAYA_HOST = "127.0.0.1"
MAYA_PORT = 7001
BUFFER_SIZE = 4096


def send_to_maya(python_code: str, host: str = MAYA_HOST, port: int = MAYA_PORT) -> str:
    """Send a Python string to Maya's command port and return the response."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(10)
            sock.connect((host, port))
            sock.sendall((python_code + "\n").encode("utf-8"))
            response = sock.recv(BUFFER_SIZE).decode("utf-8").strip()
            return response
    except ConnectionRefusedError:
        return "[ERROR] Connection refused. Is Maya open with the command port active?"
    except socket.timeout:
        return "[ERROR] Connection timed out."
    except OSError as exc:
        return f"[ERROR] OS error: {exc}"


FKIK_MATCHER_CODE = '''
import maya.cmds as mc
import PySide6.QtWidgets as QtWidgets
import PySide6.QtCore as QtCore
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

#global variables
globals()["mc"] = mc
globals()["QtWidgets"] = QtWidgets
globals()["QtCore"] = QtCore
globals()["MayaQWidgetDockableMixin"] = MayaQWidgetDockableMixin

class FKIKMatcher(MayaQWidgetDockableMixin, QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setWindowTitle("FK/IK Matcher")
        self.setFixedSize(380, 380)
        self.setWindowFlags(self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint)

        self.nodes = {
            "fk_sholder": "", "fk_elbow": "", "fk_wrist": "",
            "ik_sholder": "", "ik_elbow": "", "ik_wrist": "",
            "ik_handle": ""
        }
        self.inputs = {}
        self.init_ui()

    #load controls
    def _make_loader(self, key):
        def loader():
            sel = mc.ls(sl=True, long=True)
            if sel:
                self.nodes[key] = sel[0]
                short_name = sel[0].split("|")[-1]
                self.inputs[key].setText(short_name)
            else:
                mc.warning("Select an object in Maya first.")
        return loader

    def init_ui(self):
        main_layout = QtWidgets.QVBoxLayout(self)

        #FK
        fk_group = QtWidgets.QGroupBox("FK Controls")
        fk_grid = QtWidgets.QGridLayout(fk_group)
        self._add_row(fk_grid, 0, "Shoulder FK", "fk_sholder")
        self._add_row(fk_grid, 1, "Elbow FK", "fk_elbow")
        self._add_row(fk_grid, 2, "Wrist FK", "fk_wrist")
        main_layout.addWidget(fk_group)

        #IK
        ik_group = QtWidgets.QGroupBox("IK System")
        ik_grid = QtWidgets.QGridLayout(ik_group)
        self._add_row(ik_grid, 0, "Shoulder IK Joint", "ik_shoulder")
        self._add_row(ik_grid, 1, "Elbow IK Joint", "ik_elbow")
        self._add_row(ik_grid, 2, "Wrist IK Joint", "ik_wrist")
        self._add_row(ik_grid, 3, "IK Handle", "ik_handle")
        main_layout.addWidget(ik_group)

        #Buttons
        self.btn_ik_to_fk = QtWidgets.QPushButton("MATCH IK -> FK (Snap Handle to Wrist)")
        self.btn_ik_to_fk.setFixedHeight(40)
        self.btn_ik_to_fk.setStyleSheet("background-color: #444; font-weight: bold; color: #fff;")
        self.btn_ik_to_fk.clicked.connect(self.run_ik_to_fk)

        self.btn_fk_to_ik = QtWidgets.QPushButton("MATCH FK -> IK (Snap CTRLs to Joints)")
        self.btn_fk_to_ik.setFixedHeight(40)
        self.btn_fk_to_ik.setStyleSheet("background-color: #555; font-weight: bold; color: #fff;")
        self.btn_fk_to_ik.clicked.connect(self.run_fk_to_ik)

        main_layout.addWidget(self.btn_ik_to_fk)
        main_layout.addWidget(self.btn_fk_to_ik)

    def _add_row(self, grid, row, label_text, key):
        lbl = QtWidgets.QLabel(label_text)
        line_edit = QtWidgets.QLineEdit()
        line_edit.setReadOnly(True)
        btn = QtWidgets.QPushButton("Load")
        btn.setFixedWidth(50)
        btn.clicked.connect(self._make_loader(key))
        
        grid.addWidget(lbl, row, 0)
        grid.addWidget(line_edit, row, 1)
        grid.addWidget(btn, row, 2)
        self.inputs[key] = line_edit

    def run_ik_to_fk(self):
        n = self.nodes
        if not n["ik_handle"] or not n["fk_wrist"]:
            mc.error("Load the IK Handle and Wrist FK Control.")
            return

        mc.undoInfo(openChunk=True)
        try:
            # Match
            mc.matchTransform(n["ik_handle"], n["fk_wrist"], pos=True, rot=True)
            mc.matchTransform(n["ik_wrist"], n["fk_wrist"], pos=True, rot=True)
            mc.refresh()
            print("IK Handle matched to FK Wrist.")
        finally:
            mc.undoInfo(closeChunk=True)

    def run_fk_to_ik(self):
        n = self.nodes
        fk_list = [n["fk_sholder"], n["fk_elbow"], n["fk_wrist"]]
        ik_list = [n["ik_sholder"], n["ik_elbow"], n["ik_wrist"]]

        if not all(fk_list) or not all(ik_list):
            mc.error("Please load all 3 FK Controls and all 3 IK Joints.")
            return

        mc.undoInfo(openChunk=True)
        try:
            for fk, ik in zip(fk_list, ik_list):
                mc.matchTransform(fk, ik, pos=True, rot=True)
            
            mc.refresh()
            print("FK Controls matched to IK Joint positions.")
        finally:
            mc.undoInfo(closeChunk=True)


if mc.window("FKIKMatcher", exists=True):
    mc.deleteUI("FKIKMatcher")

win = FKIKMatcher()
win.show(dockable=True)
'''


def launch_fkik_matcher():
    print("Sending Maya")
    response = send_to_maya(FKIK_MATCHER_CODE)
    print("Maya response:", response)


if __name__ == "__main__":
    print(f"\n import maya.cmds as cmds")
    print(f"cmds.commandPort(name=':{MAYA_PORT}', sourceType='python')\n")
    launch_fkik_matcher()