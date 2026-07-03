from pymongo import MongoClient
from flask_login import UserMixin
from datetime import datetime
from bson import ObjectId
from config import Config

try:
    client = MongoClient(Config.MONGO_URI)
    db = client['leave_management']
    # Test connection
    client.admin.command('ping')
    print("Connected to MongoDB Atlas successfully!")
except Exception as e:
    print(f"Failed to connect to MongoDB: {e}")
    db = None

class User(UserMixin):
    def __init__(self, username, email, password, is_admin=False, is_staff=False):
        self.username = username
        self.email = email
        self.password = password
        self.is_admin = is_admin
        self.is_staff = is_staff
        self._id = None

    @staticmethod
    def get_by_username(username):
        if db is None:
            return None
        user_data = db.users.find_one({'username': username})
        if user_data:
            return User(user_data['username'], user_data['email'], user_data['password'], user_data.get('is_admin', False), user_data.get('is_staff', False))
        return None

    @staticmethod
    def get_by_id(user_id):
        if db is None:
            return None
        user_data = db.users.find_one({'_id': ObjectId(user_id)})
        if user_data:
            return User(user_data['username'], user_data['email'], user_data['password'], user_data.get('is_admin', False), user_data.get('is_staff', False))
        return None

    def get_id(self):
        if db is None:
            return None
        user_data = db.users.find_one({'username': self.username})
        return str(user_data['_id']) if user_data else None

    def save(self):
        if db is None:
            return
        db.users.insert_one({
            'username': self.username,
            'email': self.email,
            'password': self.password,
            'is_admin': self.is_admin,
            'is_staff': self.is_staff
        })

class Leave:
    def __init__(self, user_id, start_date, end_date, reason, status='Pending'):
        self.user_id = user_id
        self.start_date = start_date
        self.end_date = end_date
        self.reason = reason
        self.status = status
        self.created_at = datetime.utcnow()

    def save(self):
        if db is None:
            return None
        return db.leaves.insert_one({
            'user_id': self.user_id,
            'start_date': self.start_date,
            'end_date': self.end_date,
            'reason': self.reason,
            'status': self.status,
            'created_at': self.created_at
        }).inserted_id

    @staticmethod
    def get_by_user(user_id):
        if db is None:
            return []
        return list(db.leaves.find({'user_id': user_id}))

    @staticmethod
    def get_all():
        if db is None:
            return []
        return list(db.leaves.find())

    @staticmethod
    def update_status(leave_id, status):
        if db is None:
            return
        db.leaves.update_one({'_id': ObjectId(leave_id)}, {'$set': {'status': status}})
