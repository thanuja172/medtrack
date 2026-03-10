from flask import Flask, render_template, request, redirect, session, jsonify
import sqlite3
from datetime import datetime
import os
import requests
import boto3
from botocore.exceptions import ClientError
import json

app = Flask(__name__)
app.secret_key = 'healthcare_secret_key_2026'

# ============ AWS CONFIGURATION ============
AWS_REGION = 'us-east-1'
AWS_ACCESS_KEY = os.getenv('AWS_ACCESS_KEY_ID', 'your_access_key')
AWS_SECRET_KEY = os.getenv('AWS_SECRET_ACCESS_KEY', 'your_secret_key')

# Initialize AWS clients
sns_client = boto3.client(
    'sns',
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY
)

dynamodb = boto3.resource(
    'dynamodb',
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY
)

# DynamoDB table reference
medical_records_table = dynamodb.Table('medical_records')

# SNS Topic ARN (Create this in AWS console or via Terraform)
SNS_APPOINTMENT_REMINDER_TOPIC = "arn:aws:sns:us-east-1:123456789012:healthcare-appointment-reminders"
SNS_MEDICAL_ALERT_TOPIC = "arn:aws:sns:us-east-1:123456789012:healthcare-medical-alerts"

# ============ API CONFIGURATION ============
# Example API endpoints
WEATHER_API = "https://api.weatherapi.com/v1/current.json"
WEATHER_API_KEY = "your_api_key"  # Get from weatherapi.com

# Hospital/Doctor API
DOCTOR_API = "https://api.example.com/doctors"
DOCTOR_API_KEY = "your_api_key"

# Medicine/Pharmacy API
MEDICINE_API = "https://api.example.com/medicines"

# ============ SNS NOTIFICATION FUNCTIONS ============
def send_appointment_notification(phone, user_name, doctor, appointment_date, appointment_time):
    """Send appointment reminder via SNS SMS"""
    try:
        message = f"Hello {user_name}! Reminder: You have an appointment with {doctor} on {appointment_date} at {appointment_time}. Please reply CONFIRM or SKIP."
        
        response = sns_client.publish(
            PhoneNumber=phone,
            Message=message,
            Subject='Appointment Reminder'
        )
        
        return {
            'status': 'success',
            'message_id': response['MessageId'],
            'type': 'SMS'
        }
    except ClientError as e:
        return {
            'status': 'error',
            'message': str(e),
            'error_code': e.response['Error']['Code']
        }

def send_appointment_topic_notification(topic_arn, user_name, doctor, appointment_date, appointment_time):
    """Send appointment notification via SNS Topic (email/SMS subscribers)"""
    try:
        message = {
            'type': 'AppointmentReminder',
            'user_name': user_name,
            'doctor': doctor,
            'date': appointment_date,
            'time': appointment_time,
            'timestamp': datetime.now().isoformat()
        }
        
        response = sns_client.publish(
            TopicArn=topic_arn,
            Subject=f'Appointment Reminder - {doctor}',
            Message=json.dumps(message, indent=2)
        )
        
        return {
            'status': 'success',
            'message_id': response['MessageId'],
            'type': 'Topic'
        }
    except ClientError as e:
        return {
            'status': 'error',
            'message': str(e),
            'error_code': e.response['Error']['Code']
        }

def send_medical_alert(topic_arn, user_name, alert_type, alert_message, severity='normal'):
    """Send medical alert via SNS"""
    try:
        message = {
            'type': 'MedicalAlert',
            'alert_type': alert_type,
            'user_name': user_name,
            'message': alert_message,
            'severity': severity,
            'timestamp': datetime.now().isoformat()
        }
        
        subject = f"[{severity.upper()}] Medical Alert - {alert_type}"
        
        response = sns_client.publish(
            TopicArn=topic_arn,
            Subject=subject,
            Message=json.dumps(message, indent=2)
        )
        
        return {
            'status': 'success',
            'message_id': response['MessageId']
        }
    except ClientError as e:
        return {
            'status': 'error',
            'message': str(e)
        }

