import os
import uuid
from functools import wraps

from flask import (
    Blueprint, render_template, redirect, url_for, flash, request,
    current_app, abort
)
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename

from models import db, User
from forms import RegisterForm, LoginForm, ProfileForm

main_bp = Blueprint("main", __name__)


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return wrapper


def save_photo(file_storage):
    """Save an uploaded photo with a random safe filename. Returns filename or None."""
    if not file_storage or file_storage.filename == "":
        return None
    filename = secure_filename(file_storage.filename)
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    new_name = f"{uuid.uuid4().hex}.{ext}" if ext else uuid.uuid4().hex
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)
    file_storage.save(os.path.join(upload_folder, new_name))
    return new_name


@main_bp.route("/")
def home():
    return render_template("index.html")


@main_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = RegisterForm()
    if form.validate_on_submit():
        existing = User.query.filter_by(email=form.email.data.lower().strip()).first()
        if existing:
            flash("هذا البريد الإلكتروني مسجل من قبل.", "danger")
            return render_template("register.html", form=form)

        photo_filename = save_photo(form.photo.data)

        user = User(
            first_name=form.first_name.data.strip(),
            last_name=form.last_name.data.strip(),
            age=form.age.data,
            phone=form.phone.data.strip() if form.phone.data else None,
            email=form.email.data.lower().strip(),
            address=form.address.data,
            gender=form.gender.data or None,
            job=form.job.data,
            photo_filename=photo_filename,
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        flash("تم إنشاء الحساب بنجاح. يمكنك تسجيل الدخول الآن.", "success")
        return redirect(url_for("main.login"))

    return render_template("register.html", form=form)


@main_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower().strip()).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash("تم تسجيل الدخول بنجاح.", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("main.dashboard"))
        flash("البريد الإلكتروني أو كلمة المرور غير صحيحة.", "danger")

    return render_template("login.html", form=form)


@main_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("تم تسجيل الخروج.", "info")
    return redirect(url_for("main.home"))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", user=current_user)


@main_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.first_name = form.first_name.data.strip()
        current_user.last_name = form.last_name.data.strip()
        current_user.age = form.age.data
        current_user.phone = form.phone.data
        current_user.address = form.address.data
        current_user.gender = form.gender.data or None
        current_user.job = form.job.data

        new_photo = save_photo(form.photo.data)
        if new_photo:
            current_user.photo_filename = new_photo

        db.session.commit()
        flash("تم تحديث بياناتك بنجاح.", "success")
        return redirect(url_for("main.profile"))

    return render_template("profile.html", form=form, user=current_user)


# ---------------- Admin ----------------

@main_bp.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    total_users = User.query.count()
    latest_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    return render_template("admin.html", total_users=total_users, latest_users=latest_users)


@main_bp.route("/admin/users")
@login_required
@admin_required
def admin_users():
    q = request.args.get("q", "").strip()
    query = User.query
    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(
                User.first_name.ilike(like),
                User.last_name.ilike(like),
                User.email.ilike(like),
                User.phone.ilike(like),
            )
        )
    users = query.order_by(User.created_at.desc()).all()
    return render_template("users.html", users=users, q=q)


@main_bp.route("/admin/users/<int:user_id>/delete", methods=["POST"])
@login_required
@admin_required
def admin_delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("لا يمكنك حذف حسابك الخاص من هنا.", "warning")
        return redirect(url_for("main.admin_users"))
    db.session.delete(user)
    db.session.commit()
    flash("تم حذف المستخدم.", "info")
    return redirect(url_for("main.admin_users"))
