
# from flask import Flask, render_template, redirect, url_for, request, flash, send_file
# from flask_sqlalchemy import SQLAlchemy
# from flask_login import LoginManager, UserMixin, login_user, login_required, current_user, logout_user
# from flask_mail import Mail, Message
# from datetime import datetime, timedelta
# import os
# from io import BytesIO
# from PIL import Image, ImageDraw, ImageFont
# from werkzeug.security import generate_password_hash, check_password_hash


# # Initialize Flask application
# app = Flask(__name__)
# from flask_migrate import Migrate  # Import Flask-Migrate

#  # Initialize Flask-Migrate

# # Flask configuration for database and mail
# app.config['SECRET_KEY'] = 'your_secret_key'  # Change this to a secret key
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vaccination_system.db'  # Database URI
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# # Flask-Mail Configuration
# app.config['MAIL_SERVER'] = 'smtp.gmail.com'
# app.config['MAIL_PORT'] = 465
# app.config['MAIL_USE_SSL'] = True
# app.config['MAIL_USERNAME'] = 'hariviki7895@gmail.com'  # Replace with your email
# app.config['MAIL_PASSWORD'] = 'kmvwrwphnjsfamtu'       # Replace with your password (or app-specific password)
# app.config['MAIL_DEFAULT_SENDER'] = 'hariviki7895@gmail.com'

# # Initialize extensions
# db = SQLAlchemy(app)
# mail = Mail(app)
# login_manager = LoginManager()
# login_manager.init_app(app)
# login_manager.login_view = 'login'  # This points to the user login route

# migrate = Migrate(app, db) 
# # User loader for Flask-Login
# @login_manager.user_loader
# def load_user(user_id):
#     return User.query.get(int(user_id))  # Return user object by ID

# # Database Models
# class Admin(db.Model, UserMixin):
#     id = db.Column(db.Integer, primary_key=True)
#     username = db.Column(db.String(100), unique=True, nullable=False)
#     password = db.Column(db.String(100), nullable=False)

# class User(db.Model, UserMixin):
#     id = db.Column(db.Integer, primary_key=True)
#     name = db.Column(db.String(100), nullable=False)
#     email = db.Column(db.String(120), unique=True, nullable=False)
#     password = db.Column(db.String(100), nullable=False)
#     birth_date = db.Column(db.Date, nullable=False)
#     phone_number = db.Column(db.String(15), nullable=False)
#     gender = db.Column(db.String(10), nullable=False)
#     is_admin = db.Column(db.Boolean, default=False)  # Add this line to track if the user is an admin
#     vaccines = db.relationship('Vaccination', backref='user', lazy=True)
#     feedback = db.relationship('Feedback', backref='user', lazy=True)

# class Vaccination(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     vaccine_name = db.Column(db.String(100), nullable=False)
#     recommended_date = db.Column(db.Date, nullable=False)
#     taken = db.Column(db.Boolean, default=False)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# class Feedback(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     message = db.Column(db.Text, nullable=False)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)


# # Initialize the database
# with app.app_context():
#     db.create_all()

# # Routes
# @app.route('/')
# def home():
#     return render_template('home.html')

# @app.route('/admin_login', methods=['GET', 'POST'])
# def admin_login():
#     if request.method == 'POST':
#         username = request.form['username']
#         password = request.form['password']
#         if username == 'balaji@gmail.com' and password == '1234':
#             # Admin login with static credentials
#             admin = Admin.query.first()  # You can use a static admin or leave it empty
#             if admin:
#                 login_user(admin)
#             return redirect(url_for('admin_dashboard'))
#         else:
#             flash('Invalid credentials', 'danger')
#     return render_template('admin_login.html')

# @app.route('/admin_dashboard')
# @login_required
# def admin_dashboard():
#     users = User.query.all()  # Fetch users for the admin
#     vaccines = Vaccination.query.all()
#     pending_vaccines = Vaccination.query.filter_by(taken=False).all()
#     taken_vaccines = Vaccination.query.filter_by(taken=True).all()
#     return render_template('admin_dashboard.html', users=users, vaccines=vaccines, 
#                            pending_vaccines=pending_vaccines, taken_vaccines=taken_vaccines)

# @app.route('/register', methods=['GET', 'POST'])
# def register():
#     if request.method == 'POST':
#         name = request.form['name']
#         email = request.form['email']
#         password = request.form['password']
#         confirm_password = request.form['confirm_password']
#         phone_number = request.form['phone_number']
#         gender = request.form['gender']
#         birth_date_str = request.form['birth_date']
#         birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()

