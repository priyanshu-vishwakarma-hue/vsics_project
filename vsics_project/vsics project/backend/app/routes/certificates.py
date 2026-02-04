from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from sqlalchemy import func
from datetime import datetime, date
from app import db
from app.models.certificate import Certificate
from app.models.event import Event, Participation
from app.models.user import User
from app.utils.certificate_generator import generate_certificate_pdf
from app.utils.email_helper import send_certificate_email
import io
import os
import uuid

certificates_bp = Blueprint('certificates', __name__)

@certificates_bp.route('/', methods=['GET'])
@jwt_required()
def list_certificates():
    """List all certificates with filtering"""
    claims = get_jwt()
    user_id = get_jwt_identity()
    
    # Get query parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    event_id = request.args.get('event_id', type=int)
    certificate_user_id = request.args.get('user_id', type=int)
    status = request.args.get('status')
    format_type = request.args.get('format', 'json')
    
    # Build query based on permissions
    if claims.get('role') == 'admin':
        # Admin can see all certificates
        query = Certificate.query
    else:
        # Users can only see their own certificates that were issued after they registered
        user = User.query.get(user_id)
        if user:
            query = Certificate.query.filter(
                Certificate.user_id == user_id,
                Certificate.issue_date >= user.created_at.date()
            )
        else:
            query = Certificate.query.filter_by(user_id=user_id)
    
    # Apply filters
    if event_id:
        query = query.filter_by(event_id=event_id)
    if certificate_user_id and claims.get('role') == 'admin':
        query = query.filter_by(user_id=certificate_user_id)
    if status:
        query = query.filter_by(status=status)
    
    # Order by creation date descending
    query = query.order_by(Certificate.created_at.desc())
    
    # Paginate
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    certificates = pagination.items
    
    if format_type == 'json':
        return jsonify({
            'certificates': [certificate.to_dict() for certificate in certificates],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages
            }
        }), 200
    else:
        return render_template('certificates_list.html',
                             certificates=certificates,
                             pagination=pagination)

@certificates_bp.route('/generate', methods=['POST'])
@jwt_required()
def generate_certificates():
    """Generate certificates for event participants"""
    claims = get_jwt()
    user_id = get_jwt_identity()
    
    # Only admins can generate certificates
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['event_id', 'user_ids']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    # Validate event exists
    event = Event.query.get(data['event_id'])
    if not event:
        return jsonify({'error': 'Event not found'}), 404
    
    # Validate user_ids is a list
    if not isinstance(data['user_ids'], list):
        return jsonify({'error': 'user_ids must be an array'}), 400
    
    generated_certificates = []
    errors = []
    
    for user_id_to_certify in data['user_ids']:
        try:
            # Check if user exists
            user = User.query.get(user_id_to_certify)
            if not user:
                errors.append(f'User {user_id_to_certify} not found')
                continue
            
            # Check if user participated in the event
            participation = Participation.query.filter_by(
                user_id=user_id_to_certify, 
                event_id=data['event_id']
            ).first()
            
            if not participation:
                errors.append(f'User {user.first_name} {user.last_name} did not participate in this event')
                continue
            
            # Check if user registered before the event participation
            if participation.registered_at < user.created_at:
                errors.append(f'User {user.first_name} {user.last_name} registered after event participation')
                continue
            
            # Check if certificate already exists
            existing_certificate = Certificate.query.filter_by(
                user_id=user_id_to_certify, 
                event_id=data['event_id']
            ).first()
            
            if existing_certificate:
                errors.append(f'Certificate already exists for {user.first_name} {user.last_name}')
                continue
            
            # Generate unique certificate number
            certificate_number = f"CERT-{event.id}-{user_id_to_certify}-{datetime.now().strftime('%Y%m%d')}"
            
            # Create new certificate
            certificate = Certificate(
                user_id=user_id_to_certify,
                event_id=data['event_id'],
                certificate_number=certificate_number,
                issue_date=date.today(),
                status='pending',
                issued_by=user_id
            )
            
            db.session.add(certificate)
            generated_certificates.append(certificate)
            
        except Exception as e:
            errors.append(f'Error generating certificate for user {user_id_to_certify}: {str(e)}')
    
    # Commit all successful certificates
    if generated_certificates:
        db.session.commit()
    
    return jsonify({
        'message': f'Generated {len(generated_certificates)} certificates',
        'certificates': [cert.to_dict() for cert in generated_certificates],
        'errors': errors
    }), 201 if generated_certificates else 400

