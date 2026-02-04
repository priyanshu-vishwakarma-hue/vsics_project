from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
import io
import os

def generate_certificate_pdf(certificate):
    """Generate a PDF certificate for the given certificate object"""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Add background
    # In a real implementation, you would use a proper certificate template
    c.setFillColorRGB(0.95, 0.95, 0.95)
    c.rect(0, 0, width, height, fill=1)
    
    # Add border
    c.setStrokeColorRGB(0.7, 0.7, 0.7)
    c.setLineWidth(2)
    c.rect(0.5*inch, 0.5*inch, width-1*inch, height-1*inch)
    
    # Add title
    c.setFont("Helvetica-Bold", 24)
    c.setFillColorRGB(0.2, 0.2, 0.6)
    c.drawCentredString(width/2, height-2*inch, "CERTIFICATE OF PARTICIPATION")
    
    # Add text
    c.setFont("Helvetica", 16)
    c.setFillColorRGB(0, 0, 0)
    c.drawCentredString(width/2, height-3*inch, "This certifies that")
    
    # Add participant name
    c.setFont("Helvetica-Bold", 20)
    c.setFillColorRGB(0.2, 0.2, 0.6)
    participant_name = f"{certificate.user.first_name} {certificate.user.last_name}"
    c.drawCentredString(width/2, height-4*inch, participant_name)
    
    # Add event details
    c.setFont("Helvetica", 16)
    c.setFillColorRGB(0, 0, 0)
    c.drawCentredString(width/2, height-5*inch, f"has participated in the event")
    
    c.setFont("Helvetica-Bold", 18)
    c.setFillColorRGB(0.2, 0.2, 0.6)
    c.drawCentredString(width/2, height-6*inch, certificate.event.title)
    
    c.setFont("Helvetica", 14)
    c.setFillColorRGB(0, 0, 0)
    c.drawCentredString(width/2, height-6.5*inch, f"held on {certificate.event.start_date.strftime('%B %d, %Y')}")
    
    # Add certificate number
    c.setFont("Helvetica-Oblique", 10)
    c.setFillColorRGB(0.4, 0.4, 0.4)
    c.drawString(1*inch, 1*inch, f"Certificate Number: {certificate.certificate_number}")
    
    # Add issued date
    c.drawString(1*inch, 0.8*inch, f"Issued on: {certificate.issue_date.strftime('%B %d, %Y')}")
    
    # Add signature line
    c.setFont("Helvetica", 12)
    c.setFillColorRGB(0, 0, 0)
    c.drawString(width-3*inch, 1.5*inch, "_________________________")
    c.drawString(width-3*inch, 1.3*inch, "Event Coordinator")
    
    c.showPage()
    c.save()
    
    buffer.seek(0)
    return buffer.getvalue()