# IMPORTS
import os.path
import sqlite3
import sys
from PyQt6 import uic
from PyQt6.QtWidgets import (
    QTableWidgetItem,
    QPushButton,
    QAbstractItemView,
    QFileDialog,
    QApplication,
    QMainWindow)
from functions import (
    get_animal_habitat,
    get_animal_supply,
    load_file_from_db,
    add_animal_to_db)
from dialogs import DialogInfo, DialogImg


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        uic.loadUi(os.path.join('UiFiles', 'MainWindow.ui'), self)
        self.setWindowTitle('Exotic Animals')

        self.db = sqlite3.connect('ExoticAnimalsDb.sqlite')
        self.ButtonRun.clicked.connect(self.run_head)
        self.ButtonExit.clicked.connect(self.exit)
        self.ButtonInfo.clicked.connect(self.show_dialog_info)

    # Запускает окно HeadWindow
    def run_head(self):
        self.head_w = HeadWindow()
        self.head_w.show()
        self.close()

    # Открывает диалоговое окно с информацией о проекте
    def show_dialog_info(self):
        with open('AboutInfo.txt', 'r', encoding='utf8') as file:
            info = file.read()
        self.dialog_info = DialogInfo(info)
        self.dialog_info.show()

    # Закрывает приложение
    def exit(self):
        self.close()


class HeadWindow(MainWindow):
    def __init__(self):
        super().__init__()

        uic.loadUi(os.path.join('UiFiles', 'HeadWindow.ui'), self)
        self.setWindowTitle('Exotic Animals')

        self.ButtonShow.clicked.connect(self.show_base)
        self.ButtonReturnMenu.clicked.connect(self.run_main)
        self.ButtonAdd.clicked.connect(self.run_add_animal)
        self.ButtonLoadCsv.clicked.connect(self.load_file)
        self.ButtonInfo.clicked.connect(self.show_dialog_info)

        self.status_bar = self.statusBar()

    # Показывает в QTable базу данных
    def show_base(self, habitat=None, supply=None, flag=False):
        if flag is True:
            self.status_bar.showMessage('Не удалось найти животное.')
        else:
            self.status_bar.showMessage('')
        if self.CheckBoxFind.isChecked() is True:
            cur = self.db.cursor()
            self.TableAnimals.clear()
            self.buttons_imgs_di = dict()
            text = self.LineFind.text().capitalize()
            result = cur.execute('''SELECT * FROM Animals WHERE Name = ?''',
                                 (text,)).fetchone()
            if not result is None:
                self.status_bar.showMessage('')
                self.TableAnimals.setColumnCount(len(result))
                self.TableAnimals.setRowCount(1)
                self.TableAnimals.setHorizontalHeaderLabels(['id', 'Name', 'Supply', 'Habitat', 'Image'])
                self.TableAnimals.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
                for j, val in enumerate(result):
                    if j == 2:  # Проверка, что в val айди типа питания
                        self.TableAnimals.setItem(0, j, QTableWidgetItem(get_animal_supply(self.db, result[0])))
                        continue
                    elif j == 3:  # Проверка, что в val айди места обитания
                        self.TableAnimals.setItem(0, j, QTableWidgetItem(get_animal_habitat(self.db, result[0])))
                        continue
                    elif j == 4:  # Проверка, что в val картинка
                        self.buttons_imgs_di['btn_img_' + str(result[0])] = QPushButton(
                            'Показать картинку ' + str(result[0]))
                        self.buttons_imgs_di['btn_img_' + str(result[0])].clicked.connect(self.show_dialog_img)
                        self.TableAnimals.setCellWidget(0, j, self.buttons_imgs_di['btn_img_' + str(result[0])])
                        continue
                    self.TableAnimals.setItem(0, j, QTableWidgetItem(str(val)))
                self.TableAnimals.resizeColumnToContents(1)
                self.TableAnimals.resizeColumnToContents(4)
                cur.close()
            else:
                self.CheckBoxFind.setChecked(False)
                self.show_base(flag=True)
        else:
            self.TableAnimals.clear()
            self.enable_all()
            self.buttons_imgs_di = dict()
            cur = self.db.cursor()
            result = cur.execute('''SELECT * FROM Animals''').fetchall()

            self.LcdAtAll.display(len(result))
            self.TableAnimals.setColumnCount(len(result[0]))
            self.TableAnimals.setHorizontalHeaderLabels(['id', 'Name', 'Supply', 'Habitat', 'Image'])
            self.TableAnimals.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            filter_supply, filter_habitat = self.make_filters()
            max_row_count = len(result)

            if self.CheckBoxCount.isChecked():
                max_row_count = self.SpinBoxCount.value()

            count = 0
            success_count = 0
            for i, elem in enumerate(result):
                if success_count + 1 > max_row_count:
                    break
                if elem[2] in filter_supply and elem[3] in filter_habitat:
                    self.TableAnimals.setRowCount(i + 1 - count)
                    for j, val in enumerate(elem):
                        if j == 2:  # Проверка, что в val айди типа питания
                            self.TableAnimals.setItem(i - count, j, QTableWidgetItem(get_animal_supply(self.db, elem[0])))
                            continue
                        elif j == 3:  # Проверка, что в val айди места обитания
                            self.TableAnimals.setItem(i - count, j, QTableWidgetItem(get_animal_habitat(self.db, elem[0])))
                            continue
                        elif j == 4:  # Проверка, что в val картинка
                            self.buttons_imgs_di['btn_img_' + str(elem[0])] = QPushButton(
                                'Показать картинку ' + str(elem[0]))
                            self.buttons_imgs_di['btn_img_' + str(elem[0])].clicked.connect(self.show_dialog_img)
                            self.TableAnimals.setCellWidget(i - count, j, self.buttons_imgs_di['btn_img_' + str(elem[0])])
                            continue
                        self.TableAnimals.setItem(i - count, j, QTableWidgetItem(str(val)))
                    success_count += 1
                else:
                    count += 1

            self.TableAnimals.resizeColumnToContents(1)
            self.TableAnimals.resizeColumnToContents(4)
            cur.close()

    # Открывает диалоговое окно с картинкой животного
    def show_dialog_img(self):
        self.dialog_img = DialogImg(int(self.sender().text().split()[-1]))
        self.dialog_img.show()

    # Скачивает файл с информацией о животных
    def load_file(self):
        load_file_from_db(self.db)
        self.status_bar.showMessage('Csv файл AnimalBase.csv сохранён')

    # Активирует все кнопки после нажатия на кнопку показа бд
    def enable_all(self):
        self.ButtonAdd.setEnabled(True)
        for i in range(4):
            self.LayHabitat.itemAt(i).widget().setEnabled(True)
            self.LaySupply.itemAt(i).widget().setEnabled(True)
        self.SpinBoxCount.setEnabled(True)
        self.CheckBoxCount.setEnabled(True)
        self.LineFind.setEnabled(True)
        self.CheckBoxFind.setEnabled(True)
        self.LcdAtAll.setEnabled(True)
        self.ButtonLoadCsv.setEnabled(True)

    # Создаёт фильтры для show_base
    def make_filters(self):
        filter_habitat = [self.LayHabitat.itemAt(i).widget().isChecked() for i in range(4)]
        filter_supply = [self.LaySupply.itemAt(i).widget().isChecked() for i in range(4)]
        filter_habitat = [i for i in range(4) if filter_habitat[i]]
        filter_supply = [i for i in range(4) if filter_supply[i]]
        filter_habitat = [1, 2, 3] if filter_habitat == [0] else filter_habitat
        filter_supply = [1, 2, 3] if filter_supply == [0] else filter_supply
        return filter_supply, filter_habitat

    # Запускает окно AddAnimal
    def run_add_animal(self):
        self.add_animal_w = AddAnimalWindow()
        self.add_animal_w.show()
        self.close()

    # Запускает окно MainWindow
    def run_main(self):
        self.main_w = MainWindow()
        self.main_w.show()
        self.close()