#         # Check if the email already exists
#         existing_user = User.query.filter_by(email=email).first()
#         if existing_user:
#             flash('Email is already registered. Please log in or use a different email.', 'danger')
#             return redirect(url_for('login'))

#         # Check if passwords match
#         if password != confirm_password:
#             flash('Passwords do not match. Please try again.', 'danger')
#             return redirect(url_for('register'))

#         # Hash the password before storing it
#         hashed_password = generate_password_hash(password)

#         # Create a new user instance
#         user = User(name=name, email=email, password=hashed_password, phone_number=phone_number,
#                     gender=gender, birth_date=birth_date)
        
#         db.session.add(user)
#         db.session.commit()

#         # Send a welcome email
#         msg = Message('Welcome to Child Vaccination Alert System!', recipients=[email])
#         msg.body = f"Hello {name},\n\nThank you for registering with us. Your child is now enrolled for vaccination updates. Stay tuned for vaccination reminders!"
#         mail.send(msg)

#         flash('User registered successfully!', 'success')
#         return redirect(url_for('login'))

#     return render_template('register.html')

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#         email = request.form['email']
#         password = request.form['password']
#         user = User.query.filter_by(email=email).first()
#         if user and check_password_hash(user.password, password):
#             login_user(user)
#             return redirect(url_for('user_dashboard'))  # Redirect to user dashboard
#         else:
#             flash('Invalid credentials', 'danger')
#     return render_template('login.html')

# # Feedback Route
# @app.route('/submit_feedback', methods=['POST'])
# @login_required
# def submit_feedback():
#     feedback_content = request.form['feedback']
#     feedback = Feedback(user_id=current_user.id, content=feedback_content)
#     db.session.add(feedback)
#     db.session.commit()
    
#     flash('Feedback submitted successfully!', 'success')
#     return redirect(url_for('user_dashboard'))

# # Vaccination Image Download Route
# @app.route('/download_vaccine_details/<int:vaccine_id>')
# @login_required
# def download_vaccine_details(vaccine_id):
#     vaccine = Vaccination.query.get_or_404(vaccine_id)
    
#     # Create image for vaccination details
#     img = Image.new('RGB', (500, 300), color='white')
#     d = ImageDraw.Draw(img)
#     font = ImageFont.load_default()
    
#     d.text((10, 10), f"Vaccine: {vaccine.name}", font=font, fill='black')
#     d.text((10, 40), f"Recommended Date: {vaccine.recommended_date.strftime('%B %d, %Y')}", font=font, fill='black')
#     d.text((10, 70), f"Status: {vaccine.status}", font=font, fill='black')
#     d.text((10, 100), f"Details: {vaccine.details}", font=font, fill='black')
    
#     # Save the image in memory and send it as a response
#     img_io = BytesIO()
#     img.save(img_io, 'PNG')
#     img_io.seek(0)
    
#     return send_file(img_io, mimetype='image/png', as_attachment=True, download_name=f"vaccination_{vaccine.id}.png")

# # User Dashboard Route
# @app.route('/user_dashboard')
# @login_required
# def user_dashboard():
#     vaccinations = Vaccination.query.filter_by(user_id=current_user.id).all()
#     return render_template('user_dashboard.html', vaccinations=vaccinations)

# @app.route('/admin/feedback')
# @login_required
# def admin_feedback():
#     if not current_user.is_admin:
#         flash('You do not have permission to view this page.', 'danger')
#         return redirect(url_for('home'))
    
#     feedback_list = Feedback.query.all()
#     return render_template('admin_feedback.html', feedback_list=feedback_list)

# @app.route('/add_vaccine', methods=['GET', 'POST'])
# @login_required
# def add_vaccine():
#     users = User.query.all()
#     if request.method == 'POST':
#         vaccine_name = request.form['vaccine_name']
#         recommended_date_str = request.form['recommended_date']
#         user_id = request.form['user_id']
#         recommended_date = datetime.strptime(recommended_date_str, '%Y-%m-%d').date()

#         vaccine = Vaccination(vaccine_name=vaccine_name, recommended_date=recommended_date, user_id=user_id)
#         db.session.add(vaccine)
#         db.session.commit()

#         user = User.query.get(user_id)
#         if user:
#             msg = Message(f"Your Child's Vaccination Schedule for {vaccine_name}",
#                           recipients=[user.email])
#             msg.body = f"Hello {user.name},\n\nYour child is scheduled for the following vaccination:\n\n" \
#                        f"Vaccine: {vaccine_name}\n" \
#                        f"Scheduled Date: {recommended_date}\n\nPlease make sure to take the vaccine on time."
#             mail.send(msg)

