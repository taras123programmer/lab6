from flask import *
from flask import current_app as app
from app import user_service
from app.models import User
import re
from flask_login import current_user, logout_user

password_pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$'

@app.route("/sign_up", methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if 'email' in request.form and 'password' in request.form and 'confirm_password' in request.form and (
        'captcha' in request.form):
            email = request.form['email']
            password = request.form['password']
            confirm_password = request.form['confirm_password']
            captcha = request.form['captcha']

            if password != confirm_password:
                flash('Паролі не співпадають!', 'danger')
                return redirect("/sign_up")
            
            if not re.match(password_pattern, password):
                flash('Пароль повинен містити мінімум 8 символів, включаючи великі та малі літери, цифри та спеціальні символи.', 'danger')
                return redirect("/sign_up")
            
            if captcha != session.get("captcha_text", ""):
                flash('Неправильна CAPTCHA!', 'danger')
                return redirect("/sign_up")
            
            if user_service.register_user(email, password):
                #flash('Реєстрація успішна!', 'success')
                return redirect("/confirm_email")
            else:
                flash('Такий користувач вже зареєстрований!', 'danger')
                return redirect("/sign_up")
        else:
            abort(400)

    else:
        captha_text, captcha_image = user_service.create_captcha()
        session["captcha_text"] = captha_text

        return render_template("register.html", captcha_image=captcha_image)    

@app.route("/login")
def login():
    if 'email' in request.args and 'password' in request.args:
        email = request.args['email']
        password = request.args['password']
        message, category = user_service.login_user(email, password)
        flash(message, category)
        return redirect('/')

    else:
        return render_template("login.html")
    
@app.route("/logout")
def logout():
    logout_user()
    return redirect('/login')

@app.route("/")
def profile():
    if not current_user.is_authenticated:
        return redirect('/login')
    if not current_user.is_confirmed:
        return redirect('/confirm_email')
    
    return render_template("profile.html",user=current_user)

@app.route("/confirm_email")
def confirm_email():       
    if not current_user.is_authenticated:
        return redirect('/login')
    
    if 'token' in request.args:
        token = request.args['token']

        if user_service.confirm_email_token(current_user.id, token):
            flash('Реєстрація пройшла успішно!', 'success')
            return redirect('/')
        else:
            flash('Невірний токен підтвердження!', 'danger')
            return redirect('/confirm_email')
 
    
    return render_template("confirm_email.html", email=current_user.email)
