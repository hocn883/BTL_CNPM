from flask import render_template, Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:202005@localhost:3306/karaoke?charset=utf8mb4"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True
<<<<<<< HEAD
app.config["SECRET_KEY"] = "your-secret-key"
login=LoginManager(app)
=======
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True 
app.secret_key = "02863f491c32c9ad309218dfb861afcb6fb7c079b413a9678bb76b268820383a"
>>>>>>> origin/main
db = SQLAlchemy(app=app)