def subscribe_to_notifications(phone, email, notification_type='all'):
    """Subscribe user to SNS notifications"""
    try:
        subscriptions = []
        
        # Subscribe phone to SMS
        if phone:
            sms_response = sns_client.subscribe(
                TopicArn=SNS_APPOINTMENT_REMINDER_TOPIC,
                Protocol='sms',
                Endpoint=phone
            )
            subscriptions.append({
                'type': 'SMS',
                'endpoint': phone,
                'subscription_arn': sms_response['SubscriptionArn']
            })
        
        # Subscribe email to notifications
        if email:
            email_response = sns_client.subscribe(
                TopicArn=SNS_APPOINTMENT_REMINDER_TOPIC,
                Protocol='email',
                Endpoint=email
            )
            subscriptions.append({
                'type': 'Email',
                'endpoint': email,
                'subscription_arn': email_response['SubscriptionArn']
            })
        
        return {
            'status': 'success',
            'subscriptions': subscriptions
        }
    except ClientError as e:
        return {
            'status': 'error',
            'message': str(e)
        }

# ============ DYNAMODB FUNCTIONS ============
def save_medical_record_dynamodb(user_id, record_type, description, date, doctor_notes=''):
    """Save medical record to DynamoDB"""
    try:
        record_id = f"{user_id}#{datetime.now().isoformat()}"
        
        response = medical_records_table.put_item(
            Item={
                'user_id': user_id,
                'record_id': record_id,
                'record_type': record_type,
                'description': description,
                'date': date,
                'doctor_notes': doctor_notes,
                'created_at': datetime.now().isoformat(),
                'status': 'active'
            }
        )
        
        return {
            'status': 'success',
            'record_id': record_id,
            'message': 'Record saved to DynamoDB'
        }
    except ClientError as e:
        return {
            'status': 'error',
            'message': str(e)
        }

def get_medical_records_dynamodb(user_id):
    """Get all medical records for a user from DynamoDB"""
    try:
        response = medical_records_table.query(
            KeyConditionExpression='user_id = :uid',
            ExpressionAttributeValues={
                ':uid': user_id
            },
            ScanIndexForward=False  # Sort by descending date
        )
        
        return {
            'status': 'success',
            'records': response.get('Items', []),
            'count': response['Count']
        }
    except ClientError as e:
        return {
            'status': 'error',
            'message': str(e)
        }

def update_medical_record_dynamodb(user_id, record_id, **kwargs):
    """Update a medical record in DynamoDB"""
    try:
        update_expression = "SET "
        expression_values = {}
        
        for key, value in kwargs.items():
            update_expression += f"{key} = :{key}, "
            expression_values[f":{key}"] = value
        
        update_expression = update_expression.rstrip(", ")
        update_expression += " SET updated_at = :updated_at"
        expression_values[":updated_at"] = datetime.now().isoformat()
        
        response = medical_records_table.update_item(
            Key={
                'user_id': user_id,
                'record_id': record_id
            },
            UpdateExpression=update_expression,
            ExpressionAttributeValues=expression_values,
            ReturnValues="ALL_NEW"
        )
        
        return {
            'status': 'success',
            'record': response.get('Attributes', {})
        }
    except ClientError as e:
        return {
            'status': 'error',
            'message': str(e)
        }

def delete_medical_record_dynamodb(user_id, record_id):
    """Delete a medical record from DynamoDB"""
    try:
        response = medical_records_table.delete_item(
            Key={
                'user_id': user_id,
                'record_id': record_id
            },
            ReturnValues="ALL_OLD"
        )
        
        return {
            'status': 'success',
            'message': 'Record deleted successfully'
        }
    except ClientError as e:
        return {
            'status': 'error',
            'message': str(e)
        }

