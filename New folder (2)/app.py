from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'pulseguard-secret-key-2024' # Change this in production
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pulseguard.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Import models after db definition to avoid circular imports
from models import User, Prediction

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
            session['user_name'] = user.name
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        age = request.form.get('age')
        
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already exists', 'error')
            return redirect(url_for('register'))
        
        new_user = User(name=name, email=email, password=generate_password_hash(password, method='scrypt'), age=age)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    user = User.query.get(user_id)
    predictions = Prediction.query.filter_by(user_id=user_id).order_by(Prediction.date.desc()).all()
    return render_template('dashboard.html', user=user, predictions=predictions)

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # Mock prediction logic for now
        # In a real app, this would use a loaded ML model
        age = int(request.form.get('age'))
        bmi = float(request.form.get('bmi'))
        heart_rate = int(request.form.get('heart_rate'))
        
        # Simple dummy logic
        systolic = 110 + (age * 0.5) + (bmi * 0.2)
        diastolic = 70 + (age * 0.3) + (bmi * 0.1)
        
        risk_level = 'Normal'
        if systolic > 130 or diastolic > 85:
            risk_level = 'Pre-hypertension'
        if systolic > 140 or diastolic > 90:
            risk_level = 'High Risk'
            
        new_prediction = Prediction(
            user_id=session['user_id'],
            systolic=int(systolic),
            diastolic=int(diastolic),
            heart_rate=heart_rate,
            risk_level=risk_level
        )
        db.session.add(new_prediction)
        db.session.commit()
        
        return redirect(url_for('dashboard'))
        
    return render_template('predict.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('user_name', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