#         flash('Vaccination schedule added successfully!', 'success')
#         return redirect(url_for('admin_dashboard'))

#     return render_template('add_vaccine.html', users=users)

# @app.route('/logout')
# @login_required
# def logout():
#     logout_user()
#     return redirect(url_for('login'))

# @app.route('/send_reminder')
# def send_reminder():
#     users = User.query.all()
#     for user in users:
#         vaccinations = Vaccination.query.filter_by(user_id=user.id, taken=False).all()
#         for vaccine in vaccinations:
#             reminder_date = vaccine.recommended_date - timedelta(days=1)
#             if datetime.now().date() == reminder_date:
#                 msg = Message(f"Reminder for {user.name}'s Vaccination", recipients=[user.email])
#                 msg.body = f"Hello {user.name},\n\nThis is a reminder that your child is scheduled for the following vaccination tomorrow:\n\n" \
#                            f"Vaccine: {vaccine.vaccine_name}\nScheduled Date: {vaccine.recommended_date}\n\nPlease make sure to take the vaccine on time."
#                 mail.send(msg)
#     return 'Reminder sent!'

# # Function to generate vaccination details as an image
# def generate_vaccine_image(vaccination):
#     img = Image.new('RGB', (400, 200), color='white')
#     d = ImageDraw.Draw(img)
#     font = ImageFont.load_default()

#     # Text content
#     text = f"Vaccine: {vaccination.vaccine_name}\nDate: {vaccination.recommended_date}\nStatus: {'Taken' if vaccination.taken else 'Pending'}"
    
#     d.text((10, 10), text, font=font, fill='black')

#     # Save to BytesIO
#     img_io = BytesIO()
#     img.save(img_io, 'PNG')
#     img_io.seek(0)

#     return img_io

# @app.route('/download_vaccine/<int:vaccine_id>')
# @login_required
# def download_vaccine(vaccine_id):
#     vaccination = Vaccination.query.get_or_404(vaccine_id)
#     img_io = generate_vaccine_image(vaccination)
#     return send_file(img_io, mimetype='image/png', as_attachment=True, download_name=f"vaccine_{vaccine_id}.png")

# @app.route('/send_feedback', methods=['POST'])
# @login_required
# def send_feedback():
#     if request.method == 'POST':
#         message = request.form['message']
#         feedback = Feedback(message=message, user_id=current_user.id)
#         db.session.add(feedback)
#         db.session.commit()
#         flash('Feedback sent successfully!', 'success')
#         return redirect(url_for('user_dashboard'))

# if __name__ == "__main__":
#     app.run(debug=True)































































































from flask import Flask, render_template, redirect, url_for, request, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, current_user, logout_user
from flask_mail import Mail, Message
from datetime import datetime, timedelta
import os
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from werkzeug.security import generate_password_hash, check_password_hash


# Initialize Flask application
app = Flask(__name__)
from flask_migrate import Migrate  # Import Flask-Migrate

 # Initialize Flask-Migrate

# Flask configuration for database and mail
app.config['SECRET_KEY'] = 'your_secret_key'  # Change this to a secret key
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vaccination_system.db'  # Database URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Flask-Mail Configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USE_SSL'] = True
app.config['MAIL_USERNAME'] = 'hariviki7895@gmail.com'  # Replace with your email
app.config['MAIL_PASSWORD'] = 'kmvwrwphnjsfamtu'       # Replace with your password (or app-specific password)
app.config['MAIL_DEFAULT_SENDER'] = 'hariviki7895@gmail.com'

# Initialize extensions
db = SQLAlchemy(app)
mail = Mail(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'  # This points to the user login route

migrate = Migrate(app, db) 
# User loader for Flask-Login
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))  # Return user object by ID

