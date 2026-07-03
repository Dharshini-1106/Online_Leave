import os
from dotenv import load_dotenv
load_dotenv()
class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key')
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb+srv://2315060_db_user:YourMongoPassword@cluster0.gmlkfxd.mongodb.net/leave_management?retryWrites=true&w=majority')
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.getenv('MAIL_USERNAME', '2315060@nec.edu.in')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD', 'wxprbofxvvoobfml')  