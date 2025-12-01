from flask import Flask, render_template, redirect, url_for, request, flash, send_file # type: ignore
from flask_sqlalchemy import SQLAlchemy # type: ignore
from flask_login import LoginManager, UserMixin, login_user, login_required, current_user, logout_user # type: ignore
from flask_mail import Mail, Message # type: ignore
from datetime import datetime, timedelta
import os
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont # type: ignore
from werkzeug.security import generate_password_hash, check_password_hash # type: ignore
from urllib.parse import quote
from flask import jsonify # type: ignore

# Initialize Flask application
app = Flask(__name__)
from flask_migrate import Migrate # type: ignore

# Flask configuration for database and mail
app.config['SECRET_KEY'] = 'your_secret_key'  # Change this to a secret key
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vaccination_system.db'  # Database URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Flask-Mail Configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USE_SSL'] = True
app.config['MAIL_USERNAME'] = 'abinayagopal.0308@gmail.com'  # Replace with your email
app.config['MAIL_PASSWORD'] = 'byownmoarvvavdvz'       # Replace with your password (or app-specific password)
app.config['MAIL_DEFAULT_SENDER'] = 'abinayagopal.0308@gmail'

# # Initialize extensions
# db = SQLAlchemy(app)
# mail = Mail(app)
# login_manager = LoginManager()
# login_manager.init_app(app)
# login_manager.login_view = 'login'

# migrate = Migrate(app, db)


# Initialize SQLAlchemy
db = SQLAlchemy()
migrate = Migrate()

