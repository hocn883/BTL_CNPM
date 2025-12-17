from flask import render_template, Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = \
	("mysql+pymysql://avnadmin:AVNS_VQHp888d0ata6GS2SGv@mysql-b836a40-anbui5948-65ff.f.aivencloud.com"
	 ":13728/karaoke")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True
app.config["SECRET_KEY"] = "your-secret-key"
login=LoginManager(app)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True 
app.config["SECRET_KEY"] = "02863f491c32c9ad309218dfb861afcb6fb7c079b413a9678bb76b268820383a"
login_manager = LoginManager(app)
db = SQLAlchemy(app=app)
