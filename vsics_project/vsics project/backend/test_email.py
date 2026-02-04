from app import create_app, mail
from flask_mail import Message

app = create_app()

with app.app_context():
    msg = Message(
        subject='Test Email',
        sender=app.config['MAIL_DEFAULT_SENDER'],
        recipients=['test@example.com'],
        body='This is a test email from the College Event Management System.'
    )
    
    try:
        mail.send(msg)
        print('Test email sent successfully!')
    except Exception as e:
        print(f'Failed to send test email: {str(e)}')