@certificates_bp.route('/<int:certificate_id>/download', methods=['GET'])
@jwt_required()
def download_certificate(certificate_id):
    """Download certificate PDF"""
    claims = get_jwt()
    user_id = get_jwt_identity()
    
    certificate = Certificate.query.get_or_404(certificate_id)
    
    # Check permissions - admin or certificate owner
    if claims.get('role') != 'admin' and certificate.user_id != user_id:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Check if certificate is approved
    if certificate.status != 'issued':
        return jsonify({'error': 'Certificate is not yet issued'}), 400
    
    try:
        # Generate PDF
        pdf_buffer = generate_certificate_pdf(certificate)
        
        return send_file(
            io.BytesIO(pdf_buffer),
            download_name=f"certificate_{certificate.certificate_number}.pdf",
            mimetype='application/pdf'
        )
    except Exception as e:
        return jsonify({'error': f'Error generating PDF: {str(e)}'}), 500

@certificates_bp.route('/<int:certificate_id>/email', methods=['POST'])
@jwt_required()
def email_certificate(certificate_id):
    """Email certificate to user"""
    claims = get_jwt()
    
    # Only admins can email certificates
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    certificate = Certificate.query.get_or_404(certificate_id)
    
    # Check if certificate is approved
    if certificate.status != 'issued':
        return jsonify({'error': 'Certificate is not yet issued'}), 400
    
    try:
        # Generate PDF
        pdf_buffer = generate_certificate_pdf(certificate)
        
        # Send email
        success = send_certificate_email(
            certificate.user.email,
            certificate.user.first_name,
            certificate.event.title,
            certificate.certificate_number,
            pdf_buffer
        )
        
        if success:
            return jsonify({'message': 'Certificate emailed successfully'}), 200
        else:
            return jsonify({'error': 'Failed to send email'}), 500
            
    except Exception as e:
        return jsonify({'error': f'Error sending email: {str(e)}'}), 500

@certificates_bp.route('/<int:certificate_id>/approve', methods=['PUT'])
@jwt_required()
def approve_certificate(certificate_id):
    """Approve certificate"""
    claims = get_jwt()
    user_id = get_jwt_identity()
    
    # Only admins can approve certificates
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    certificate = Certificate.query.get_or_404(certificate_id)
    
    # Update certificate status
    certificate.status = 'issued'
    certificate.issued_by = user_id
    certificate.issue_date = date.today()
    
    db.session.commit()
    
    return jsonify({
        'message': 'Certificate approved successfully',
        'certificate': certificate.to_dict()
    }), 200

@certificates_bp.route('/verify/<certificate_number>', methods=['GET'])
def verify_certificate(certificate_number):
    """Verify certificate by certificate number (public endpoint)"""
    certificate = Certificate.query.filter_by(certificate_number=certificate_number).first()
    
    if not certificate:
        return jsonify({'error': 'Certificate not found'}), 404
    
    if certificate.status != 'issued':
        return jsonify({'error': 'Certificate is not valid'}), 400
    
    return jsonify({
        'valid': True,
        'certificate': {
            'certificate_number': certificate.certificate_number,
            'user_name': f"{certificate.user.first_name} {certificate.user.last_name}",
            'event_title': certificate.event.title,
            'issue_date': certificate.issue_date.isoformat(),
            'status': certificate.status
        }
    }), 200