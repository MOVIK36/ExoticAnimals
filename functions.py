# Возвращает имя животного из бд по его id
def get_animal_name_from_db(db, id) -> str:
    cur = db.cursor()
    name = cur.execute('SELECT name FROM Animals WHERE id = ?', (id,)).fetchone()[0]
    cur.close()

    return name


# Возвращает тип питания животного из бд по его id
def get_animal_supply(db, id) -> str:
    cur = db.cursor()
    supply_id = cur.execute('SELECT Supply_id FROM Animals WHERE id = ?', (id,)).fetchone()[0]
    supply_type = cur.execute('SELECT Type FROM Supply WHERE id = ?', (supply_id,)).fetchone()[0]
    cur.close()

    return supply_type


# Возвращает место обитания животного из бд по его id
def get_animal_habitat(db, id) -> str:
    cur = db.cursor()
    habitat_id = cur.execute('SELECT Habitat_id FROM Animals WHERE id = ?', (id,)).fetchone()[0]
    habitat_type = cur.execute('SELECT Place FROM Habitat WHERE id = ?', (habitat_id,)).fetchone()[0]
    cur.close()

    return habitat_type


# Добавляет животное в бд
def add_animal_to_db(db, name, supply, habitat, image) -> None:
    cur = db.cursor()

    with open(image, 'rb') as file:
        img = file.read()

    id = len(cur.execute('SELECT * FROM Animals').fetchall()) + 1

    cur.execute('''INSERT INTO Animals
                              (id, Name, Supply_id, Habitat_id, Image) VALUES (?, ?, ?, ?, ?)''',
                (id, name, supply, habitat, img))

    db.commit()
    cur.close()


# Сохраняет фото из БД в 'images' и возварщает название этого фото
def get_path_to_image_from_db(db, id) -> str:
    import os

    cur = db.cursor()
    img_b, name = cur.execute('SELECT Image, Name from Animals where id = ?', (id,)).fetchone()

    with open(os.path.join("images", name + ".jpg"), 'wb') as file:
        file.write(img_b)
    cur.close()

    return os.path.join("images", name + ".jpg")


def load_file_from_db(db):
    import csv

    with open('AnimalsBase.csv', 'w', encoding='utf8', newline='\n') as file:
        writer = csv.writer(file, delimiter=';', quotechar='"')
        writer.writerow(['id', 'Name', 'Supply', 'Habitat'])
        cur = db.cursor()
        info = cur.execute('''SELECT id, Name, Supply_id, Habitat_id FROM Animals''').fetchall()
        for row in info:
            supply = cur.execute('SELECT Type FROM Supply WHERE id = ?', (row[2],)).fetchone()[0]
            habitat = cur.execute('SELECT Place FROM Habitat WHERE id = ?', (row[3],)).fetchone()[0]
            writer.writerow([row[0], row[1], supply, habitat])