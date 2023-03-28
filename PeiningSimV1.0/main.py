from PyQt5.QtWidgets import QApplication
from drawer import RectangleDrawer
from drawerInit import DrawerInit

if __name__ == '__main__':
    app = QApplication([])
    window = RectangleDrawer()
    window.show()
    app.exec_()