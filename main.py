import os
from flask import Flask, render_template, request, redirect, url_for, session, flash, g, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'some_super_secret_key'  # Замените на сложный рандомный ключ в продакшене

# Пути и настройки
basedir = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'doc', 'docx'}

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'chiho.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

db = SQLAlchemy(app)

# ---------------------- #
#   Словарь переводов    #
# ---------------------- #
translations = {
    # Основные элементы сайта
    "site_title": {
        "ru": "ЧИХО",
        "en": "CHIHO",
        "cn": "奇和"
    },
    "nav_home": {
        "ru": "Главная",
        "en": "Home",
        "cn": "主页"
    },
    "nav_profile": {
        "ru": "Профиль",
        "en": "Profile",
        "cn": "个人资料"
    },
    "nav_login": {
        "ru": "Войти",
        "en": "Login",
        "cn": "登录"
    },
    "nav_register": {
        "ru": "Регистрация",
        "en": "Register",
        "cn": "注册"
    },
    "nav_logout": {
        "ru": "Выйти",
        "en": "Logout",
        "cn": "退出"
    },
    "nav_cooperation": {
        "ru": "Сотрудничество",
        "en": "Cooperation",
        "cn": "合作"
    },
    "nav_language": {
        "ru": "Язык",
        "en": "Language",
        "cn": "语言"
    },
    "nav_select_language": {
        "ru": "Выберите язык:",
        "en": "Choose Language:",
        "cn": "选择语言："
    },

    # Главная страница
    "index_subtitle": {
        "ru": "Добро пожаловать на страницу сотрудничества!",
        "en": "Welcome to our Cooperation Page!",
        "cn": "欢迎来到合作页面！"
    },
    "index_more_info": {
        "ru": "Узнать больше",
        "en": "Learn more",
        "cn": "了解更多"
    },
    "index_company_text": {
        "ru": "Компания Чихо — это инновационная команда профессионалов, которая специализируется на корпоративных заказах, маркетинге и закупках. Мы ценим качество и прозрачность во всем, что делаем. Сотрудничество с нами — это возможность расти и развиваться вместе!",
        "en": "CHIHO is an innovative team of professionals specializing in corporate orders, marketing, and procurement. We value quality and transparency in everything we do. Partnering with us is an opportunity for growth and mutual success!",
        "cn": "奇和是一支专业且富有创新精神的团队，专注于企业订单、市场营销和采购。我们重视高质量和透明度，与我们合作将带来共同的成长与成功！"
    },

    # Кнопка отправки заявки и др.
    "cooperation_request": {
        "ru": "Отправить заявку",
        "en": "Send Request",
        "cn": "提交合作申请"
    },

    # Флеш-сообщения
    "flash_welcome": {
        "ru": "Добро пожаловать!",
        "en": "Welcome!",
        "cn": "欢迎！"
    },
    "flash_incorrect_login": {
        "ru": "Неверный логин или пароль!",
        "en": "Incorrect login or password!",
        "cn": "登录或密码不正确！"
    },
    "flash_logout": {
        "ru": "Вы вышли из системы",
        "en": "You have been logged out",
        "cn": "您已退出系统"
    },
    "flash_only_logged_in": {
        "ru": "Сначала войдите в систему!",
        "en": "Please log in first!",
        "cn": "请先登录！"
    },
    "flash_email_exists": {
        "ru": "Пользователь с таким email уже существует!",
        "en": "User with such email already exists!",
        "cn": "具有此邮箱的用户已存在！"
    },
    "flash_registration_success": {
        "ru": "Регистрация прошла успешно!",
        "en": "Registration successful!",
        "cn": "注册成功！"
    },
    "flash_application_submitted": {
        "ru": "Заявка успешно отправлена! (Статус: отправлено)",
        "en": "Application submitted successfully! (Status: sent)",
        "cn": "申请提交成功！(状态：已发送)"
    },
    "flash_file_not_allowed": {
        "ru": "Нельзя загрузить такой файл!",
        "en": "File type not allowed!",
        "cn": "文件类型不被允许!"
    },

    # Страница регистрации
    "register_title": {
        "ru": "Регистрация",
        "en": "Register",
        "cn": "注册"
    },
    "reg_email": {
        "ru": "E-mail",
        "en": "E-mail",
        "cn": "电子邮箱"
    },
    "reg_password": {
        "ru": "Пароль",
        "en": "Password",
        "cn": "密码"
    },
    "reg_first_name": {
        "ru": "Имя",
        "en": "First Name",
        "cn": "名"
    },
    "reg_last_name": {
        "ru": "Фамилия",
        "en": "Last Name",
        "cn": "姓"
    },
    "reg_phone": {
        "ru": "Телефон",
        "en": "Phone",
        "cn": "电话"
    },
    "reg_about": {
        "ru": "О себе",
        "en": "About",
        "cn": "关于自己"
    },
    "reg_button": {
        "ru": "Зарегистрироваться",
        "en": "Sign Up",
        "cn": "注册"
    },

    # Страница входа
    "login_title": {
        "ru": "Вход",
        "en": "Login",
        "cn": "登录"
    },
    "login_button": {
        "ru": "Войти",
        "en": "Log In",
        "cn": "登录"
    },

    # Страница сотрудничества
    "cooperation_title": {
        "ru": "Форма заявки на сотрудничество",
        "en": "Cooperation Request Form",
        "cn": "合作请求表格"
    },
    "coop_phone": {
        "ru": "Телефон",
        "en": "Phone",
        "cn": "电话"
    },
    "coop_type": {
        "ru": "Тип сотрудничества",
        "en": "Cooperation Type",
        "cn": "合作类型"
    },
    "coop_type_marketing": {
        "ru": "Маркетинг",
        "en": "Marketing",
        "cn": "市场"
    },
    "coop_type_procurement": {
        "ru": "Закупки",
        "en": "Procurement",
        "cn": "采购"
    },
    "coop_type_corporate": {
        "ru": "Корпоративные заказы",
        "en": "Corporate Orders",
        "cn": "企业订单"
    },
    "coop_type_other": {
        "ru": "Другое",
        "en": "Other",
        "cn": "其他"
    },
    "coop_message": {
        "ru": "Сообщение",
        "en": "Message",
        "cn": "留言"
    },
    "coop_file": {
        "ru": "Прикрепить файл",
        "en": "Attach file",
        "cn": "附加文件"
    },
    "coop_submit_button": {
        "ru": "Отправить",
        "en": "Send",
        "cn": "提交"
    },

    # Страница профиля
    "profile_title": {
        "ru": "Ваш профиль",
        "en": "Your Profile",
        "cn": "您的个人资料"
    },
    "profile_subtitle": {
        "ru": "Здесь вы можете видеть свои данные и заявки",
        "en": "Here you can see your info and your applications",
        "cn": "在这里，您可以查看您的信息和申请"
    },
    "profile_email": {
        "ru": "E-mail",
        "en": "E-mail",
        "cn": "电子邮箱"
    },
    "profile_phone": {
        "ru": "Телефон",
        "en": "Phone",
        "cn": "电话"
    },
    "profile_about": {
        "ru": "О себе",
        "en": "About",
        "cn": "关于自己"
    },
    "profile_requests": {
        "ru": "Мои заявки",
        "en": "My Applications",
        "cn": "我的申请"
    },
    "profile_requests_admin": {
        "ru": "Управление заявками (Admin)",
        "en": "Manage Applications (Admin)",
        "cn": "管理申请（管理员）"
    },

    # Таблица заявок
    "table_id": {
        "ru": "ID",
        "en": "ID",
        "cn": "ID"
    },
    "table_sender": {
        "ru": "Отправитель",
        "en": "Sender",
        "cn": "发送方"
    },
    "table_phone": {
        "ru": "Телефон",
        "en": "Phone",
        "cn": "电话"
    },
    "table_email": {
        "ru": "E-mail",
        "en": "E-mail",
        "cn": "电子邮箱"
    },
    "table_cooperation_type": {
        "ru": "Вид сотрудничества",
        "en": "Type of Cooperation",
        "cn": "合作类型"
    },
    "table_msg": {
        "ru": "Сообщение",
        "en": "Message",
        "cn": "留言"
    },
    "table_file": {
        "ru": "Файл",
        "en": "File",
        "cn": "文件"
    },
    "table_status": {
        "ru": "Статус",
        "en": "Status",
        "cn": "状态"
    },
    "table_action": {
        "ru": "Действие",
        "en": "Action",
        "cn": "操作"
    },

    # Статусы
    "status_sent": {
        "ru": "отправлено",
        "en": "sent",
        "cn": "已发送"
    },
    "status_inprogress": {
        "ru": "рассматривается",
        "en": "in progress",
        "cn": "处理中"
    },
    "status_declined": {
        "ru": "отклонено",
        "en": "declined",
        "cn": "已拒绝"
    },
    "status_accepted": {
        "ru": "принято",
        "en": "accepted",
        "cn": "已接受"
    }
}

