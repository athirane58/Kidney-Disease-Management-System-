# Store this code in 'app.py' file
import json
import os
import datetime
from flask import Flask, request, jsonify, render_template, session, redirect, url_for, make_response
from flask_mysqldb import MySQL
from flask_cors import CORS
import MySQLdb.cursors
import re
from werkzeug.utils import secure_filename

app = Flask(__name__)

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'kmanagement'
app.secret_key = 'kidney'

CORS(app)
mysql = MySQL(app)

os.makedirs(os.path.join(app.root_path, 'images'), exist_ok=True)


# Hospital Side

@app.route('/api/hospital_signup', methods=['POST'])
def hotel_register():
    if request.method == 'POST' and 'name' in request.form and 'phone' in request.form and 'password' in request.form \
            and 'type' in request.form and 'email' in request.form:
        name = request.form['name']
        password = request.form['password']
        email = request.form['email']
        phone = request.form['phone']
        _id = request.form['id']
        address = request.form['address']
        print(name, phone, email, password)
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM ' + request.form['type'] + ' WHERE hos_email = %s', (email,))
        account = cursor.fetchone()
        if account is not None:
            return jsonify(
                status='Error: Account Already Exists..',
            )
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            return jsonify(
                status='Invalid email address !',
            )
        elif not re.match(r'[A-Za-z]+', name):
            return jsonify(
                status='Name must contain only characters!',
            )
        elif len(phone) != 10:
            return jsonify(
                status='Phone number must contain 10 digits!',
            )
        elif not name or not password or not email or not phone:
            return jsonify(
                status='Error: Missing Data',
            )
        else:
            cursor.execute('INSERT INTO ' + request.form['type'] + '(hos_name,hos_email,phone,address,password,'
                                                                   'place_id) VALUES (% s, % s, % s, % s,% s,'
                                                                   '% s)',
                           (name, email, phone, address, password, _id))
            mysql.connection.commit()
            return jsonify(
                status='success', )
    else:
        return jsonify(
            status='error', )


# Admin Side

@app.route('/api/user/reset_password', methods=['GET', 'POST'])
def UserReset():
    if request.method == 'POST' and 'cpass' in request.form and 'npass' in request.form and 'email' in request.form:
        email = request.form['email']
        c_pass = request.form['cpass']
        password = request.form['npass']
        if c_pass == "" or password == "":
            return jsonify(
                status='error. Missing Data',
            )
        else:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute('update users set password = %s WHERE  email = % s AND password = % s',
                           (password, email, c_pass,))
            mysql.connection.commit()
            return jsonify(
                status='success',
            )
    else:
        return jsonify(
            status='error. Missing Data',
        )


@app.route('/api/admin/reset_password', methods=['GET', 'POST'])
def AdminReset():
    if request.method == 'POST' and 'cpass' in request.form and 'npass' in request.form:
        c_pass = request.form['cpass']
        password = request.form['npass']
        if (c_pass == "" or password == ""):
            return jsonify(
                status='error. Missing Data',
            )
        else:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute('update admin set password = %s WHERE  email = % s AND password = % s',
                           (password, "admin@admin.com", c_pass,))
            mysql.connection.commit()
            return jsonify(
                status='success',
            )
    else:
        return jsonify(
            status='error. Missing Data',
        )


@app.route('/api/admin/login', methods=['GET', 'POST'])
def Adminlogin():
    if request.method == 'POST' and 'email' in request.form and 'password' in request.form:
        email = request.form['email']
        password = request.form['password']
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM admin WHERE email = % s AND password = % s', (email, password,))
        account = cursor.fetchone()
        if account is not None:
            return jsonify(
                status='success',
            )
        else:
            return jsonify(
                status='Incorrect Credentials!!',
            )
    else:
        return jsonify(
            status='error. Missing Data',
        )


