import os
from flask import Flask, render_template, request, redirect, flash, url_for
from werkzeug.utils import secure_filename
from register import register_yourself
from mark_attendance import mark_your_attendance
from config import UPLOAD_DIR, ALLOWED_EXTENSIONS

app = Flask(__name__)
app.secret_key = 'super-secret-key-change-me'
app.config['UPLOAD_FOLDER'] = UPLOAD_DIR
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/registration', methods=['GET', 'POST'])
def registration():
    if request.method == 'POST':
        student_id = request.form.get('Student_id', '').strip()
        file = request.files.get('image')

        if not student_id:
            flash('Please enter a valid student ID.', 'warning')
            return redirect(url_for('registration'))

        if not file or file.filename == '':
            flash('Please upload a face image for registration.', 'warning')
            return redirect(url_for('registration'))

        if not allowed_file(file.filename):
            flash('Invalid file type. Please upload PNG, JPG, or JPEG image.', 'warning')
            return redirect(url_for('registration'))

        filename = secure_filename(f"{student_id}_{file.filename}")
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(upload_path)

        success, message = register_yourself(student_id, upload_path)
        flash(message, 'success' if success else 'danger')
        return redirect(url_for('registration'))

    return render_template('register.html')


@app.route('/attendance', methods=['GET', 'POST'])
def attendance():
    if request.method == 'POST':
        file = request.files.get('image')

        if not file or file.filename == '':
            flash('Please upload a face image for attendance.', 'warning')
            return redirect(url_for('attendance'))

        if not allowed_file(file.filename):
            flash('Invalid file type. Please upload PNG, JPG, or JPEG image.', 'warning')
            return redirect(url_for('attendance'))

        filename = secure_filename(file.filename)
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(upload_path)

        success, message = mark_your_attendance(upload_path)
        flash(message, 'success' if success else 'danger')
        return redirect(url_for('attendance'))

    return render_template('attendance.html')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
