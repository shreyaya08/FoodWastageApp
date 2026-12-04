from app import app
from models import db, User, FoodDonation
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

with app.app_context():
    db.create_all()
    print("Database tables created successfully!")

    # Add test users with hashed passwords
    users = [
        User(username='admin1', email='admin@example.com', password=generate_password_hash('Admin@123'), role='admin'),
        User(username='donor1', email='donor1@example.com', password=generate_password_hash('Donor@123'), role='donor'),
        User(username='receiver1', email='receiver1@example.com', password=generate_password_hash('Receiver@123'), role='receiver'),
        ]
    db.session.add_all(users)
    db.session.commit()
    print("Test users added successfully!")

    # Add sample food donations - The provided code retrieves user IDs from a database using Flask-SQLAlchemy
    donor1_id = User.query.filter_by(username='donor1').first().id
    donor2_id = User.query.filter_by(username='donor2').first().id

    food_items = [
        FoodDonation(donor_id=donor1_id, food_type='Sandwiches', quantity='20',
                     cooking_time=datetime.now() - timedelta(hours=2), delivery_option='Self-delivery'),
        FoodDonation(donor_id=donor1_id, food_type='Salad', quantity='10',
                     cooking_time=datetime.now() - timedelta(hours=1), delivery_option='Dunzo'),
        FoodDonation(donor_id=donor2_id, food_type='Pizza', quantity='15',
                     cooking_time=datetime.now() - timedelta(hours=3), delivery_option='Self-delivery'),
        FoodDonation(donor_id=donor2_id, food_type='Fruits', quantity='25',
                     cooking_time=datetime.now() - timedelta(hours=2), delivery_option='Porter'),
    ]
    db.session.add_all(food_items)
    db.session.commit()
    print("Sample food donations added successfully!")

    print("\n Setup complete! Use these test accounts:")
    print("Admin: admin@example.com / Admin@123")
    print("Donor1: donor1@example.com / Donor@123")
    print("Donor2: donor2@example.com / Donor@456")
    print("Receiver1: receiver1@example.com / Receiver@123")
    print("Receiver2: receiver2@example.com / Receiver@456")
