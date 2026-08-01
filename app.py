import os
import click
from flask import Flask
from flask_login import LoginManager

from config import Config
from models import db, User
from routes import main_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(os.path.join(app.root_path, "instance"), exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "main.login"
    login_manager.login_message = "الرجاء تسجيل الدخول للوصول إلى هذه الصفحة."
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    app.register_blueprint(main_bp)

    with app.app_context():
        db.create_all()

    @app.cli.command("create-admin")
    @click.argument("email")
    @click.argument("password")
    def create_admin(email, password):
        """Create (or promote) an admin user: flask create-admin email password"""
        user = User.query.filter_by(email=email.lower().strip()).first()
        if user:
            user.is_admin = True
            user.set_password(password)
            db.session.commit()
            click.echo(f"تم ترقية {email} إلى admin وتحديث كلمة المرور.")
        else:
            user = User(
                first_name="Admin",
                last_name="Sarray354",
                email=email.lower().strip(),
                is_admin=True,
            )
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            click.echo(f"تم إنشاء حساب admin جديد: {email}")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
