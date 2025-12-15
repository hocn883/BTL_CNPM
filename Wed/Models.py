import json
from datetime import datetime
from _init_ import db,app
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean, DateTime, Enum, Text
from sqlalchemy.orm import relationship
from flask_login import UserMixin
from enum import Enum as RoleEnum
import hashlib


class UserRole(RoleEnum):
    USER = 1
    ADMIN = 2

class Base(db.Model):
    __abstract__=True
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), nullable=False)
    active = Column(Boolean, default=True)
    created_date = Column(DateTime, default=datetime.now())

    def __str__(self):
        return self.name

class KhachHang(Base,UserMixin):
    username=Column(String(150) ,unique=True,nullable=False)
    password=Column(String(150),nullable=False)
    avatar = Column(String(300),default="https://res.cloudinary.com/dy1unykph/image/upload/v1740037805/apple-iphone-16-pro-natural-titanium_lcnlu2.webp")
    diachi=Column(String(300),nullable=False)
    email = Column(String(300),nullable=False)
    phone = Column(String(300),nullable=False)



class NhanVien(Base, UserMixin):
    username = Column(String(150), unique=True, nullable=False)
    password = Column(String(150), nullable=False)
    avatar = Column(String(300), default="https://res.cloudinary.com/dy1unykph/image/upload/v1740037805/apple-iphone-16-pro-natural-titanium_lcnlu2.webp")
    role = Column(Enum(UserRole), default=UserRole.USER)
if __name__=="__main__":
    with app.app_context():
        db.create_all()

