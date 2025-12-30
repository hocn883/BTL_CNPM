from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = (
	"mysql+pymysql://avnadmin:AVNS_VQHp888d0ata6GS2SGv@mysql-b836a40-anbui5948-65ff.f.aivencloud.com"
	":13728/karaoke"
)

# app.config["SQLALCHEMY_DATABASE_URI"] = (
# 	"mysql+pymysql://admin:admin123@karaoke-db.cj8eigg460g6.ap-southeast-1.rds"
# 	".amazonaws.com"
# 	":3306/karaoke"
# )

app.secret_key = "02863f491c32c9ad309218dfb861afcb6fb7c079b413a9678bb76b268820383a"

db = SQLAlchemy(app)
login = LoginManager(app)