def t(key):
    """Утилита для получения перевода текста на нужном языке."""
    lang = session.get("lang", "ru")  # язык по умолчанию — русский
    return translations.get(key, {}).get(lang, f"[No translation for {key}]")

# ---------------------- #
#        Модели         #
# ---------------------- #
class User(db.Model):
    """
    Таблица пользователей (для регистрации и входа)
    """
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    first_name = db.Column(db.String(120), nullable=False)
    last_name = db.Column(db.String(120), nullable=False)
    phone_number = db.Column(db.String(50), nullable=True)
    about = db.Column(db.String(300), nullable=True)  # короткое описание

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class CooperationRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    sender_name = db.Column(db.String(240), nullable=False)
    phone_number = db.Column(db.String(50), nullable=True)
    email = db.Column(db.String(120), nullable=False)
    cooperation_type = db.Column(db.String(120), nullable=True)
    
    status = db.Column(db.String(50), default='отправлено')
    message = db.Column(db.Text, nullable=True)
    filename = db.Column(db.String(255), nullable=True)
    city = db.Column(db.String(100), nullable=True)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)

    is_deleted = db.Column(db.Boolean, default=False)

# Создаём таблицы (если их нет)
with app.app_context():
    db.create_all()


@app.before_request
def load_current_user():
    if 'user_id' in session:
        g.current_user = User.query.get(session['user_id'])
    else:
        g.current_user = None


