from flask import render_template, url_for, current_app
from flask_mail import Message
from app import mail
from app.models.user import User
from app.models.event import Event
from app.models.certificate import Certificate
from app.models.announcement import Announcement


def send_email(to, subject, template, **kwargs):
    """
    Send email using Flask-Mail
    """
    # Add base URL to kwargs for use in templates
    kwargs['base_url'] = current_app.config.get('FRONTEND_URL', 'http://localhost:3000')

    msg = Message(
        subject=subject,
        sender=current_app.config['MAIL_DEFAULT_SENDER'],
        recipients=[to]
    )

    msg.html = render_template(f'email/{template}', **kwargs)

    try:
        mail.send(msg)
        current_app.logger.info(f"Email sent to {to} with subject: {subject}")
        return True
    except Exception as e:
        current_app.logger.error(f"Failed to send email to {to}: {str(e)}")
        return False


def send_event_approval_email(event_id, status, reason=None):
    """
    Send event approval/rejection email to coordinator
    """
    from app.models.event import Event
    from app.models.user import User

    event = Event.query.get(event_id)
    if not event:
        current_app.logger.error(f"Event {event_id} not found for approval email")
        return False

    coordinator = User.query.get(event.coordinator_id)
    if not coordinator:
        current_app.logger.error(f"Coordinator {event.coordinator_id} not found for event {event_id}")
        return False

    subject = f"Event {status.capitalize()}: {event.title}"
    return send_email(
        to=coordinator.email,
        subject=subject,
        template="event_approval.html",
        coordinator=coordinator,
        event=event,
        status=status,
        reason=reason
    )


def send_event_registration_email(participation_id):
    """
    Send event registration confirmation email to participant
    """
    from app.models.event import Participation
    from app.models.user import User

    participation = Participation.query.get(participation_id)
    if not participation:
        current_app.logger.error(f"Participation {participation_id} not found for registration email")
        return False

    participant = User.query.get(participation.user_id)
    event = Event.query.get(participation.event_id)

    if not participant or not event:
        current_app.logger.error(f"Participant or event not found for participation {participation_id}")
        return False

    subject = f"Registration Confirmation: {event.title}"
    return send_email(
        to=participant.email,
        subject=subject,
        template="event_registration.html",
        participant=participant,
        event=event
    )


def send_certificate_email(to_email, user_name, event_title, certificate_number, pdf_buffer):
    """
    Send certificate email with PDF attachment
    """
    try:
        msg = Message(
            subject=f"Certificate Issued: {event_title}",
            sender=current_app.config['MAIL_DEFAULT_SENDER'],
            recipients=[to_email]
        )

        # Email body
        msg.html = f"""
        <html>
        <body>
            <h2>Certificate Issued</h2>
            <p>Dear {user_name},</p>
            <p>Congratulations! Your certificate for the event <strong>{event_title}</strong> has been issued.</p>
            <p>Certificate Number: <strong>{certificate_number}</strong></p>
            <p>Please find your certificate attached to this email.</p>
            <br>
            <p>Best regards,<br>Event Management Team</p>
        </body>
        </html>
        """

        # Attach PDF
        msg.attach(
            filename=f"certificate_{certificate_number}.pdf",
            content_type="application/pdf",
            data=pdf_buffer
        )

        mail.send(msg)
        current_app.logger.info(f"Certificate email sent to {to_email}")
        return True
    except Exception as e:
        current_app.logger.error(f"Failed to send certificate email to {to_email}: {str(e)}")
        return False


def send_certificate_email_old(certificate_id):
    """
    Send certificate issued email to participant
    """
    certificate = Certificate.query.get(certificate_id)
    if not certificate:
        current_app.logger.error(f"Certificate {certificate_id} not found for email")
        return False

    participant = User.query.get(certificate.user_id)
    event = Event.query.get(certificate.event_id)

    if not participant or not event:
        current_app.logger.error(f"Participant or event not found for certificate {certificate_id}")
        return False

    # Generate download URL
    download_url = url_for(
        'certificates.download_certificate',
        certificate_id=certificate.certificate_id,
        _external=True
    )

    subject = f"Certificate Issued: {event.title}"
    return send_email(
        to=participant.email,
        subject=subject,
        template="certificate_issued.html",
        participant=participant,
        event=event,
        certificate=certificate,
        download_url=download_url
    )


def send_announcement_email(announcement_id, user_id):
    """
    Send announcement email to user
    """
    announcement = Announcement.query.get(announcement_id)
    user = User.query.get(user_id)

    if not announcement or not user:
        current_app.logger.error(f"Announcement or user not found for announcement email")
        return False

    subject = f"Announcement: {announcement.title}"
    return send_email(
        to=user.email,
        subject=subject,
        template="announcement.html",
        user=user,
        announcement=announcement
    )


def send_password_reset_email(user_id, reset_token):
    """
    Send password reset email to user
    """
    user = User.query.get(user_id)
    if not user:
        current_app.logger.error(f"User {user_id} not found for password reset email")
        return False

    reset_link = f"{current_app.config.get('FRONTEND_URL', 'http://localhost:3000')}/reset-password.html?token={reset_token}"

    # In development mode, just log the reset link instead of sending email
    if current_app.config.get('MAIL_SUPPRESS_SEND', True):
        print(f"\n{'='*60}")
        print(f"PASSWORD RESET EMAIL (Development Mode)")
        print(f"{'='*60}")
        print(f"To: {user.email}")
        print(f"User: {user.first_name} {user.last_name}")
        print(f"Reset Link: {reset_link}")
        print(f"{'='*60}\n")
        current_app.logger.info(f"Password reset link for {user.email}: {reset_link}")
        return True

    subject = "Password Reset Request"
    return send_email(
        to=user.email,
        subject=subject,
        template="password_reset.html",
        user=user,
        reset_link=reset_link
    )


def send_bulk_announcement(announcement_id, user_ids):
    """
    Send announcement to multiple users
    """
    success_count = 0
    failure_count = 0

    for user_id in user_ids:
        if send_announcement_email(announcement_id, user_id):
            success_count += 1
        else:
            failure_count += 1

    return success_count, failure_count