@app.route('/api/admin/getUsers', methods=['POST'])
def get_users():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    user = request.form['type']
    print(request.form)
    if user == "notes":
        print("hii")
        cursor.execute('SELECT * FROM notes where email="{}" order by created_date desc'.format(request.form['email']))
    elif user == "doctors-a":
        cursor.execute('SELECT * FROM doctors,hospital where doctors.hos_email=hospital.hos_email')
    elif user == "doctors":
        cursor.execute('SELECT * FROM doctors where hos_email="{}"'.format(request.form['email']))
    elif user == "hospitals":
        cursor.execute('SELECT * FROM hospital,places where stat="active" and hospital.place_id=places.place_id')
    elif user == "blogs":
        cursor.execute('SELECT * FROM blogs,blog_category where blogs.cat_id=blog_category.cat_id')
    elif user == "blogs-d":
        cursor.execute('SELECT * FROM blogs,blog_category where blogs.cat_id=blog_category.cat_id and blog_id={}'
                       .format(request.form['id']))
    elif user == "appointments":
        cursor.execute('SELECT * FROM appointments,doctors where appointments.email="{}" and '
                       'appointments.doc_email=doctors.doc_email order by created_date desc'.format(
            request.form['email']))
    elif user == "dialysis_schedule":
        cursor.execute('SELECT * FROM dialysis_schedule,hospital where dialysis_schedule.email="{}" and '
                       'dialysis_schedule.hos_email=hospital.hos_email order by created_date desc'.format(
            request.form['email']))

    elif user == "appointments-d":
        print(request.form['email'])
        cursor.execute('SELECT * FROM appointments,users where appointments.doc_email="{}" and '
                       'appointments.email=users.email order by created_date desc'.format(request.form['email']))

    elif user == "patient-notes":
        print(request.form['email'])
        cursor.execute('SELECT * FROM appointments,users,doctors where appointments.doc_email in (select doc_email '
                       'from doctors where hos_email="{}") and appointments.email=users.email '
                       'order by created_date desc'.format(request.form['email']))
    elif user == "dialysis_schedule-h":
        print(request.form['email'])
        cursor.execute('SELECT * FROM dialysis_schedule,users where dialysis_schedule.hos_email="{}" and '
                       'dialysis_schedule.email=users.email order by created_date desc'.format(request.form['email']))

    elif user == "patient-req":
        print(request.form['email'])
        cursor.execute('SELECT *,patient_req.stat as req FROM users,patient_req where users.email in '
                       '(select email from patient_req where email'
                       ' in(select email from appointments where doc_email="{}") order by created_time desc) '
                       'and patient_req.email=users.email'.format(request.form['email']))

    elif user == "patients-d":
        print(request.form['email'])
        cursor.execute('SELECT distinct * FROM appointments,users where appointments.doc_email="{}" and '
                       'appointments.email=users.email order by created_date desc'.format(request.form['email']))

    elif user == "donor-requests":
        print(request.form['email'])
        cursor.execute('SELECT * FROM patient_req where req_id not in (select req_id from donor_req where '
                       'donor_email="{}") order by created_time desc'.format(request.form['email']))

    elif user == "donor-req":
        print(request.form['email'])
        cursor.execute('SELECT *,donor_req.stat as donor_stat FROM donor_req,patient_req where '
                       'donor_req.req_id=patient_req.req_id and donor_req.donor_email="{}" '
                       'order by donor_req.created_date desc'.format(request.form['email']))

    elif user == "donor-app":
        print(request.form['id'])
        cursor.execute('SELECT * FROM donor_req,donors where '
                       'donor_req.req_id={} and donor_req.donor_email=donors.email and donor_req.stat!="d"'
                       'order by donor_req.created_date desc'.format(request.form['id']))

    else:
        cursor.execute('SELECT * FROM ' + user)
    if user == "blog-d":
        users = cursor.fetchone()
    else:
        users = cursor.fetchall()
    print(users)
    print(len(users))
    if users is not None:
        return jsonify(
            users
        )
    else:
        return jsonify(
            status='No Data',
        )


@app.route('/api/admin/getPlace/', methods=['POST'])
def get_places():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT * FROM places')
    places = cursor.fetchall()
    if places is not None:
        return jsonify(
            places
        )
    else:
        return jsonify(
            status='No Data',
        )