@app.context_processor
def inject_user():
    return dict(current_user=g.current_user, t=t)


# ----------------- #
#   Утилиты         #
# ----------------- #

def is_admin(user):
    """
    Пример упрощённой логики админа.
    Допустим, админ — это тот, у кого email "admin@domain.com"
    или какой-нибудь ваш e-mail.
    """
    if not user:
        return False
    return user.email.lower() == "m1kse@icloud.com"

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ----------------- #
#   Маршруты        #
# ----------------- #

@app.route("/")
def index():
    """
    Главная страница. Для примера — короткий текст о компании
    """
    return render_template("index.html")

@app.route("/set_language/<lang>")
def set_language(lang):
    if lang in ['ru', 'en', 'cn']:
        session['lang'] = lang
    ref = request.referrer
    return redirect(ref if ref else url_for("index"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email       = request.form.get("email", "").strip().lower()
        password    = request.form.get("password", "").strip()
        first_name  = request.form.get("first_name", "").strip()
        last_name   = request.form.get("last_name", "").strip()
        phone       = request.form.get("phone", "").strip()
        about       = request.form.get("about", "").strip()

        if not all([email, password, first_name, last_name]):
            flash("Пожалуйста, заполните все обязательные поля!", "error")
            return redirect(url_for("register"))

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("Пользователь с таким email уже существует!", "error")
            return redirect(url_for("register"))

        new_user = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone,
            about=about
        )
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        flash("Регистрация прошла успешно!", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            flash("Добро пожаловать!", "success")
            return redirect(url_for("index"))
        else:
            flash("Неверный логин или пароль!", "error")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop('user_id', None)
    flash("Вы вышли.", "info")
    return redirect(url_for("index"))


@app.route("/cooperation", methods=["GET", "POST"])
def cooperation():
    """
    Страница подачи заявки на сотрудничество (уже была).
    """
    if not g.current_user:
        flash("Сначала войдите в систему!", "info")
        return redirect(url_for("login"))

    if request.method == "POST":
        # Получаем данные
        phone_number     = request.form.get("phone_number", "").strip()
        cooperation_type = request.form.get("cooperation_type", "").strip()
        message          = request.form.get("message", "").strip()
        city             = request.form.get("city", "").strip()

        # Ограничение на 512 слов
        if len(message.split()) > 512:
            flash("Сообщение слишком большое! Не более 512 слов", "error")
            return redirect(url_for("cooperation"))

        file = request.files.get("file")
        filename_to_save = None
        if file and file.filename:
            if allowed_file(file.filename):
                secure_name = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], secure_name))
                filename_to_save = secure_name
            else:
                flash("Недопустимый тип файла!", "error")
                return redirect(url_for("cooperation"))

        new_req = CooperationRequest(
            user_id=g.current_user.id,
            sender_name=f"{g.current_user.first_name} {g.current_user.last_name}",
            phone_number=phone_number,
            email=g.current_user.email,
            cooperation_type=cooperation_type,
            status="отправлено",
            message=message,
            filename=filename_to_save,
            city=city
        )
        db.session.add(new_req)
        db.session.commit()

        flash("Заявка успешно отправлена!", "success")
        return redirect(url_for("profile"))

    return render_template("cooperation.html")


