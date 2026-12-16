from flask import Blueprint, render_template, redirect, url_for, flash, session
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import Length, DataRequired
from app.models import db, User, Task

tasks_bp = Blueprint('tasks',__name__,'/tasks')

class AddTaskForm(FlaskForm):
    title = StringField('Title',validators=[DataRequired(),Length(min=1,max=50)])
    submit = SubmitField("Add Task")

def current_user():
    username = session.get("username")
    if not username:
        return None
    return db.session.scalars(
        db.select(User).where(User.username == username)
    ).first()


@tasks_bp.route('/home',methods=['GET','POST'])
def home():
    if('username' not in session):
        flash('You are not authorized to access this page!','warning')
        return redirect(url_for('auth.login'))
    form = AddTaskForm()
    user = current_user()
    if(form.validate_on_submit()):
        title = form.title.data.strip()
        task = Task(title=title, user_id=user.id)
        db.session.add(task)
        db.session.commit()
        flash('Task added successfully','success')
        return redirect(url_for('tasks.home'))
    tasks = db.session.scalars(db.select(Task).where(Task.user_id == user.id).order_by(Task.id.desc())).all()
    return render_template('tasks.html',form=form,tasks=tasks)


@tasks_bp.route("/<int:task_id>/toggle", methods=["POST"])
def toggle_task(task_id):
    if('username' not in session):
        flash('You are not authorized to access this page!','warning')
        return redirect(url_for('auth.login'))

    user = current_user()
    task = db.session.get(Task, task_id)
    if task and user and task.user_id == user.id:
        task.is_done = not task.is_done
        db.session.commit()
        flash("Task updated.", "success")
    else:
        flash("Task not found.", "warning")
    return redirect(url_for("tasks.home"))


@tasks_bp.route("/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    if "username" not in session:
        flash("You are not authorized to access this page!", "warning")
        return redirect(url_for("auth.login"))

    user = current_user()
    task = db.session.get(Task, task_id)
    if task and user and task.user_id == user.id:
        db.session.delete(task)
        db.session.commit()
        flash("Task deleted.", "success")
    else:
        flash("Task not found.", "warning")
    return redirect(url_for("tasks.home"))