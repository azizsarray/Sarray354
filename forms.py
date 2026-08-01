from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, IntegerField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional, NumberRange


class RegisterForm(FlaskForm):
    first_name = StringField("الاسم", validators=[DataRequired(), Length(max=80)])
    last_name = StringField("اللقب", validators=[DataRequired(), Length(max=80)])
    age = IntegerField("العمر", validators=[Optional(), NumberRange(min=1, max=120)])
    phone = StringField("رقم الهاتف", validators=[Optional(), Length(max=30)])
    email = StringField("البريد الإلكتروني", validators=[DataRequired(), Email()])
    password = PasswordField("كلمة المرور", validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField(
        "تأكيد كلمة المرور",
        validators=[DataRequired(), EqualTo("password", message="كلمتا المرور غير متطابقتين")],
    )
    address = StringField("العنوان", validators=[Optional(), Length(max=255)])
    gender = SelectField(
        "الجنس",
        choices=[("", "-- اختر --"), ("male", "ذكر"), ("female", "أنثى")],
        validators=[Optional()],
    )
    job = StringField("المهنة", validators=[Optional(), Length(max=120)])
    photo = FileField("الصورة الشخصية", validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "gif"])])
    submit = SubmitField("إنشاء الحساب")


class LoginForm(FlaskForm):
    email = StringField("البريد الإلكتروني", validators=[DataRequired(), Email()])
    password = PasswordField("كلمة المرور", validators=[DataRequired()])
    submit = SubmitField("تسجيل الدخول")


class ProfileForm(FlaskForm):
    first_name = StringField("الاسم", validators=[DataRequired(), Length(max=80)])
    last_name = StringField("اللقب", validators=[DataRequired(), Length(max=80)])
    age = IntegerField("العمر", validators=[Optional(), NumberRange(min=1, max=120)])
    phone = StringField("رقم الهاتف", validators=[Optional(), Length(max=30)])
    address = StringField("العنوان", validators=[Optional(), Length(max=255)])
    gender = SelectField(
        "الجنس",
        choices=[("", "-- اختر --"), ("male", "ذكر"), ("female", "أنثى")],
        validators=[Optional()],
    )
    job = StringField("المهنة", validators=[Optional(), Length(max=120)])
    photo = FileField("تغيير الصورة", validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "gif"])])
    submit = SubmitField("حفظ التعديلات")