# ============ API HELPER FUNCTIONS ============
def get_weather(city):
    """Get weather information for a city"""
    try:
        params = {
            'key': WEATHER_API_KEY,
            'q': city,
            'aqi': 'no'
        }
        response = requests.get(WEATHER_API, params=params, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {'error': str(e)}

def get_doctors(specialty):
    """Get doctors by specialty"""
    try:
        params = {'specialty': specialty}
        headers = {'Authorization': f'Bearer {DOCTOR_API_KEY}'}
        response = requests.get(DOCTOR_API, params=params, headers=headers, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {'error': str(e)}

def get_medicines(query):
    """Search medicines"""
    try:
        params = {'q': query}
        response = requests.get(MEDICINE_API, params=params, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {'error': str(e)}

def send_sms_notification(phone, message):
    """Send SMS via Twilio or similar"""
    try:
        # Example using Twilio
        # from twilio.rest import Client
        # client = Client(account_sid, auth_token)
        # message = client.messages.create(to=phone, from_=from_number, body=message)
        # return {'status': 'sent', 'id': message.sid}
        return {'status': 'sent'}
    except Exception as e:
        return {'error': str(e)}

def send_email_notification(email, subject, body):
    """Send email notification"""
    try:
        # Example using sendgrid
        # import sendgrid
        # from sendgrid.helpers.mail import Mail
        # sg = sendgrid.SendGridAPIClient('api_key')
        # message = Mail(...)
        # response = sg.send(message)
        return {'status': 'sent'}
    except Exception as e:
        return {'error': str(e)}

@app.route('/')
def home():
    return render_template("index.html")


# ============ HEALTH CHECK ENDPOINTS ============
@app.route('/health', methods=['GET'])
def health_check():
    """Check if app is running"""
    return jsonify({
        'status': 'healthy',
        'message': 'Server is running',
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/api/status', methods=['GET'])
def api_status():
    """Check API connectivity status"""
    status = {
        'app': 'running',
        'database': 'checking...',
        'weather_api': 'checking...',
        'timestamp': datetime.now().isoformat()
    }
    
    # Check database
    try:
        con = sqlite3.connect("database.db")
        cur = con.cursor()
        cur.execute("SELECT COUNT(*) FROM users")
        count = cur.fetchone()[0]
        con.close()
        status['database'] = f'connected ({count} users)'
    except Exception as e:
        status['database'] = f'error: {str(e)}'
    
    # Check weather API
    try:
        weather = get_weather("London")
        if 'error' in weather:
            status['weather_api'] = f'error: {weather["error"]}'
        else:
            status['weather_api'] = 'connected'
    except Exception as e:
        status['weather_api'] = f'error: {str(e)}'
    
    return jsonify(status), 200


@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == "POST":
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        phone = request.form.get('phone', '')
        age = request.form.get('age', '')

        con = sqlite3.connect("database.db")
        cur = con.cursor()

        try:
            cur.execute("INSERT INTO users(name,email,password,phone,age) VALUES(?,?,?,?,?)",
                       (name,email,password,phone,age))
            con.commit()
            con.close()
            return redirect("/login")
        except sqlite3.IntegrityError:
            con.close()
            return render_template("register.html", error="Email already registered")

    return render_template("register.html")


@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == "POST":
        email = request.form['email']
        password = request.form['password']

        con = sqlite3.connect("database.db")
        cur = con.cursor()

        cur.execute("SELECT * FROM users WHERE email=? AND password=?",(email,password))
        user = cur.fetchone()
        con.close()

        if user:
            session['user_id'] = user[0]
            session['user_name'] = user[1]
            session['user_email'] = user[2]
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid email or password")

    return render_template("login.html")


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect("/login")
    return render_template("dashboard.html", name=session['user_name'])


@app.route('/book-appointment', methods=['GET','POST'])
def book_appointment():
    if 'user_id' not in session:
        return redirect("/login")
    
    if request.method == "POST":
        doctor = request.form['doctor']
        date = request.form['date']
        time = request.form['time']
        reason = request.form['reason']

        con = sqlite3.connect("database.db")
        cur = con.cursor()

        cur.execute("""INSERT INTO appointments(user_id,doctor,date,time,reason,status)
                      VALUES(?,?,?,?,?,?)""",
                   (session['user_id'], doctor, date, time, reason, 'Pending'))
        con.commit()
        con.close()

        return redirect("/dashboard?msg=Appointment booked successfully!")

    return render_template("book_appointment.html", name=session['user_name'])


@app.route('/medical-records')
def medical_records():
    if 'user_id' not in session:
        return redirect("/login")
    
    con = sqlite3.connect("database.db")
    cur = con.cursor()
    
    cur.execute("SELECT * FROM medical_records WHERE user_id=? ORDER BY date DESC",
               (session['user_id'],))
    records = cur.fetchall()
    con.close()

    return render_template("medical_records.html", name=session['user_name'], records=records)


@app.route('/add-medical-record', methods=['GET','POST'])
def add_medical_record():
    if 'user_id' not in session:
        return redirect("/login")
    
    if request.method == "POST":
        record_type = request.form['record_type']
        description = request.form['description']
        date = request.form['date']

        con = sqlite3.connect("database.db")
        cur = con.cursor()

        cur.execute("""INSERT INTO medical_records(user_id,record_type,description,date)
                      VALUES(?,?,?,?)""",
                   (session['user_id'], record_type, description, date))
        con.commit()
        con.close()

        return redirect("/medical-records?msg=Record added successfully!")

    return render_template("add_medical_record.html", name=session['user_name'])


@app.route('/appointments')
def appointments():
    if 'user_id' not in session:
        return redirect("/login")
    
    con = sqlite3.connect("database.db")
    cur = con.cursor()
    
    cur.execute("SELECT * FROM appointments WHERE user_id=? ORDER BY date DESC",
               (session['user_id'],))
    appointments = cur.fetchall()
    con.close()

    return render_template("appointments.html", name=session['user_name'], appointments=appointments)


@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect("/login")
    
    con = sqlite3.connect("database.db")
    cur = con.cursor()
    
    cur.execute("SELECT * FROM users WHERE id=?", (session['user_id'],))
    user = cur.fetchone()
    con.close()

    return render_template("profile.html", name=session['user_name'], user=user)


@app.route('/logout')
def logout():
    session.clear()
    return redirect("/")


@app.route('/about')
def about():
    return render_template("about.html")


# ============ API ROUTES ============
@app.route('/api/weather', methods=['GET', 'POST'])
def api_weather():
    """API endpoint to get weather data"""
    if request.method == 'POST':
        city = request.form.get('city', 'New York')
    else:
        city = request.args.get('city', 'New York')
    
    weather_data = get_weather(city)
    return jsonify(weather_data)


@app.route('/api/doctors', methods=['GET'])
def api_doctors():
    """API endpoint to get doctors"""
    specialty = request.args.get('specialty', 'General Practitioner')
    doctors = get_doctors(specialty)
    return jsonify(doctors)


@app.route('/api/medicines', methods=['GET'])
def api_medicines():
    """API endpoint to search medicines"""
    query = request.args.get('q', '')
    medicines = get_medicines(query)
    return jsonify(medicines)


@app.route('/api/health-tips', methods=['GET'])
def api_health_tips():
    """API endpoint to get random health tips"""
    tips = [
        "Drink 8 glasses of water daily",
        "Exercise for 30 minutes every day",
        "Get 7-9 hours of sleep",
        "Eat fruits and vegetables",
        "Avoid processed foods",
        "Maintain a healthy weight",
        "Manage stress effectively",
        "Regular health checkups"
    ]
    import random
    return jsonify({'tip': random.choice(tips)})


@app.route('/api/appointment-reminder/<int:appointment_id>', methods=['POST'])
def api_send_reminder(appointment_id):
    """Send appointment reminder via API"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    con = sqlite3.connect("database.db")
    cur = con.cursor()
    cur.execute("SELECT * FROM appointments WHERE id=? AND user_id=?", 
               (appointment_id, session['user_id']))
    appt = cur.fetchone()
    con.close()
    
    if not appt:
        return jsonify({'error': 'Appointment not found'}), 404
    
    # Get user email/phone
    con = sqlite3.connect("database.db")
    cur = con.cursor()
    cur.execute("SELECT email, phone FROM users WHERE id=?", (session['user_id'],))
    user = cur.fetchone()
    con.close()
    
    if user:
        email, phone = user[0], user[1]
        # Send notifications
        email_result = send_email_notification(
            email, 
            "Appointment Reminder",
            f"Your appointment with {appt[2]} is scheduled for {appt[3]} at {appt[4]}"
        )
        
        if phone:
            sms_result = send_sms_notification(
                phone,
                f"Reminder: Your appointment with {appt[2]} is on {appt[3]} at {appt[4]}"
            )
            return jsonify({'email': email_result, 'sms': sms_result})
        
        return jsonify({'email': email_result})
    
    return jsonify({'error': 'User not found'}), 404


@app.route('/api/patient-data', methods=['GET'])
def api_patient_data():
    """Get patient data (for external systems/dashboards)"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    con = sqlite3.connect("database.db")
    cur = con.cursor()
    
    # Get user info
    cur.execute("SELECT * FROM users WHERE id=?", (session['user_id'],))
    user = cur.fetchone()
    
    # Get appointments
    cur.execute("SELECT * FROM appointments WHERE user_id=?", (session['user_id'],))
    appointments = cur.fetchall()
    
    # Get medical records
    cur.execute("SELECT * FROM medical_records WHERE user_id=?", (session['user_id'],))
    records = cur.fetchall()
    
    con.close()
    
    return jsonify({
        'user': {
            'id': user[0],
            'name': user[1],
            'email': user[2],
            'phone': user[4],
            'age': user[5]
        },
        'appointments': [
            {
                'doctor': a[2],
                'date': a[3],
                'time': a[4],
                'reason': a[5],
                'status': a[6]
            } for a in appointments
        ],
        'medical_records': [
            {
                'type': r[2],
                'description': r[3],
                'date': r[4]
            } for r in records
        ]
    })


@app.route('/contact', methods=['GET','POST'])
def contact():
    if request.method == "POST":
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']

        con = sqlite3.connect("database.db")
        cur = con.cursor()

        cur.execute("""INSERT INTO contacts(name,email,message,date)
                      VALUES(?,?,?,?)""",
                   (name, email, message, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        con.commit()
        con.close()

        return render_template("contact.html", success="Thank you! We will contact you soon.")

    return render_template("contact.html")


# ============ AWS SNS & DYNAMODB ROUTES ============
@app.route('/api/send-appointment-sms', methods=['POST'])
def send_appointment_sms():
    """Send appointment reminder via SMS"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    phone = data.get('phone')
    user_name = data.get('user_name')
    doctor = data.get('doctor')
    appointment_date = data.get('date')
    appointment_time = data.get('time')
    
    if not all([phone, user_name, doctor, appointment_date, appointment_time]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    result = send_appointment_notification(phone, user_name, doctor, appointment_date, appointment_time)
    return jsonify(result)


@app.route('/api/subscribe-notifications', methods=['POST'])
def subscribe_notifications():
    """Subscribe user to SNS notifications"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    phone = data.get('phone')
    email = data.get('email')
    notification_type = data.get('type', 'all')
    
    result = subscribe_to_notifications(phone, email, notification_type)
    return jsonify(result)


@app.route('/api/medical-records-dynamodb', methods=['GET'])
def get_dynamodb_records():
    """Get medical records from DynamoDB"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    result = get_medical_records_dynamodb(session['user_id'])
    return jsonify(result)


@app.route('/api/medical-records-dynamodb', methods=['POST'])
def save_dynamodb_record():
    """Save medical record to DynamoDB"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    record_type = data.get('record_type')
    description = data.get('description')
    date = data.get('date')
    doctor_notes = data.get('doctor_notes', '')
    
    if not all([record_type, description, date]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    result = save_medical_record_dynamodb(
        session['user_id'],
        record_type,
        description,
        date,
        doctor_notes
    )
    
    return jsonify(result)


@app.route('/api/medical-records-dynamodb/<record_id>', methods=['PUT'])
def update_dynamodb_record(record_id):
    """Update a medical record in DynamoDB"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    result = update_medical_record_dynamodb(session['user_id'], record_id, **data)
    return jsonify(result)


@app.route('/api/medical-records-dynamodb/<record_id>', methods=['DELETE'])
def delete_dynamodb_record(record_id):
    """Delete a medical record from DynamoDB"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    result = delete_medical_record_dynamodb(session['user_id'], record_id)
    return jsonify(result)


@app.route('/api/send-medical-alert', methods=['POST'])
def send_medical_alert_api():
    """Send medical alert via SNS"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    alert_type = data.get('type')
    alert_message = data.get('message')
    severity = data.get('severity', 'normal')
    
    con = sqlite3.connect("database.db")
    cur = con.cursor()
    cur.execute("SELECT name FROM users WHERE id=?", (session['user_id'],))
    user = cur.fetchone()
    con.close()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    result = send_medical_alert(
        SNS_MEDICAL_ALERT_TOPIC,
        user[0],
        alert_type,
        alert_message,
        severity
    )
    
    return jsonify(result)


@app.route('/api/aws-status', methods=['GET'])
def aws_status():
    """Check AWS SNS and DynamoDB connectivity"""
    status = {
        'sns': 'checking...',
        'dynamodb': 'checking...',
        'timestamp': datetime.now().isoformat()
    }
    
    # Check SNS
    try:
        sns_client.list_topics()
        status['sns'] = 'connected'
    except Exception as e:
        status['sns'] = f'error: {str(e)}'
    
    # Check DynamoDB
    try:
        medical_records_table.table_status
        status['dynamodb'] = 'connected'
    except Exception as e:
        status['dynamodb'] = f'error: {str(e)}'
    
    return jsonify(status)


if __name__ == '__main__':
    app.run(debug=True)