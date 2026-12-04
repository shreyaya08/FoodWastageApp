from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime, timedelta

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    


class FoodDonation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('user.id'))

    donor = db.relationship('User', backref='donations')

    food_type = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.String(50))
    cooking_time = db.Column(db.DateTime, nullable=False)
    photo_filename = db.Column(db.String(200))
    delivery_option = db.Column(db.String(50))
    status = db.Column(db.String(20), default='available')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def is_expired(self):
        return datetime.now() - self.cooking_time > timedelta(hours=6)


class ReceiverAcceptance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    food_id = db.Column(db.Integer, db.ForeignKey('food_donation.id'))
    accepted = db.Column(db.Boolean)
    feedback = db.Column(db.String(200))
