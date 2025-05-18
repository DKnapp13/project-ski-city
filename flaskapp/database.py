import csv
import os

import pymysql


def load_password():
    path = os.path.join(os.path.expanduser("~"), "i211s25-password.txt")
    with open(path) as fh:
        return fh.read().strip()


DB_PASSWORD = load_password()


def get_connection():
    return pymysql.connect(
        host="db.luddy.indiana.edu",
        user="i211s25_acknapp",
        password=DB_PASSWORD,
        database="i211s25_acknapp",
        cursorclass=pymysql.cursors.DictCursor,
    )


def initialize_db():
    conn = get_connection()
    _people = """
    CREATE TABLE people (
        id INT AUTO_INCREMENT PRIMARY KEY,
        slug VARCHAR(75),
        name VARCHAR(75),
        email VARCHAR(50),
        heightFeet INT,
        heightInches INT,
        shoeSize DECIMAL(3,1),
        location VARCHAR(50),
        poles VARCHAR(50),
        skis VARCHAR(50),
        boots VARCHAR(50)
    ) ENGINE=InnoDB;
    """
    _boots = """
    CREATE TABLE boots (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(75),
        quantity INT,
        max_quantity INT
    ) ENGINE=InnoDB;
    """
    _skis = """
    CREATE TABLE skis (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(75),
        quantity INT,
        max_quantity INT
    ) ENGINE=InnoDB;
    """
    _poles = """
    CREATE TABLE poles (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(75),
        quantity INT,
        max_quantity INT
    ) ENGINE=InnoDB;
    """
    _miscellaneous = """
    CREATE TABLE miscellaneous (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(75),
        quantity INT,
        max_quantity INT,
        count_people INT
    ) ENGINE=InnoDB;
    """
    with conn.cursor() as curr:
        curr.execute("drop table if exists people")
        curr.execute("drop table if exists boots")
        curr.execute("drop table if exists skis")
        curr.execute("drop table if exists poles")
        curr.execute("drop table if exists miscellaneous")
        curr.execute(_people)
        curr.execute(_boots)
        curr.execute(_skis)
        curr.execute(_poles)
        curr.execute(_miscellaneous)
    conn.commit()
    conn.close()
    with open('people.csv', 'r') as csvf:
        for person in csv.DictReader(csvf):
            add_person(person)
    with open('boots.csv', 'r') as csvF:
        for boot in csv.DictReader(csvF):
            add_boots(boot)
    with open('ski.csv', 'r') as csvF:
        for ski in csv.DictReader(csvF):
            add_skis(ski)
    with open('poles.csv', 'r') as csvF:
        for pole in csv.DictReader(csvF):
            add_poles(pole)
    with open('misc.csv', 'r') as csvF:
        for misc in csv.DictReader(csvF):
            add_misc(misc)

def add_person(people:dict):
    conn = get_connection()
    heightSeparated = people['Height'].split("'")
    feet = int(heightSeparated[0])
    inches = int(heightSeparated[1].replace('"', ""))
    with conn.cursor() as curr:
        curr.execute("""insert into people (slug, name, email, heightFeet, heightInches, shoeSize) VALUES
                     (%s, %s, %s, %s, %s, %s)""", 
                     (people['Slug'], people['Name'], people['Email'], feet, inches, people['Shoe Size (unisex)']))
    conn.commit()
    conn.close()

def add_boots(boots: dict) -> None:
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("""insert into boots (name, quantity, max_quantity) VALUES
                     (%s, %s, %s)""", (boots['name'], boots['quantity'], boots['max_quantity']))
    conn.commit()
    conn.close()

def add_skis(skis: dict) -> None:
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("""insert into skis (name, quantity, max_quantity) VALUES
                     (%s, %s, %s)""", (skis['name'], skis['quantity'], skis['max_quantity']))
    conn.commit()
    conn.close()

def add_poles(poles: dict) -> None:
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("""insert into poles (name, quantity, max_quantity) VALUES
                     (%s, %s, %s)""", (poles['name'], poles['quantity'], poles['max_quantity']))
    conn.commit()
    conn.close()

def add_misc(misc: dict) -> None:
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("""insert into miscellaneous (name, quantity, max_quantity, count_people) VALUES
                     (%s, %s, %s, %s)""", (misc['name'], misc['quantity'], misc['max_quantity'], 0))
    conn.commit()
    conn.close()