@app.route("/profile", methods=["GET", "POST"])
def profile():
    if not g.current_user:
        flash("Сначала войдите!", "info")
        return redirect(url_for("login"))

    # ----- POST: удаление или смена статуса
    if request.method == "POST":
        if not is_admin(g.current_user):
            flash("У вас нет прав для этой операции!", "error")
            return redirect(url_for("profile"))

        # 1) Мягкое удаление (скрытие)
        delete_id = request.form.get("delete_id")
        if delete_id:
            req_to_hide = CooperationRequest.query.get(delete_id)
            if req_to_hide:
                req_to_hide.is_deleted = True
                db.session.commit()
                flash(f"Заявка #{delete_id} скрыта (soft-deleted).", "info")
            return redirect(url_for("profile"))

        # 2) Смена статуса
        request_id = request.form.get("request_id")
        new_status = request.form.get("new_status")
        co_request = CooperationRequest.query.get(request_id)
        valid_statuses = ["отправлено", "рассматривается", "отклонено", "принято"]
        if co_request and new_status in valid_statuses:
            co_request.status = new_status
            db.session.commit()
            flash(f"Статус заявки #{request_id} обновлён на '{new_status}'", "success")
        else:
            flash("Некорректные данные для статуса!", "error")
        return redirect(url_for("profile"))

    # --- GET: отображение (с фильтрами для админа) ---
    if is_admin(g.current_user):
        # Начинаем сборку запроса:
        query = CooperationRequest.query.filter_by(is_deleted=False)  # не показываем удалённые

        # --- Считываем поля для фильтра ---
        start_date_str = request.args.get("start_date", "")
        end_date_str   = request.args.get("end_date", "")
        selected_city  = request.args.get("city", "")  # "" => все

        date_format = "%Y-%m-%d"
        # Фильтр по дате "с"
        if start_date_str:
            try:
                start_dt = datetime.strptime(start_date_str, date_format)
                query = query.filter(CooperationRequest.date_created >= start_dt)
            except ValueError:
                pass

        # Фильтр по дате "по"
        if end_date_str:
            try:
                end_dt = datetime.strptime(end_date_str, date_format)
                query = query.filter(CooperationRequest.date_created <= end_dt)
            except ValueError:
                pass

        # Фильтр по городу
        if selected_city:
            query = query.filter_by(city=selected_city)

        # Получаем итоговый список (сортируем по дате убыванию)
        requests = query.order_by(CooperationRequest.date_created.desc()).all()

        # Для селектора городов собираем DISTINCT (не показываем пустые / None)
        city_tuples = db.session.query(CooperationRequest.city).distinct().all()
        all_cities = sorted([c[0] for c in city_tuples if c[0]])

        return render_template(
            "profile.html",
            requests=requests,
            admin=True,
            all_cities=all_cities,
            start_date=start_date_str,
            end_date=end_date_str,
            selected_city=selected_city
        )
    else:
        # Обычный пользователь видит только свои заявки + не удалённые
        requests = CooperationRequest.query \
            .filter_by(user_id=g.current_user.id, is_deleted=False) \
            .order_by(CooperationRequest.date_created.desc()) \
            .all()

        return render_template("profile.html",
                               requests=requests,
                               admin=False)

@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)

if __name__ == "__main__":
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    app.run(debug=True)