class AddAnimalWindow(HeadWindow):
    def __init__(self):
        super().__init__()

        uic.loadUi(os.path.join('UiFiles', 'AddAnimalWindow.ui'), self)
        self.setWindowTitle('Exotic Animals')

        self.status_bar = self.statusBar()
        self.img_name = ''

        self.ButtonLoad.clicked.connect(self.file_dialog_choice)
        self.ButtonBox.accepted.connect(self.add_animal)
        self.ButtonBox.rejected.connect(self.run_head)

    # Получает имя выбранного изображения
    def file_dialog_choice(self):
        self.img_name = QFileDialog.getOpenFileName(
            self, 'Выбрать картинку', '',
            'Картинка (*.jpg);;Картинка (*.png)')[0]
        self.status_bar.showMessage('Имя файла успешно получено')

    def add_animal(self):
        if (any([self.LaySupply.itemAt(i).widget().isChecked() for i in range(3)]) is True and
                any([self.LayHabitat.itemAt(i).widget().isChecked() for i in range(3)]) is True and
                self.LineName.text() != '' and self.img_name != ''):
            supply = [self.LaySupply.itemAt(i).widget().isChecked() for i in range(3)].index(True) + 1
            habitat = [self.LayHabitat.itemAt(i).widget().isChecked() for i in range(3)].index(True) + 1
            add_animal_to_db(self.db, self.LineName.text(), supply, habitat, self.img_name)
            self.run_head()

    def run_head(self):
        self.head_w = HeadWindow()
        self.head_w.show()
        self.close()


if __name__ == '__main__':
    try:
        app = QApplication(sys.argv)
        ex = MainWindow()
        ex.show()
        sys.exit(app.exec())
    except Exception as ex:
        print(ex)