@app.route('/api/create_place', methods=['POST'])
def add_places():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    place = request.form['place']
    place = place.upper()
    cursor.execute('SELECT * FROM places where place_name = "{}"'.format(place))
    places = cursor.fetchall()
    print(places)
    if len(places) > 0:
        return jsonify(
            status="This Place is already added"
        )
    else:
        cursor.execute('INSERT INTO places(place_name) VALUES ("{}")'.format(place))
        mysql.connection.commit()
        return jsonify(
            status='success', )


@app.route('/api/admin/getCat/', methods=['POST'])
def get_cat():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT * FROM blog_category')
    places = cursor.fetchall()
    if places is not None:
        return jsonify(
            places
        )
    else:
        return jsonify(
            status='No Data',
        )


@app.route('/api/create_cat', methods=['POST'])
def add_cat():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    place = request.form['cat']
    place = place.upper()
    cursor.execute('SELECT * FROM blog_category where cat_name = "{}"'.format(place))
    data = cursor.fetchall()
    print(data)
    if len(data) > 0:
        return jsonify(
            status="This Category is already added"
        )
    else:
        cursor.execute('INSERT INTO blog_category(cat_name) VALUES ("{}")'.format(place))
        mysql.connection.commit()
        return jsonify(
            status='success', )


@app.route('/api/add_article/', methods=['POST'])
def add_article():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cat = request.form['cat']
    title = request.form['title']
    desc = request.form['desc']
    img = request.files['img']
    c_date = datetime.datetime.now()
    fname = secure_filename(str(c_date) + img.filename)
    img.save(os.path.join('./static/images/', fname))
    cursor.execute('INSERT INTO blogs(cat_id,title,description,img) VALUES ({},"{}","{}","{}")'
                   .format(cat, title, desc, fname))
    mysql.connection.commit()
    return jsonify(
        status='success', )


@app.route('/api/edit_article/', methods=['POST'])
def edit_article():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cat = request.form['cat']
    title = request.form['title']
    desc = request.form['desc']
    _id = request.form['id']
    cursor.execute('update blogs set cat_id={},title="{}",description="{}" where blog_id = {}'
                   .format(cat, title, desc, _id))
    mysql.connection.commit()
    return jsonify(
        status='success', )


# User Side API Starts here


@app.route('/api/user/Details/', methods=['POST'])
def details():
    if request.method == 'POST' and 'email' in request.form:
        email = request.form['email']
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        if request.form['type'] == "doctors":
            cursor.execute('SELECT * FROM doctors WHERE doc_email = "{}"'.format(email))
        else:
            cursor.execute('SELECT * FROM users WHERE email = "{}"'.format(email))
        detail = cursor.fetchone()
        return jsonify(detail)
    elif request.method == 'POST' and 'id' in request.form:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        _id = request.form['id']
        if request.form['type'] == "blog":
            cursor.execute('SELECT * FROM blogs WHERE blog_id = "{}"'.format(_id))
        detail = cursor.fetchone()
        return jsonify(detail)
    else:
        return jsonify(status="error")


@app.route('/api/edit/user/', methods=['POST'])
def update_profile():
    print(request.form)
    print(request.files)
    if request.method == 'POST' and 'email' in request.form and 'name' in request.form:
        name = request.form['name']
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        phone = request.form['phone']
        email = request.form['email']

        if request.form['type'] == "doctors":
            cursor.execute(
                'update doctors set doc_name = %s ,doc_phone = %s where doc_email = %s',
                (name, phone, email))
        else:
            c_date = datetime.datetime.now()
            img = request.files['img']
            fname = secure_filename(str(c_date) + img.filename)
            img.save(os.path.join('./static/profile/', fname))

            cursor.execute(
                'update users set name = %s ,img = %s,phone = %s where email = %s',
                (name, fname, phone, email))
        mysql.connection.commit()
        return jsonify(
            status="success"
        )
    else:
        return jsonify(
            status='error', )