# Database Models
class Admin(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    phone_number = db.Column(db.String(15), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)  # Add this line to track if the user is an admin
    vaccines = db.relationship('Vaccination', backref='user', lazy=True)
    feedback = db.relationship('Feedback', backref='user', lazy=True)

# class Vaccination(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     vaccine_name = db.Column(db.String(100), nullable=False)
#     recommended_date = db.Column(db.Date, nullable=False)
#     taken = db.Column(db.Boolean, default=False)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)


# Model for Vaccination
class Vaccination(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vaccine_name = db.Column(db.String(100), nullable=False)
    recommended_date = db.Column(db.Date, nullable=False)
    taken = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    user = db.relationship('User', backref='vaccinations', lazy=True)
    details = db.Column(db.String(500), nullable=True)  # Field for storing user details as a string
    
    # You can also use db.JSON() if you're storing user details as a JSON object
    # details = db.Column(db.JSON, nullable=True)



class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)


# Initialize the database
with app.app_context():
    db.create_all()

# Routes
@app.route('/')
def home():
    return render_template('home.html')
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']  # Change 'username' to 'email'
        password = request.form['password']
        if email == 'balaji@gmail.com' and password == '1234':
            # Admin login with static credentials
            admin = Admin.query.first()  # You can use a static admin or leave it empty
            if admin:
                login_user(admin)
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid credentials', 'danger')
    return render_template('admin_login.html')


@app.route('/admin_dashboard')
@login_required
def admin_dashboard():
    users = User.query.all()  # Fetch users for the admin
    vaccines = Vaccination.query.all()
    pending_vaccines = Vaccination.query.filter_by(taken=False).all()
    taken_vaccines = Vaccination.query.filter_by(taken=True).all()
    return render_template('admin_dashboard.html', users=users, vaccines=vaccines, 
                           pending_vaccines=pending_vaccines, taken_vaccines=taken_vaccines)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        phone_number = request.form['phone_number']
        gender = request.form['gender']
        birth_date_str = request.form['birth_date']
        birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()

        # Check if the email already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email is already registered. Please log in or use a different email.', 'danger')
            return redirect(url_for('login'))

        # Check if passwords match
        if password != confirm_password:
            flash('Passwords do not match. Please try again.', 'danger')
            return redirect(url_for('register'))

        # Hash the password before storing it
        hashed_password = generate_password_hash(password)

        # Create a new user instance
        user = User(name=name, email=email, password=hashed_password, phone_number=phone_number,
                    gender=gender, birth_date=birth_date)
        
        db.session.add(user)
        db.session.commit()

        # Send a welcome email
        msg = Message('Welcome to Child Vaccination Alert System!', recipients=[email])
        msg.body = f"Hello {name},\n\nThank you for registering with us. Your child is now enrolled for vaccination updates. Stay tuned for vaccination reminders!"
        mail.send(msg)

        flash('User registered successfully!', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('user_dashboard'))  # Ensure this is 'user_dashboard'
        else:
            flash('Invalid credentials', 'danger')
    return render_template('login.html')

# Feedback Route
@app.route('/submit_feedback', methods=['POST'])
@login_required
def submit_feedback():
    feedback_content = request.form['feedback']
    feedback = Feedback(user_id=current_user.id, content=feedback_content)
    db.session.add(feedback)
    db.session.commit()
    
    flash('Feedback submitted successfully!', 'success')
    return redirect(url_for('user_dashboard'))

# Vaccination Image Download Route
@app.route('/download_vaccine_details/<int:vaccine_id>')
@login_required
def download_vaccine_details(vaccine_id):
    vaccine = Vaccination.query.get_or_404(vaccine_id)
    
    # Create image for vaccination details
    img = Image.new('RGB', (500, 300), color='white')
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    
    d.text((10, 10), f"Vaccine: {vaccine.name}", font=font, fill='black')
    d.text((10, 40), f"Recommended Date: {vaccine.recommended_date.strftime('%B %d, %Y')}", font=font, fill='black')
    d.text((10, 70), f"Status: {vaccine.status}", font=font, fill='black')
    d.text((10, 100), f"Details: {vaccine.details}", font=font, fill='black')
    
    # Save the image in memory and send it as a response
    img_io = BytesIO()
    img.save(img_io, 'PNG')
    img_io.seek(0)
    
    return send_file(img_io, mimetype='image/png', as_attachment=True, download_name=f"vaccination_{vaccine.id}.png")

# User Dashboard Route
@app.route('/user_dashboard')
@login_required
def user_dashboard():
    vaccinations = Vaccination.query.filter_by(user_id=current_user.id).all()
    return render_template('user_dashboard.html', vaccinations=vaccinations)

@app.route('/admin/feedback')
@login_required
def admin_feedback():
    if not current_user.is_admin:
        flash('You do not have permission to view this page.', 'danger')
        return redirect(url_for('home'))
    
    feedback_list = Feedback.query.all()
    return render_template('admin_feedback.html', feedback_list=feedback_list)

# @app.route('/add_vaccine', methods=['GET', 'POST'])
# @login_required
# def add_vaccine():
#     users = User.query.all()
#     if request.method == 'POST':
#         vaccine_name = request.form['vaccine_name']
#         recommended_date_str = request.form['recommended_date']
#         user_id = request.form['user_id']
#         recommended_date = datetime.strptime(recommended_date_str, '%Y-%m-%d').date()

#         vaccine = Vaccination(vaccine_name=vaccine_name, recommended_date=recommended_date, user_id=user_id)
#         db.session.add(vaccine)
#         db.session.commit()

#         user = User.query.get(user_id)
#         if user:
#             msg = Message(f"Your Child's Vaccination Schedule for {vaccine_name}",
#                           recipients=[user.email])
#             msg.body = f"Hello {user.name},\n\nYour child is scheduled for the following vaccination:\n\n" \
#                        f"Vaccine: {vaccine_name}\n" \
#                        f"Scheduled Date: {recommended_date}\n\nPlease make sure to take the vaccine on time."
#             mail.send(msg)

#         flash('Vaccination schedule added successfully!', 'success')
#         return redirect(url_for('admin_dashboard'))

#     return render_template('add_vaccine.html', users=users)

@app.route('/add_vaccine', methods=['GET', 'POST'])
@login_required
def add_vaccine():
    users = User.query.all()  # Get all users
    
    if request.method == 'POST':
        # Get the form values
        vaccine_name = request.form['vaccine_name']
        recommended_date_str = request.form['recommended_date']
        user_id = request.form['user_id']
        
        # Convert the recommended date to a date object
        recommended_date = datetime.strptime(recommended_date_str, '%Y-%m-%d').date()
        
        # Get the user details
        user = User.query.get(user_id)
        
        if user:
            # Format the user details to be saved in the vaccination details field
            user_details = f"Name: {user.name}\nEmail: {user.email}\nPhone: {user.phone}\nGender: {user.gender}\nBirth Date: {user.birth_date}"

            # Create the vaccination schedule entry
            vaccine = Vaccination(
                vaccine_name=vaccine_name,
                recommended_date=recommended_date,
                user_id=user_id,
                details=user_details  # Store the formatted user details here
            )

            # Add the vaccination schedule to the database
            db.session.add(vaccine)
            db.session.commit()

            # Send an email to the user with their vaccination schedule
            msg = Message(
                f"Your Child's Vaccination Schedule for {vaccine_name}",
                recipients=[user.email]
            )
            msg.body = f"Hello {user.name},\n\nYour child is scheduled for the following vaccination:\n\n" \
                       f"Vaccine: {vaccine_name}\n" \
                       f"Scheduled Date: {recommended_date}\n\nPlease make sure to take the vaccine on time."

            # Send the email
            mail.send(msg)

            # Flash a success message and redirect
            flash('Vaccination schedule added successfully!', 'success')
            return redirect(url_for('admin_dashboard'))

    # If it's a GET request, render the add vaccine form
    return render_template('add_vaccine.html', users=users)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/send_reminder')
def send_reminder():
    users = User.query.all()
    for user in users:
        vaccinations = Vaccination.query.filter_by(user_id=user.id, taken=False).all()
        for vaccine in vaccinations:
            reminder_date = vaccine.recommended_date - timedelta(days=1)
            if datetime.now().date() == reminder_date:
                msg = Message(f"Reminder for {user.name}'s Vaccination", recipients=[user.email])
                msg.body = f"Hello {user.name},\n\nThis is a reminder that your child is scheduled for the following vaccination tomorrow:\n\n" \
                           f"Vaccine: {vaccine.vaccine_name}\nScheduled Date: {vaccine.recommended_date}\n\nPlease make sure to take the vaccine on time."
                mail.send(msg)
    return 'Reminder sent!'

# Function to generate vaccination details as an image
def generate_vaccine_image(vaccination):
    img = Image.new('RGB', (400, 200), color='white')
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default()

    # Text content
    text = f"Vaccine: {vaccination.vaccine_name}\nDate: {vaccination.recommended_date}\nStatus: {'Taken' if vaccination.taken else 'Pending'}"
    
    d.text((10, 10), text, font=font, fill='black')

    # Save to BytesIO
    img_io = BytesIO()
    img.save(img_io, 'PNG')
    img_io.seek(0)

    return img_io

@app.route('/download_vaccine/<int:vaccine_id>')
@login_required
def download_vaccine(vaccine_id):
    vaccination = Vaccination.query.get_or_404(vaccine_id)
    img_io = generate_vaccine_image(vaccination)
    return send_file(img_io, mimetype='image/png', as_attachment=True, download_name=f"vaccine_{vaccine_id}.png")

@app.route('/send_feedback', methods=['POST'])
@login_required
def send_feedback():
    if request.method == 'POST':
        message = request.form['message']
        feedback = Feedback(message=message, user_id=current_user.id)
        db.session.add(feedback)
        db.session.commit()
        flash('Feedback sent successfully!', 'success')
        return redirect(url_for('user_dashboard'))

if __name__ == "__main__":
    app.run(debug=True)
