from flask import Blueprint, render_template, redirect, url_for, flash, session
from flask_wtf import FlaskForm
from wtforms import StringField, EmailField, PasswordField, SubmitField
from wtforms.validators import Email, Length, DataRequired
from app.models import db, User

auth_bp = Blueprint("auth", __name__, url_prefix="/authentication")

class RegistrationForm(FlaskForm):
    name = StringField('Name',validators=[DataRequired()]) 
    username = StringField('Username',validators=[DataRequired()]) 
    email = EmailField('Email Address',validators=[DataRequired(),Email()])
    password = PasswordField('Password',validators=[DataRequired(),Length(min=10)])
    submit = SubmitField("Register")

class LoginForm(FlaskForm):
    username = StringField('Username',validators=[DataRequired()])
    password = PasswordField('Password',validators=[DataRequired(),Length(min=10)])
    submit = SubmitField("Login")


@auth_bp.route('/login',methods=['GET','POST'])
def login():
    form = LoginForm()
    if(form.validate_on_submit()):
        username = form.username.data.strip()
        password = form.password.data
        user = db.session.scalars(db.select(User).where(User.username == username)).first()
        if(user):
            if(user.password == password):
                session['username'] = username
                session['name'] = user.name
                flash('Successfully logged in!','success')
                return redirect(url_for('tasks.home'))
            else:
                flash('Invalid Password','warning')
        else:
            flash('Invalid username or account does not exist.','warning')
    return render_template('login.html',form=form)


@auth_bp.route('/register',methods=['GET','POST'])
def register():
    form = RegistrationForm()
    if (form.validate_on_submit()):
        name = form.name.data.strip()
        username = form.username.data.strip()
        password = form.password.data
        email = form.email.data.strip().lower()
        existing_user_name = User.query.filter_by(username=username).first()
        existing_user_email = User.query.filter_by(email=email).first()
        if(existing_user_name):
            flash('Username already exists. Please use a different username.','warning')
            return redirect(url_for('.register'))
        if(existing_user_email):
            flash('Email already exists. Please use a different email.','warning')
            return redirect(url_for('.register'))
        new_user = User(name=name,username=username,email=email,password=password)
        db.session.add(new_user)
        db.session.commit()
        flash('Account created successfully! Please proceed to login.','success')
        return redirect(url_for('.login'))
    return render_template('register.html',form=form)
    

@auth_bp.route('/logout',methods=['GET','POST'])
def logout():
    session.pop('username',None)
    session.pop('name', None)
    return render_template('logout.html')