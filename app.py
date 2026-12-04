from flask import Flask, render_template, redirect, url_for, request, flash
from config import Config
from models import db, User, FoodDonation, ReceiverAcceptance
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Create upload folder
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ------------------- ROUTES -------------------

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            if user.role == 'donor':
                return redirect(url_for('donor_dashboard'))
            elif user.role == 'receiver':
                return redirect(url_for('receiver_dashboard'))
            elif user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid email or password')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        if User.query.filter_by(email=email).first():
            flash('Email already registered')
        else:
            hashed_password = generate_password_hash(password, method='sha256')
            user = User(username=username, email=email, password=hashed_password, role=role)
            db.session.add(user)
            db.session.commit()
            flash('Registration successful! Login now.')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# ------------------- DONOR -------------------

@app.route('/donor', methods=['GET'])
@login_required
def donor_dashboard():
    if current_user.role != 'donor':
        flash('Unauthorized access')
        return redirect(url_for('login'))
    donations = FoodDonation.query.filter_by(donor_id=current_user.id).all()
    return render_template('donor_dashboard.html', donations=donations)

@app.route('/donor/add', methods=['GET', 'POST'])
@login_required
def add_food():
    if current_user.role != 'donor':
        flash('Unauthorized access')
        return redirect(url_for('login'))
    if request.method == 'POST':
        food_type = request.form['food_type']
        quantity = request.form['quantity']
        cooking_time = datetime.strptime(request.form['cooking_time'], '%Y-%m-%dT%H:%M')
        delivery_option = request.form['delivery_option']
        photo = request.files['photo']
        photo_filename = None
        if photo:
            filename = secure_filename(photo.filename)
            photo.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            photo_filename = filename
        donation = FoodDonation(
            donor_id=current_user.id,
            food_type=food_type,
            quantity=quantity,
            cooking_time=cooking_time,
            delivery_option=delivery_option,
            photo_filename=photo_filename
        )
        db.session.add(donation)
        db.session.commit()
        flash('Food added! [Email/SMS notification simulated]')
        return redirect(url_for('donor_dashboard'))
    return render_template('add_food.html')
@app.route('/donor/delete/<int:food_id>', methods=['POST'])
@login_required
def delete_food(food_id):
    if current_user.role != 'donor':
        flash('Unauthorized access')
        return redirect(url_for('login'))

    donation = FoodDonation.query.get_or_404(food_id)
    if donation.donor_id != current_user.id:
        flash('You cannot delete this food')
        return redirect(url_for('donor_dashboard'))
    if donation.photo_filename:
        photo_path = os.path.join(app.config['UPLOAD_FOLDER'], donation.photo_filename)
        if os.path.exists(photo_path):
            os.remove(photo_path)

    db.session.delete(donation)
    db.session.commit()
    flash('Food deleted successfully')
    return redirect(url_for('donor_dashboard'))


# ------------------- RECEIVER -------------------
@app.route('/receiver', methods=['GET'])
@login_required
def receiver_dashboard():
    if current_user.role != 'receiver':
        flash('Unauthorized access')
        return redirect(url_for('login'))

    time_limit = datetime.utcnow() - timedelta(hours=6)

    search_query = request.args.get('q')

    query = FoodDonation.query.filter(
        FoodDonation.status == 'available',
        FoodDonation.cooking_time >= time_limit
    )

    if search_query:
        query = query.filter(FoodDonation.food_type.ilike(f"%{search_query}%"))

    donations = query.all()

    return render_template('receiver_dashboard.html', donations=donations)

# --------------ACCEPT/REJECT------------------
@app.route('/receiver/accept/<int:food_id>')
@login_required
def accept_food(food_id):
    if current_user.role != 'receiver':
        flash('Unauthorized access')
        return redirect(url_for('login'))

    donation = FoodDonation.query.get(food_id)
    if donation:
        donation.status = 'accepted'
        db.session.commit()
        flash('Food accepted successfully')

    return redirect(url_for('receiver_dashboard'))


@app.route('/receiver/reject/<int:food_id>')
@login_required
def reject_food(food_id):
    if current_user.role != 'receiver':
        flash('Unauthorized access')
        return redirect(url_for('login'))

    donation = FoodDonation.query.get(food_id)
    if donation:
        donation.status = 'rejected'
        db.session.commit()
        flash('Food rejected successfully')

    return redirect(url_for('receiver_dashboard'))

# ------------------- ADMIN -------------------

@app.route('/admin', methods=['GET'])
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Unauthorized access')
        return redirect(url_for('login'))
    users = User.query.all()
    donations = FoodDonation.query.all()
    return render_template('admin_dashboard.html', users=users, donations=donations)

# ------------------- RUN -------------------

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
