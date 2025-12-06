import base64

from flask import abort
from app.models import AuthToken, User
from . import db, login_manager, bcrypt
import flask_login
from captcha.image import ImageCaptcha
import random

@login_manager.user_loader
def user_loader(user_id):
    return User.query.filter_by(id=user_id).first()

def register_user(email, password):
    if User.query.filter_by(email=email).first() != None:
        return False
    
    password = bcrypt.generate_password_hash(password)
    new_user = User(email=email, password=password, is_confirmed=False)
    db.session.add(new_user)    
    db.session.commit()

    confirm_email(new_user)
    flask_login.login_user(new_user)

    return True

def send_email_confirmation(email, token):
    import smtplib
    from email.mime.text import MIMEText

    sender_email = "test@example.com"
    receiver_email = email

    msg = MIMEText(f"Please confirm your email")
    msg["Subject"] = f"Please confirm your email by this code: {token}"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    #Використовуємо локальний SMTP сервер для тестування
    with smtplib.SMTP("localhost", 1025) as server:
        server.sendmail(sender_email, receiver_email, msg.as_string())


def confirm_email(user):
    new_token = AuthToken(user_id=user.id, token=''.join( str(random.randrange(0, 9)) for i in range(5)))
    db.session.add(new_token)
    db.session.commit()

    send_email_confirmation(email=user.email, token=new_token.token)

    return new_token.token

def confirm_email_token(user_id, token):
    auth_token = AuthToken.query.filter_by(user_id=user_id).first()
    if not auth_token:
        return abort(400)

    if auth_token.token == token:
        user = User.query.filter_by(id=user_id).first()
        user.is_confirmed = True
        db.session.delete(auth_token)
        db.session.commit()
        return True
    else:
        return False


def login_user(email, password):
    user = User.query.filter_by(email=email).first()
    if not user:
        return 'Такого користувача не існує!', 'danger'
    if bcrypt.check_password_hash(user.password, password):
        flask_login.login_user(user)
        return 'Вхід успішний!', 'success'
    else:
        return 'Неправильний логін або пароль!', 'danger'

def create_captcha():
    random_text = ''.join(random.choices('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=5))
    image = ImageCaptcha(width=280, height=90)
    data = image.generate(random_text).read()
    b64 = base64.b64encode(data).decode("utf-8")

    return random_text, b64