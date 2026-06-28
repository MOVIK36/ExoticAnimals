# IMPORTS
import sqlite3
from PyQt6 import QtGui
from PyQt6.QtWidgets import (
    QLabel,
    QDialog,
    QVBoxLayout)
from functions import get_animal_name_from_db, get_path_to_image_from_db


# Диалоговое окно с картинкой животного
class DialogImg(QDialog):
    def __init__(self, id):
        super().__init__()

        self.db = sqlite3.connect('ExoticAnimalsDb.sqlite')
        img_path = get_path_to_image_from_db(self.db, id)
        self.setWindowTitle(get_animal_name_from_db(self.db, id))
        self.label_img = QLabel()
        self.lay = QVBoxLayout()
        self.setLayout(self.lay)
        pixmap = QtGui.QPixmap(img_path)
        self.label_img.setPixmap(pixmap)
        self.lay.addWidget(self.label_img)


# Диалоговое окно с информацией о проекте
class DialogInfo(QDialog):
    def __init__(self, info):
        super().__init__()

        self.setWindowTitle('Справка')
        self.label = QLabel()
        self.lay = QVBoxLayout()
        self.setLayout(self.lay)
        self.label.setText(info)
        self.lay.addWidget(self.label)
