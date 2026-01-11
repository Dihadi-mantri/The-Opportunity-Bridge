from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///opportunity.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    campaigns = db.relationship('Campaign', backref='creator', lazy=True)

class Campaign(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    goal_amount = db.Column(db.Float, nullable=False)
    raised_amount = db.Column(db.Float, default=0.0)
    category = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='pending')
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['user_role'] = user.role
            session['user_name'] = user.name
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['POST'])
def signup():
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
    role = request.form.get('role')
    
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        flash('Email already registered', 'error')
        return redirect(url_for('login'))
    
    hashed_password = generate_password_hash(password)
    new_user = User(name=name, email=email, password=hashed_password, role=role)
    db.session.add(new_user)
    db.session.commit()
    
    flash('Account created successfully! Please login.', 'success')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_role = session.get('user_role')
    user_id = session.get('user_id')
    
    if user_role == 'admin':
        campaigns = Campaign.query.filter_by(status='pending').all()
    elif user_role == 'seeker':
        campaigns = Campaign.query.filter_by(user_id=user_id).all()
    else:
        campaigns = Campaign.query.filter_by(status='active').all()
    
    return render_template('dashboard.html', campaigns=campaigns, user_role=user_role)

@app.route('/create_campaign', methods=['POST'])
def create_campaign():
    if 'user_id' not in session or session.get('user_role') != 'seeker':
        return redirect(url_for('login'))
    
    title = request.form.get('title')
    description = request.form.get('description')
    goal_amount = float(request.form.get('goal_amount'))
    category = request.form.get('category')
    
    new_campaign = Campaign(
        title=title,
        description=description,
        goal_amount=goal_amount,
        category=category,
        user_id=session['user_id'],
        status='pending'
    )
    
    db.session.add(new_campaign)
    db.session.commit()
    
    flash('Campaign submitted for approval!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/approve_campaign/<int:campaign_id>', methods=['POST'])
def approve_campaign(campaign_id):
    if 'user_id' not in session or session.get('user_role') != 'admin':
        return redirect(url_for('login'))
    
    campaign = Campaign.query.get_or_404(campaign_id)
    campaign.status = 'active'
    db.session.commit()
    
    flash('Campaign approved successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/donate/<int:campaign_id>', methods=['POST'])
def donate(campaign_id):
    if 'user_id' not in session or session.get('user_role') != 'donor':
        return redirect(url_for('login'))
    
    campaign = Campaign.query.get_or_404(campaign_id)
    amount = float(request.form.get('amount', 0))
    
    if amount > 0:
        campaign.raised_amount += amount
        db.session.commit()
        flash(f'Thank you for donating ${amount:.2f}!', 'success')
    
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

def init_db():
    with app.app_context():
        db.create_all()
        
        admin = User.query.filter_by(email='admin@opportunitybridge.com').first()
        if not admin:
            admin_user = User(
                name='Admin',
                email='admin@opportunitybridge.com',
                password=generate_password_hash('admin123'),
                role='admin'
            )
            db.session.add(admin_user)
            db.session.commit()
            print("Default admin created: admin@opportunitybridge.com / admin123")

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
