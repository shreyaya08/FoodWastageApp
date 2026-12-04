from app import app
from models import db, User, FoodDonation
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

with app.app_context():
    # Reset database
    db.drop_all()
    db.create_all()

    print("Database tables created successfully!")

    # Create users
    users = [
        User(
            username='admin1',
            email='admin@example.com',
            password=generate_password_hash('Admin@123'),
            role='admin'
        ),
        User(
            username='donor1',
            email='donor1@example.com',
            password=generate_password_hash('Donor@123'),
            role='donor'
        ),
        User(
            username='receiver1',
            email='receiver2@example.com',
            password=generate_password_hash('Receiver@456'),
            role='receiver'
        ),
         ]

    db.session.add_all(users)
    db.session.commit()
    print("Test users added successfully!")

    # Add sample food donation
    donor = User.query.filter_by(username='donor1').first()

    food = FoodDonation(
        donor_id=donor.id,
        food_type='Sandwiches',
        quantity='20',
        cooking_time=datetime.now() - timedelta(hours=2),
        delivery_option='Self-delivery'
    )

    db.session.add(food)
    db.session.commit()
    print("Sample food donation added!")

    print("\nSetup complete!")
    print("Admin: admin@example.com / Admin@123")
    print("Donor: donor1@example.com / Donor@123")
    print("Receiver: receiver1@example.com / Receiver@123")
