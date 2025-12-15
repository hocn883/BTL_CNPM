from flask import render_template, Flask, request, redirect

from Models import KhachHang
from _init_ import app
import dao
from flask_login import login_user, current_user,login_manager
import hashlib
@app.route("/",methods=["GET","POST"])
def index():
    cate=dao.load_Loaiphong()
    username=request.form.get("username")
    print(username)
    return render_template("index.html", cate=cate)
@app.route("/login", methods=["POST","GET"])
def login():
    username=request.form.get("username")
    return render_template("login.html")
@app.route("/create")
def logout():
    return render_template("create.html")
@app.route("/product")
def phonghat():
    return render_template("phonghat.html")
@app.route("/step02")
def step02():
    return render_template("step2.html")
@app.route("/step3")
def step03():
    return render_template("step3.html")
@app.route("/home")
def home():
    return render_template("Home.html")
@app.route("/nhanvien")
def nhanvien():
    return render_template("nhanvien.html")
if(__name__ == "__main__"):

    app.run(debug=True)
