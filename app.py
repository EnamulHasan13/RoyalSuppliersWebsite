from flask import Flask, request, jsonify, render_template, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import requests

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'super-secret-royal-key')
# Configure to use PostgreSQL database "royalsuppliers"
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'postgresql://localhost/royalsuppliers')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Enquiry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    place = db.Column(db.String(100), nullable=False)
    event_date = db.Column(db.String(50), nullable=False)
    venue_type = db.Column(db.String(50), nullable=False)
    enquiry_type = db.Column(db.String(50), nullable=False)
    details = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Ensure DB tables are created
with app.app_context():
    try:
        db.create_all()
    except Exception as e:
        print(f"Warning: Could not connect to PostgreSQL. {e}")

def send_notification(enquiry):
    """
    Mock SMS/WhatsApp Notification Dispatcher.
    Replace these print statements with your API Request (e.g. Twilio API) once you obtain keys.
    """
    numbers = ['8925605997', '9487320653', '9894744731']
    msg = (f"New Royal Suppliers Enquiry!\n"
           f"Name: {enquiry.name}\n"
           f"Phone: {enquiry.phone}\n"
           f"Date: {enquiry.event_date}\n"
           f"Type: {enquiry.enquiry_type}\n"
           f"Venue: {enquiry.venue_type}\n"
           f"Details: {enquiry.details}")
    
    print("\n" + "="*50)
    print("🔔 DISPATCHING SMS/WHATSAPP NOTIFICATIONS 🔔")
    for num in numbers:
        print(f"--> Sending targeted message to {num}:\n{msg}\n")
    print("="*50 + "\n")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/enquiry', methods=['POST'])
def submit_enquiry():
    try:
        data = request.json
        new_enquiry = Enquiry(
            name=data['name'],
            email=data['email'],
            phone=data['phone'],
            place=data['place'],
            event_date=data['date'],
            venue_type=data['venue'],
            enquiry_type=data['service'],
            details=data.get('details', '')
        )
        db.session.add(new_enquiry)
        db.session.commit()
        
        # Dispatch SMS/WhatsApp
        send_notification(new_enquiry)
        
        return jsonify({'status': 'success', 'message': 'Enquiry saved successfully'}), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        if request.form.get('password') == 'royaladmin2026':
            session['admin_logged_in'] = True
            return redirect(url_for('admin'))
        else:
            return render_template('admin.html', error="Invalid Password", auth_required=True)
            
    if not session.get('admin_logged_in'):
        return render_template('admin.html', auth_required=True)
        
    try:
        enquiries = Enquiry.query.order_by(Enquiry.created_at.desc()).all()
        return render_template('admin.html', enquiries=enquiries)
    except Exception as e:
        return render_template('admin.html', db_error=str(e))

@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