# Initialize extensions
db.init_app(app)
mail = Mail(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
migrate.init_app(app, db)


# User loader for Flask-Login
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    phone_number = db.Column(db.String(10), nullable=False)
    gender = db.Column(db.String(10), nullable=False, default='Unknown')
    baby_blood_group = db.Column(db.String(10), nullable=False)  # New Field
    parent_name = db.Column(db.String(100), nullable=False)  # New Field
    is_admin = db.Column(db.Boolean, default=False)
    vaccines = db.relationship('Vaccination', backref='user_vaccine', lazy=True, cascade="all, delete-orphan")
    feedback = db.relationship('Feedback', backref='user_feedback', lazy=True, cascade="all, delete-orphan")


class Vaccination(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vaccine_name = db.Column(db.String(100), nullable=False)
    recommended_date = db.Column(db.Date, nullable=False)
    taken = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    details = db.Column(db.String(500), nullable=True)





class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    admin_response = db.Column(db.Text, nullable=True)  # Admin reply
    user_reply = db.Column(db.Text, nullable=True)  # User reply


# class Feedback(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     message = db.Column(db.Text, nullable=False)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
#     timestamp = db.Column(db.DateTime, default=datetime.utcnow)
#     # user = db.relationship('User', backref=db.backref('feedbacks', lazy=True))
#     admin_response = db.Column(db.Text, nullable=True)  # Admin reply
#     user_reply = db.Column(db.Text, nullable=True)  # User reply
# Initialize the database
with app.app_context():
    db.create_all()

# Routes
@app.route('/')
def home():
    return render_template('home.html')

from flask_login import UserMixin # type: ignore

class Admin(UserMixin):
    def __init__(self):
        self.id = 1  # Static ID for admin
        self.email = 'vvaishnavivenkatesan@gmail.com'
        self.password = '1234'  # Hardcoded credentials for the mock admin

    @property
    def is_authenticated(self):
        return True

    @property
    def is_active(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)
    
    @property
    def is_admin(self):  # ✅ Add this property
        return True
    
# from app import db, User

# with app.app_context():
#     users = User.query.all()
#     for user in users:
#         if user.baby_blood_group is None:
#             user.baby_blood_group = 'Unknown'
#         if user.parent_name is None:
#             user.parent_name = 'Not Provided'
#     db.session.commit()
#     print("Updated successfully!")


@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        # Check if the email and password match the admin credentials
        if email == 'vvaishnavivenkatesan@gmail.com' and password == '1234':
            admin = Admin()  # Create the mock admin object
            login_user(admin)  # Log the admin in using Flask-Login
            return redirect(url_for('admin_dashboard'))  # Redirect to the admin dashboard
        else:
            flash('Invalid credentials', 'danger')
    return render_template('admin_login.html')


@app.route('/admin_dashboard', methods=['GET', 'POST'])
@login_required
def admin_dashboard():
    print(f"Current User ID: {current_user.get_id()}")  # Debugging log
    
    if not current_user.is_authenticated or current_user.get_id() != '1':  # Check if admin is logged in
        flash('Access restricted to admins.', 'danger')
        return redirect(url_for('admin_login'))

    # Handle the filtering for users
    search_query = request.args.get('search', '')
    filter_status = request.args.get('status', '')

    # Handle the search filter for users
    if search_query:
        users = User.query.filter(
            (User.id == search_query) | 
            (User.name.ilike(f'%{search_query}%'))
        ).all()
    else:
        users = User.query.all()

    # Handle the vaccine status filter
    if filter_status == 'pending':
        users = [user for user in users if any(vaccine.taken == False for vaccine in user.vaccines)]
    elif filter_status == 'completed':
        users = [user for user in users if any(vaccine.taken == True for vaccine in user.vaccines)]
    elif filter_status == 'not-scheduled':
        users = [user for user in users if not any(vaccine.recommended_date for vaccine in user.vaccines)]
    
    feedback_list = Feedback.query.all()

    # Handle the search for feedbacks
    feedback_search_query = request.args.get('feedback_search', '')
    if feedback_search_query:
        feedback_list = Feedback.query.filter(
            (Feedback.user_id == feedback_search_query) | 
            (User.name.ilike(f'%{feedback_search_query}%'))
        ).all()

    return render_template('admin_dashboard.html', users=users, feedback_list=feedback_list, 
                           search_query=search_query, filter_status=filter_status)


@login_manager.user_loader
def load_user(user_id):
    # If the user is admin, return the Admin instance
    if user_id == '1':  # Admin ID is '1'
        return Admin()  # Return the mock Admin
    # Otherwise, return the user from the database
    return User.query.get(int(user_id))





@app.route('/delete_user/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    if not current_user.is_authenticated or current_user.get_id() != '1':  # Ensure only admin can delete
        flash('Access restricted to admins.', 'danger')
        return redirect(url_for('admin_login'))

    user = User.query.get_or_404(user_id)
    try:
        # Delete associated vaccines and feedback first
        Vaccination.query.filter_by(user_id=user_id).delete()
        Feedback.query.filter_by(user_id=user_id).delete()
        db.session.delete(user)
        db.session.commit()
        flash('User and associated data deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting user: {str(e)}', 'danger')
    return redirect(url_for('admin_dashboard'))



@app.route('/delete_vaccine/<int:vaccine_id>', methods=['POST'])
@login_required
def delete_vaccine(vaccine_id):
    if not current_user.is_authenticated or current_user.get_id() != '1':  # Ensure only admin can delete
        flash('Access restricted to admins.', 'danger')
        return redirect(url_for('admin_login'))

    vaccine = Vaccination.query.get_or_404(vaccine_id)
    try:
        db.session.delete(vaccine)
        db.session.commit()
        flash('Vaccine deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting vaccine: {str(e)}', 'danger')
    return redirect(url_for('admin_dashboard'))


# @app.route('/register', methods=['GET', 'POST'])
# def register():
#     error_message = None
#     success_message = None

#     if request.method == 'POST':
#         name = request.form['name']
#         email = request.form['email']
#         password = request.form['password']
#         confirm_password = request.form['confirm_password']
#         phone_number = request.form['phone_number']
#         gender = request.form['gender'] if request.form['gender'] else 'Unknown'
#         birth_date_str = request.form['birth_date']
#         birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()

#         existing_user = User.query.filter_by(email=email).first()
#         if existing_user:
#             error_message = 'Email is already registered. Please log in or use a different email.'
#             return render_template('register.html', error_message=error_message)

#         if password != confirm_password:
#             error_message = 'Passwords do not match. Please try again.'
#             return render_template('register.html', error_message=error_message)

#         hashed_password = generate_password_hash(password)

#         user = User(name=name, email=email, password=hashed_password, phone_number=phone_number,
#                     gender=gender, birth_date=birth_date)

#         db.session.add(user)
#         db.session.commit()

#         msg = Message('Welcome to the Vaccination System!', recipients=[email])
#         msg.body = f"Hello {name},\n\nThank you for registering with us."
#         mail.send(msg)

#         success_message = 'User registered successfully! You can now log in.'
#         return render_template('register.html', success_message=success_message)

#     return render_template('register.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    error_message = None
    success_message = None

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        phone_number = request.form['phone_number']
        gender = request.form['gender'] if request.form['gender'] else 'Unknown'
        birth_date_str = request.form['birth_date']
        birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
        baby_blood_group = request.form['baby_blood_group']  # New Field
        parent_name = request.form['parent_name']  # New Field
        terms = request.form.get('terms')

        if not terms:
            error_message = 'Please accept the Terms and Conditions before registering.'
            return render_template('register.html', error_message=error_message)

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            error_message = 'Email is already registered. Please log in or use a different email.'
            return render_template('register.html', error_message=error_message)

        if password != confirm_password:
            error_message = 'Passwords do not match. Please try again.'
            return render_template('register.html', error_message=error_message)

        hashed_password = generate_password_hash(password)

        user = User(name=name, email=email, password=hashed_password, phone_number=phone_number,
                    gender=gender, birth_date=birth_date, baby_blood_group=baby_blood_group, parent_name=parent_name)

        db.session.add(user)
        db.session.commit()

        msg = Message('Welcome to the Vaccination System!', recipients=[email])
        msg.body = f"Hello {name},\n\nThank you for registering with us."
        mail.send(msg)

        success_message = 'User registered successfully! You can now log in.'
        return render_template('register.html', success_message=success_message)

    return render_template('register.html')




@app.route('/login', methods=['GET', 'POST'])
def login():
    error_message = None  # Initialize error message variable
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('user_dashboard'))
        else:
            error_message = 'Invalid email or password'  # Set error message
    return render_template('login.html', error_message=error_message)




@app.route('/user_dashboard')
@login_required
def user_dashboard():
    vaccinations = Vaccination.query.filter_by(user_id=current_user.id).all()
    user_feedbacks = Feedback.query.filter_by(user_id=current_user.id).all()
    return render_template('user_dashboard.html', vaccinations=vaccinations,user_feedbacks=user_feedbacks)

@app.route('/add_vaccine', methods=['GET', 'POST'])
@login_required
def add_vaccine():
    user_id = request.args.get('user_id', None)  # Get the user ID from query parameter
    selected_user = User.query.get(user_id) if user_id else None  # Fetch user if ID is provided

    if request.method == 'POST':
        vaccine_name = request.form['vaccine_name']
        recommended_date_str = request.form['recommended_date']
        user_id = request.form['user_id']
        
        recommended_date = datetime.strptime(recommended_date_str, '%Y-%m-%d').date()
        
        user = User.query.get(user_id)
        
        if user:
            # Fetch the latest scheduled vaccination for the user
            latest_vaccine = Vaccination.query.filter_by(user_id=user_id).order_by(Vaccination.recommended_date.desc()).first()
            
            if latest_vaccine:
                # Check if the new schedule date is later than the latest scheduled vaccine date
                if recommended_date <= latest_vaccine.recommended_date:
                    flash('The new vaccination schedule must be later than the previous one. Please choose a later date.', 'danger')
                    return redirect(url_for('admin_dashboard'))

            user_details = f"Name: {user.name}\nEmail: {user.email}\nPhone: {user.phone_number}\nGender: {user.gender}\nBirth Date: {user.birth_date}"

            vaccine = Vaccination(
                vaccine_name=vaccine_name,
                recommended_date=recommended_date,
                user_id=user_id,
                details=user_details
            )

            db.session.add(vaccine)
            db.session.commit()

            # Email logic here
            msg = Message(f"Your Child's Vaccination Schedule for {vaccine_name}",
                          recipients=[user.email])
            msg.body = f"Hello {user.name},\n\nYour child is scheduled for the following vaccination:\n\n" \
                       f"Vaccine: {vaccine_name}\n" \
                       f"Scheduled Date: {recommended_date}\n\nPlease ensure to take the vaccine on time."
            mail.send(msg)

            flash('Vaccination schedule added successfully!', 'success')
            return redirect(url_for('admin_dashboard'))  
        else:
            flash('User not found.', 'danger')

    return render_template('add_vaccine.html', selected_user=selected_user)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/submit_feedback', methods=['POST'])
@login_required
def submit_feedback():
    feedback_content = request.form['feedback']
    feedback = Feedback(user_id=current_user.id, message=feedback_content)
    db.session.add(feedback)
    db.session.commit()
    
    flash('Feedback submitted successfully!', 'success')
    return redirect(url_for('user_dashboard'))


@app.route('/update_vaccine_status', methods=['POST'])
@login_required
def update_vaccine_status():
    if not current_user.is_authenticated or current_user.get_id() != '1':  # Check if admin is logged in
        flash('Access restricted to admins.', 'danger')
        return redirect(url_for('admin_login'))

    vaccine_id = request.form.get('vaccine_id')
    vaccine = Vaccination.query.get(vaccine_id)
    
    if vaccine:
        # Check if all previous schedules are completed
        previous_schedules = Vaccination.query.filter(
            Vaccination.user_id == vaccine.user_id,
            Vaccination.recommended_date < vaccine.recommended_date,
            Vaccination.taken == False
        ).all()

        if previous_schedules:
            flash('All prior schedules must be completed before updating this one.', 'warning')
            return redirect(url_for('admin_dashboard'))

        vaccine.taken = True
        db.session.commit()

        # Send email notification to user about status update
        user = User.query.get(vaccine.user_id)
        msg = Message(f"Vaccination Status Update for {vaccine.vaccine_name}",
                      recipients=[user.email])
        msg.body = f"Hello {user.name},\n\nYour vaccination for {vaccine.vaccine_name} has been marked as complete.\n" \
                   "Thank you for your cooperation."
        mail.send(msg)

        flash('Vaccination status updated successfully!', 'success')
    else:
        flash('Vaccination not found.', 'danger')

    return redirect(url_for('admin_dashboard'))

@app.route('/generate_vaccination_certificate/<int:vaccine_id>')
@login_required
def generate_vaccination_certificate(vaccine_id):
    # Ensure the user is authorized to access the certificate
    vaccine = Vaccination.query.get(vaccine_id)
    if not vaccine or vaccine.user_id != current_user.id:
        flash('You are not authorized to access this certificate.', 'danger')
        return redirect(url_for('user_dashboard'))

    user = User.query.get(current_user.id)
    vaccine_date = vaccine.recommended_date
    vaccine_name = vaccine.vaccine_name

    # Generate certificate image
    certificate_image = create_certificate(user, vaccine_name, vaccine_date)
    
    # Save the image to a BytesIO object
    img_io = BytesIO()
    certificate_image.save(img_io, 'PNG')
    img_io.seek(0)

    # Send the certificate to the user
    return send_file(img_io, mimetype='image/png', as_attachment=True, download_name=f'{user.name}_vaccination_certificate.png')

@app.route('/download_vaccine_details/<int:vaccine_id>', methods=['GET'])
@login_required
def download_vaccine_details(vaccine_id):
    # Ensure the vaccine exists and is accessible
    vaccine = Vaccination.query.get(vaccine_id)
    if not vaccine:
        flash('Vaccination not found.', 'danger')
        return redirect(url_for('user_dashboard'))

    # Generate the vaccine certificate image
    user = User.query.get(vaccine.user_id)
    certificate_image = create_certificate(user, vaccine.vaccine_name, vaccine.recommended_date)

    # Save the image to a BytesIO object
    img_io = BytesIO()
    certificate_image.save(img_io, 'PNG')
    img_io.seek(0)

    # Send the certificate as a file download
    return send_file(img_io, mimetype='image/png', as_attachment=True, download_name=f'{user.name}_vaccine_details.png')



from PIL import Image, ImageDraw, ImageFont # type: ignore
from io import BytesIO


from PIL import Image, ImageDraw, ImageFont # type: ignore
from io import BytesIO

def create_certificate(user, vaccine_name, vaccine_date):
    # Create a blank image with white background
    img = Image.new('RGB', (800, 600), color='white')
    d = ImageDraw.Draw(img)

    # Load a font and set the font size
    try:
        font = ImageFont.truetype("arial.ttf", 40)  # You can adjust the size here
    except IOError:
        font = ImageFont.load_default()

    # Define the text to be added to the image
    title = "Vaccination Certificate"
    name = f"Name: {user.name}"
    vaccine_info = f"Vaccine: {vaccine_name}"
    date = f"Date: {vaccine_date.strftime('%Y-%m-%d')}"
    birth_date = f"Birth Date: {user.birth_date.strftime('%Y-%m-%d')}" if user.birth_date else "Birth Date: N/A"
    gender = f"Gender: {user.gender}" if user.gender else "Gender: N/A"

    # Combine all the lines of text
    text_lines = [title, name, vaccine_info, date, birth_date, gender]
    
    # Calculate max width and total height of all the lines
    max_width = max([d.textbbox((0, 0), line, font=font)[2] for line in text_lines])  # 2nd element is the width of text
    line_height = d.textbbox((0, 0), text_lines[0], font=font)[3]  # Height of one line of text
    total_height = line_height * len(text_lines) + 40 * (len(text_lines) - 1)  # Add 40px space between lines

    # Calculate starting position to center the text
    y_offset = (img.height - total_height) // 2
    x_offset = (img.width - max_width) // 2

    # Add the title and other text lines
    for i, line in enumerate(text_lines):
        d.text((x_offset, y_offset), line, fill="black", font=font)
        y_offset += line_height + 40  # Move down by line height + additional spacing

    return img


@app.route('/approve_vaccine/<int:vaccine_id>', methods=['POST'])
@login_required
def approve_vaccine(vaccine_id):
    if not current_user.is_authenticated or current_user.get_id() != '1':  # Check if admin is logged in
        flash('Access restricted to admins.', 'danger')
        return redirect(url_for('admin_login'))

    vaccine = Vaccination.query.get(vaccine_id)
    if vaccine:
        vaccine.taken = True  # Mark the vaccine as taken upon approval
        db.session.commit()

        # Send approval notification email to the user
        user = User.query.get(vaccine.user_id)
        msg = Message(f"Vaccination Approved for {vaccine.vaccine_name}",
                      recipients=[user.email])
        msg.body = f"Hello {user.name},\n\nYour vaccination for {vaccine.vaccine_name} has been approved.\n" \
                   "You can now download your vaccination certificate from your dashboard."
        mail.send(msg)

        flash('Vaccination approved and status updated successfully!', 'success')
    else:
        flash('Vaccination not found.', 'danger')

    return redirect(url_for('admin_dashboard'))

from collections import Counter

@app.route('/feedback')
@login_required
def view_feedback():
    if not current_user.is_authenticated or current_user.get_id() != '1':  # Check if admin is logged in
        flash('Access restricted to admins.', 'danger')
        return redirect(url_for('admin_login'))

    feedbacks = Feedback.query.all()

    return render_template('view_feedback.html', feedbacks=feedbacks)

# @app.route('/delete_feedback/<int:feedback_id>', methods=['POST'])
# @login_required
# def delete_feedback(feedback_id):
#     if not current_user.is_authenticated or current_user.get_id() != '1':  # Check if admin is logged in
#         flash('Access restricted to admins.', 'danger')
#         return redirect(url_for('admin_login'))

#     feedback = Feedback.query.get(feedback_id)
#     if feedback:
#         db.session.delete(feedback)
#         db.session.commit()
#         flash('Feedback deleted successfully!', 'success')
#     else:
#         flash('Feedback not found.', 'danger')

#     return redirect(url_for('admin_dashboard'))

#newwwwwwww

@app.route('/admin/respond_feedback/<int:feedback_id>', methods=['POST'])
@login_required
def respond_feedback(feedback_id):
    if not current_user.is_admin:
        flash("Unauthorized action!", "danger")
        return redirect(url_for('admin_dashboard'))

    feedback = Feedback.query.get_or_404(feedback_id)
    feedback.admin_response = request.form.get('admin_response')
    db.session.commit()
    
    flash("Response submitted successfully!", "success")
    return redirect(url_for('admin_dashboard'))


@app.route('/user/reply_feedback/<int:feedback_id>', methods=['POST'])
@login_required
def reply_feedback(feedback_id):
    feedback = Feedback.query.get_or_404(feedback_id)

    if feedback.user_id != current_user.id:
        flash("Unauthorized action!", "danger")
        return redirect(url_for('user_dashboard'))

    feedback.user_reply = request.form.get('user_reply')
    db.session.commit()
    
    flash("Reply submitted successfully!", "success")
    return redirect(url_for('user_dashboard'))


@app.route('/user/delete_feedback/<int:feedback_id>', methods=['POST'])
@login_required
def delete_feedback(feedback_id):
    feedback = Feedback.query.get_or_404(feedback_id)

    if feedback.user_id != current_user.id:
        flash("Unauthorized action!", "danger")
        return redirect(url_for('user_dashboard'))

    db.session.delete(feedback)
    db.session.commit()
    
    flash("Feedback deleted successfully!", "success")
    return redirect(url_for('user_dashboard'))


@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/faq')
def faq():
    return render_template('faq.html')

@app.errorhandler(404)
def page_not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(error):
    return render_template('500.html'), 500

if __name__ == "__main__":
    app.run(debug=True)