@app.route('/api/login', methods=['POST'])
def login():
    if request.method == 'POST' and 'email' in request.form and 'password' in request.form:
        email = request.form['email']
        password = request.form['password']
        user = request.form['type']
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        print(user)
        if user == "doctors":
            cursor.execute('SELECT * FROM ' + user + ' WHERE doc_email = % s AND password = % s', (email, password,))
        elif user == "hospital":
            cursor.execute('SELECT * FROM ' + user + ' WHERE hos_email = % s AND password = % s', (email, password,))
        else:
            cursor.execute('SELECT * FROM ' + user + ' WHERE email = % s AND password = % s', (email, password,))
        account = cursor.fetchone()
        print(account)
        if account is not None:
            if user == "hospital" or user == "doctors":
                if account['stat'] == 'inactive':
                    return jsonify(
                        status='This account is not approved by the Department. Please check later..',
                    )
                else:
                    return jsonify(
                        status='success',
                    )
            elif user == "users":
                return jsonify(
                    status='success',
                    name=account['name']
                )
            else:
                return jsonify(
                    status='success',
                )
        else:
            return jsonify(
                status='Incorrect Credentials',
            )
    else:
        return jsonify(
            status='error. Missing Data',
        )


@app.route('/api/signup', methods=['POST'])
def register():
    if request.method == 'POST' and 'name' in request.form and 'phone' in request.form and 'password' in request.form \
            and 'type' in request.form and 'email' in request.form:
        username = request.form['name']
        password = request.form['password']
        email = request.form['email']
        phone = request.form['phone']
        print(username, phone, email, password)
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        if request.form['type'] != "doctors":
            cursor.execute('SELECT * FROM ' + request.form['type'] + ' WHERE email = %s', (email,))
        else:
            cursor.execute('SELECT * FROM ' + request.form['type'] + ' WHERE doc_email = "' + request.form['email']
                           + '" and stat="a" ')
        account = cursor.fetchone()
        if account is not None:
            return jsonify(
                status='Error: Account Already Exists..',
            )
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            return jsonify(
                status='Invalid email address !',
            )
        elif not re.match(r'[A-Za-z]+', username):
            return jsonify(
                status='Name must contain only characters!',
            )
        elif len(phone) != 10:
            return jsonify(
                status='Phone number must contain 10 digits!',
            )
        elif not username or not password or not email or not phone:
            return jsonify(
                status='Error: Missing Data',
            )
        else:
            if request.form['type'] == 'doctors':

                cursor.execute('INSERT INTO ' + request.form['type'] + '(doc_name,doc_email,doc_phone,password'
                                                                       ',hos_email) VALUES'
                                                                       '(% s, % s, % s, % s, % s)',
                               (username, email, phone, password, request.form['hos_email']))
            else:
                cursor.execute('INSERT INTO ' + request.form['type'] + '(name,email,phone,password) VALUES '
                                                                       '(% s, % s, % s, % s)', (username, email, phone,
                                                                                                password))
            mysql.connection.commit()
            return jsonify(
                status='success', )
    else:
        return jsonify(
            status='error', )


@app.route('/api/ops', methods=['POST'])
def op_booking():
    print(request.form)
    if request.method == 'POST' and 'email' in request.form and 'op' in request.form:
        email = request.form['email']
        op = request.form['op']
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        if request.form['type'] == "hospital":
            cursor.execute('update hospital set stat = "{}" where hos_email = "{}"'.format(op, email))
        else:
            cursor.execute('update doctors set stat = "{}" where doc_email = "{}"'.format(op, email))
        mysql.connection.commit()
        return jsonify(status='Success')
    elif request.method == 'POST' and 'id' in request.form and 'op' in request.form:
        _id = request.form['id']
        _type = request.form['type']
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        if _type == "blogs":
            cursor.execute('delete from blogs where blog_id = {}'.format(_id))
        elif _type == "patient-req":
            print(request.form)
            _id = request.form['id']
            op = request.form['op']
            cursor.execute('update patient_req set stat = "{}" where req_id = {}'.format(op, _id))
        elif _type == "donor-req":
            print(request.form)
            _id = request.form['id']
            op = request.form['op']
            req_id = request.form['rid']
            cursor.execute('update donor_req set stat = "{}" where dreq_id = {}'.format(op, _id))
            if op == "s":
                cursor.execute('update patient_req set stat = "{}" where req_id in '
                               '(select req_id from donor_req where dreq_id={})'.format(op, _id))
                cursor.execute('update donor_req set stat = "d" where req_id = {} and dreq_id!={}'
                               .format(req_id, _id))

        else:
            cursor.execute('delete from services where serv_id = {}'.format(_id))
        mysql.connection.commit()
        return jsonify(status='Success')
    else:
        return jsonify(
            status='Error'
        )


