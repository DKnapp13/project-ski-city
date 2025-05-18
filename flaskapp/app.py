# Copyright © 2023-2025, Indiana University
# BSD 3-Clause License

from flask import Flask, render_template, url_for, redirect, request
from flaskapp import database as db

app = Flask(__name__)

def get_rec_ski(height):
    result = ""
    if height <= 42:
        result += "80"
    elif height <= 48:
        result += "100"
    elif height <= 54:
        result += "125"
    elif height <= 60:
        result += "140"
    elif height <= 66:
        result += "155"
    else:
        result += "170"
    return result

def get_rec_pole(height):
    result = ""
    if height <= 42:
        result += '30'
    elif height <= 48:
        result += '34'
    elif height <= 54:
        result += '38'
    elif height <= 60:
        result += '42'
    elif height <= 66:
        result += '46'
    elif height <= 72:
        result += '50'
    else:
        result += '54'
    return result

@app.route("/")
def render_index():
    location_counts = db.get_location_count()
    boots = db.get_boots()
    skis = db.get_skis()
    poles = db.get_poles()
    return render_template("index.html", counts = location_counts, boots = boots, skis = skis, poles = poles)

@app.route("/people/")
def display_people():
    people_info = db.get_people()
    for person in people_info:
        person['heightInches'] = str(person['heightInches'])
        person['heightFeet'] = str(person['heightFeet'])
    return render_template("people.html", people = people_info)

@app.route("/equipment/")
def display_equipment():
    boots = db.get_boots()
    skis = db.get_skis()
    misc = db.get_misc()
    poles = db.get_poles()
    return render_template("equipment.html", boots = boots, skis = skis, misc = misc, poles = poles)

@app.route("/person/<info>/")
def display_person(info = None):
    people = db.get_people()
    for person in people:
        if person['slug'] == info:
            person_info = person
    return render_template("person.html", person = person_info)

@app.route("/equipment/add/", methods = ['GET', 'POST'])
def handle_new_equipment():
    if request.method == "GET":
        return render_template('equipment-form.html')
    else:
        name = request.form['name']
        max_quantity = request.form['quantity']
        quantity = max_quantity

        assert 1 <= len(name) <= 75
        assert len(max_quantity) >= 1
        assert int(max_quantity) >= 1

        new_equipment = {
            'name': name,
            'quantity': quantity,
            'max_quantity': max_quantity
        }
        db.add_misc(new_equipment)
        return redirect(url_for('display_equipment'))
    

@app.route("/people/add/", methods = ['GET', 'POST'])
def handle_new_people():
    if request.method == "GET":
        return render_template('people-form.html')
    else:
        name = request.form['name']
        slug = name.replace(" ", "-")
        email = request.form['email']
        feet = request.form['heightFeet']
        inches = request.form['heightInches']
        shoe = request.form['shoeSize']

        assert 1 <= len(name) <= 75
        assert  1 <= len(email) <= 50
        assert len(feet) >= 1
        assert len(inches) >= 1
        assert len(shoe) >= 1


        height = feet + "'"  + inches + '"'
        new_person = {
            'Slug': slug,
            'Name': name,
            'Email': email,
            'Height': height,
            "Shoe Size (unisex)": shoe
        }
        db.add_person(new_person)
        return redirect(url_for('display_people'))
    

@app.route("/people/<person_id>/edit/", methods = ["GET", "POST"])
def handle_edit_person(person_id = None):
    if request.method == "GET":
        sPerson = db.get_one_person(person_id)
        return render_template('people-edit.html', person = sPerson)
    else:
        name = request.form['name']
        slug = name.replace(" ", "-")
        email = request.form['email']
        feet = request.form['heightFeet']
        inches = request.form['heightInches']
        shoe = request.form['shoeSize']

        assert 1 <= len(name) <= 75
        assert  1 <= len(email) <= 50
        assert len(feet) >= 1
        assert len(inches) >= 1

        edited = {
            'Slug': slug,
            'Name': name,
            'Email': email,
            'heightFeet': feet,
            'heightInches': inches,
            "shoeSize": shoe
        }
        db.update_person(person_id, edited)
        return redirect(url_for('display_person', info = edited["Slug"]))
    
@app.route("/reservations/<pid>", methods = ["GET", "POST"])
def display_reservations(pid = 0):
    if request.method == "GET":
        flag = True
        sPeople = db.get_people()
        for person in sPeople:
            totalHeight = person["heightInches"] + (person["heightFeet"] * 12)
            skiSize = get_rec_ski(totalHeight)
            poleLength = get_rec_pole(totalHeight)
            person["skiSize"] = skiSize
            person["poleLength"] = poleLength
            if person['location']:
                flag = False
        skis = ["80", "100", "125", "140", "155", "170"]
        poles = ['30', '34', '38', '42', '46', '50', '54']
        return render_template('reservations.html', isEmpty = flag, people = sPeople, skis = skis, poles = poles)
    else:
        location = request.form['location']
        if 'equipment' in request.form:
            renting = True
            boot = request.form['boot']
            pole = request.form['pole']
            ski = request.form['ski']
            print(location, boot, pole, ski, pid)
            db.add_reservation(renting, pid,location, boot = boot, pole = pole, ski = ski)
            db.update_quantity(renting, location, boot, pole, ski)
        else:
            renting = False
            db.add_reservation(renting, pid, location)
            db.update_quantity(renting, location)
        return redirect(url_for('display_reservations', pid = 0))
    
@app.route("/checking-out/<pid>")
def handle_checkout(pid = None):
    db.remove_reservation(pid)
    return redirect(url_for('display_reservations', pid = 0))