def get_one_person(pid: int) -> dict:
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("SELECT * FROM people WHERE id = %s", (pid,))
        people = curr.fetchone()
    conn.close()
    return people

def get_people() -> list[dict]:
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("SELECT * FROM people")
        people = curr.fetchall()
    conn.close()
    return people

def get_boots() -> list[dict]:
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("SELECT * FROM boots")
        boots = curr.fetchall()
    conn.close()
    return boots

def get_skis() -> list[dict]:
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("SELECT * FROM skis")
        skis = curr.fetchall()
    conn.close()
    return skis

def get_poles() -> list[dict]:
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("SELECT * FROM poles")
        poles = curr.fetchall()
    conn.close()
    return poles

def get_misc() -> list[dict]:
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("SELECT * FROM miscellaneous")
        misc = curr.fetchall()
    conn.close()
    return misc

def update_person(pid: int, updated: dict) -> None:
    conn = get_connection()
    with conn.cursor() as curr:
       curr.execute("UPDATE people SET slug = %s WHERE id = %s", (updated['Slug'], pid))
       curr.execute("UPDATE people SET name = %s WHERE id = %s", (updated['Name'], pid))
       curr.execute("UPDATE people SET email = %s WHERE id = %s", (updated['Email'], pid))
       curr.execute("UPDATE people SET heightFeet = %s WHERE id = %s", (updated['heightFeet'], pid))
       curr.execute("UPDATE people SET heightInches = %s WHERE id = %s", (updated['heightInches'], pid))
       curr.execute("UPDATE people SET shoeSize = %s WHERE id = %s", (updated['shoeSize'], pid))
    conn.commit()
    conn.close()

def add_reservation(renting, pid, location, boot = None, pole = None, ski = None):
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("UPDATE people SET location = %s WHERE id = %s", (location, pid))
        if renting:
            curr.execute("UPDATE people SET boots = %s WHERE id = %s", (boot, pid))
            curr.execute("UPDATE people SET poles = %s WHERE id = %s", (pole, pid))
            curr.execute("UPDATE people SET skis = %s WHERE id = %s", (ski, pid))
    conn.commit()
    conn.close()

def update_quantity(renting, location, boot = None, pole = None, ski = None):
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("UPDATE miscellaneous SET quantity = quantity - 1 WHERE name = %s", (location,))
        curr.execute("UPDATE miscellaneous SET count_people = count_people + 1 WHERE name = %s", (location,))
        if renting:
            curr.execute("UPDATE boots SET quantity = quantity - 1 WHERE name = %s", (boot,))
            curr.execute("UPDATE poles SET quantity = quantity - 1 WHERE name = %s", (pole,))
            curr.execute("UPDATE skis SET quantity = quantity - 1 WHERE name = %s", (ski,))
        conn.commit()
        conn.close()

def remove_reservation(pid):
    conn = get_connection()
    person = get_one_person(pid)
    with conn.cursor() as curr:
        curr.execute("UPDATE people SET location = NULL WHERE id = %s", (pid,))
        curr.execute("UPDATE miscellaneous SET quantity = quantity + 1 WHERE name = %s", (person['location'],))
        curr.execute("UPDATE miscellaneous SET count_people = count_people - 1 WHERE name = %s", (person['location'],))
        if person['boots']:
            curr.execute("UPDATE people SET boots = NULL WHERE id = %s", (pid,))
            curr.execute("UPDATE people SET poles = NULL WHERE id = %s", (pid,))
            curr.execute("UPDATE people SET skis = NULL WHERE id = %s", (pid,))
            curr.execute("UPDATE boots SET quantity = quantity + 1 WHERE name = %s", (person['boots'],))
            curr.execute("UPDATE poles SET quantity = quantity + 1 WHERE name = %s", (person['poles'],))
            curr.execute("UPDATE skis SET quantity = quantity + 1 WHERE name = %s", (person['skis'],))
        
    conn.commit()
    conn.close()

def get_location_count():
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("SELECT count_people FROM miscellaneous")
        count = curr.fetchall()
    conn.close()
    return count

if __name__ == "__main__":
    initialize_db()