@app.route('/api/admin/getServices/', methods=['POST'])
def get_services():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    email = request.form['email']
    cursor.execute('SELECT * FROM services where hos_email="{}"'.format(email))
    services = cursor.fetchall()
    if services is not None:
        return jsonify(
            services
        )
    else:
        return jsonify(
            status='No Data',
        )


@app.route('/api/create_service', methods=['POST'])
def add_services():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    service = request.form['services']
    service = service.upper()
    email = request.form['email']
    cursor.execute('SELECT * FROM services where name = "{}" and hos_email="{}"'.format(service, email))
    places = cursor.fetchall()
    print(places)
    if len(places) > 0:
        return jsonify(
            status="This Service is already added"
        )
    else:
        cursor.execute('INSERT INTO services(name,hos_email) VALUES ("{}","{}")'.format(service, email))
        mysql.connection.commit()
        return jsonify(
            status='success', )


@app.route('/api/bookings', methods=['POST'])
def get_booking():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    if request.form['type'] == "a":
        cursor.execute('SELECT * FROM appointments where start>="{}" and end<="{}" and doc_email="{}"'
                       .format(request.form['start'], request.form['end'], request.form['doc_email']))
    else:
        cursor.execute('SELECT * FROM dialysis_schedule where start>="{}" and end<="{}" and hos_email="{}"'
                       .format(request.form['start'], request.form['end'], request.form['doc_email']))
    data = cursor.fetchall()
    if data is not None:
        return jsonify(
            data
        )
    else:
        return jsonify(
            status='No Data',
        )


@app.route('/api/create_bookings', methods=['POST'])
def add_booking():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    if request.form['type'] == "a":
        cursor.execute('SELECT * FROM appointments where start>="{}" and end<="{}" and doc_email="{}"'
                       .format(request.form['start'], request.form['end'], request.form['doc_email']))
        data = cursor.fetchall()
        print(data)
        if len(data) > 0:
            return jsonify(
                status="Slot Filled..",
            )
        else:
            start_date = re.search(r'\d{4}-\d{2}-\d{2}', request.form['start']).group()
            print(start_date)
            cursor.execute('SELECT * FROM appointments where date(start)="{}" and email="{}"'
                           .format(start_date, request.form['email']))
            data = cursor.fetchall()
            print(data)
            if len(data) > 0:
                return jsonify(
                    status="You've already booked a slot today...",
                )
            else:
                try:
                    cursor.execute('insert into appointments(start,end,doc_email,email) values ("{}","{}","{}","{}")'
                                   .format(request.form['start'], request.form['end'], request.form['doc_email']
                                           , request.form['email']))
                    mysql.connection.commit()

                    cursor.execute('SELECT app_id FROM appointments where email="{}" order by app_id desc limit 1'
                                   .format(request.form['email']))

                    row = cursor.fetchone()
                    _id = row['app_id']
                    print(_id)
                    note = "Scheduled Appointment on '{}' to '{}'".format(request.form['start'], request.form['end'])
                    cursor.execute('insert into notes(note_type,note_matter,ref_id,email) values ("{}","{}","{}",'
                                   '"{}")'.format("a", note, _id, request.form['email']))

                    return jsonify(
                        status="Done! Appointment Scheduled...",
                    )
                except:
                    return jsonify(
                        status="Err..",
                    )
    else:
        cursor.execute('SELECT * FROM dialysis_schedule where start>="{}" and end<="{}" and hos_email="{}"'
                       .format(request.form['start'], request.form['end'], request.form['doc_email']))
        data = cursor.fetchall()
        print(data)
        if len(data) > 0:
            return jsonify(
                status="Slot Filled..",
            )
        else:
            start_date = re.search(r'\d{4}-\d{2}-\d{2}', request.form['start']).group()
            print(start_date)
            cursor.execute('SELECT * FROM dialysis_schedule where date(start)="{}" and email="{}"'
                           .format(start_date, request.form['email']))
            data = cursor.fetchall()
            print(data)
            if len(data) > 0:
                return jsonify(
                    status="You've already booked a slot today...",
                )
            else:
                try:
                    cursor.execute('insert into dialysis_schedule(start,end,hos_email,email) values ("{}","{}","{}",'
                                   '"{}")'.format(request.form['start'], request.form['end'],
                                                  request.form['doc_email'], request.form['email']))

                    mysql.connection.commit()

                    cursor.execute('SELECT sc_id FROM dialysis_schedule where email="{}" order by sc_id desc limit 1'
                                   .format(request.form['email']))
                    row = cursor.fetchone()
                    _id = row['sc_id']
                    note = "Scheduled Dialysis on '{}' to '{}'".format(request.form['start'], request.form['end'])
                    cursor.execute('insert into notes(note_type,note_matter,ref_id,email) values ("{}","{}","{}",'
                                   '"{}")'.format("d", note, _id, request.form['email']))
                    mysql.connection.commit()
                    return jsonify(
                        status="Done! Appointment Scheduled...",
                    )
                except:
                    return jsonify(
                        status="Err..",
                    )


