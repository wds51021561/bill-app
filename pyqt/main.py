import sys

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication

from app.database import init_db
from app.ui.main_window import MainWindow
from app.ui.theme import DARK_QSS


def main():
    init_db()
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    app.setStyleSheet(DARK_QSS)
    app.setFont(QFont('Microsoft YaHei', 10))
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