@app.route('/api/cancel_bookings', methods=['POST'])
def cancel_bookings():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    try:
        if "app_id" in request.form:
            cursor.execute('delete from appointments where app_id={}'.format(request.form['id']))
            cursor.execute('delete from notes where ref_id={} and note_type="a"'.format(request.form['id']))
        else:
            cursor.execute('delete from dialysis_schedule where sc_id={}'.format(request.form['id']))
            cursor.execute('delete from notes where ref_id={} and note_type="d"'.format(request.form['id']))

        mysql.connection.commit()
        return jsonify(
            status="Done! Appointment Cancelled...",
        )
    except:
        return jsonify(
            status="Err..",
        )


@app.route('/api/manage_dialysis', methods=['POST'])
def manage_dialysis():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    try:
        cursor.execute('update users set dialysis_req={} where email="{}"'
                       .format(request.form['op'], request.form['email']))
        mysql.connection.commit()
        return jsonify(
            status="Done! Appointment Cancelled...",
        )
    except:
        return jsonify(
            status="Err..",
        )


@app.route('/api/add_note', methods=['POST'])
def add_note():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    email = request.form['email']
    note_matter = request.form['matter']
    try:
        cursor.execute('INSERT INTO notes(email,note_matter,note_type,ref_id) VALUES ("{}","{}","o",-1)'
                       .format(email, note_matter))
        mysql.connection.commit()
        return jsonify(status='success')
    except:
        return jsonify(status='error')


@app.route('/api/create_req', methods=['POST'])
def add_req():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    try:
        if "req_id" not in request.form:
            email = request.form['email']
            note_matter = request.form['matter']
            cursor.execute('INSERT INTO patient_req(email,matter) VALUES ("{}","{}")'
                           .format(email, note_matter))
            mysql.connection.commit()
        else:
            _id = request.form['req_id']
            email = request.form['email']
            note_matter = request.form['matter']
            cursor.execute('SELECT * FROM donor_req WHERE donor_email = "' + request.form['email']
                           + '" and stat="s" ')
            data = cursor.fetchone()
            if data is not None:
                return jsonify(
                    status="Error: You've donated before...",
                )
            else:
                cursor.execute('SELECT * FROM donor_req WHERE donor_email = "' + request.form['email']
                               + '" and req_id={}'.format(_id))
                data = cursor.fetchone()
                if data is not None:
                    return jsonify(
                        status="Error: You've applied for this requirement before...",
                    )
                else:
                    cursor.execute('INSERT INTO donor_req(donor_email,req_note,req_id) VALUES ("{}","{}",{})'
                               .format(email, note_matter, _id))
            mysql.connection.commit()
        return jsonify(status='success')
    except:
        return jsonify(status='error')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
