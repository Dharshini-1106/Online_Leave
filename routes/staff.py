from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file, current_app
from flask_login import login_required, current_user
from flask_mail import Message
from bson import ObjectId
from models import Leave, User, db
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from docx import Document
import io
staff_bp = Blueprint('staff', __name__)
@staff_bp.route('/staff-dashboard')
@login_required
def staff_dashboard():
    if not current_user.is_staff:
        flash('Access denied')
        return redirect(url_for('leave.apply'))
    leaves = Leave.get_all()
    filtered_leaves = []
    for leave in leaves:
        user = User.get_by_id(leave['user_id'])
        if user and not user.is_admin and not user.is_staff:
            leave['username'] = user.username
            filtered_leaves.append(leave)
    return render_template('staff_dashboard.html', leaves=filtered_leaves)
@staff_bp.route('/approve/<leave_id>')
@login_required
def approve_leave(leave_id):
    if not current_user.is_staff:
        flash('Access denied')
        return redirect(url_for('leave.apply'))
    Leave.update_status(leave_id, 'Approved')
    leave = db.leaves.find_one({'_id': ObjectId(leave_id)})
    user = User.get_by_id(leave['user_id'])
    msg = Message('Leave Approved',
                  sender=current_app.config['MAIL_USERNAME'],
                  recipients=[user.email])
    msg.body = f'Dear {user.username},\n\nYour leave application from {leave["start_date"]} to {leave["end_date"]} for the reason: {leave["reason"]} has been approved.\n\nRegards,\nStaff Team\nNEC College'
    current_app.mail.send(msg)
    flash('Leave approved')
    return redirect(url_for('staff.staff_dashboard'))
@staff_bp.route('/reject/<leave_id>')
@login_required
def reject_leave(leave_id):
    if not current_user.is_staff:
        flash('Access denied')
        return redirect(url_for('leave.apply'))
    Leave.update_status(leave_id, 'Rejected')
    leave = db.leaves.find_one({'_id': ObjectId(leave_id)})
    user = User.get_by_id(leave['user_id'])
    msg = Message('Leave Rejected',
                  sender=current_app.config['MAIL_USERNAME'],
                  recipients=[user.email])
    msg.body = f'Dear {user.username},\n\nYour leave application from {leave["start_date"]} to {leave["end_date"]} for the reason: {leave["reason"]} has been rejected.\n\nRegards,\nStaff Team\nNEC College'
    current_app.mail.send(msg)
    flash('Leave rejected')
    return redirect(url_for('staff.staff_dashboard'))
@staff_bp.route('/download-approved-pdf')
@login_required
def download_approved_pdf():
    if not current_user.is_staff:
        flash('Access denied')
        return redirect(url_for('leave.apply'))

    leaves = list(db.leaves.find({'status': 'Approved'}))
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, height - 50, "NEC College - Approved Leave Applications")

    c.setFont("Helvetica", 12)
    y = height - 100
    c.drawString(50, y, "Student Name")
    c.drawString(150, y, "Start Date")
    c.drawString(250, y, "End Date")
    c.drawString(350, y, "Reason")
    y -= 20

    for leave in leaves:
        user = User.get_by_id(leave['user_id'])
        c.drawString(50, y, str(user.username))
        c.drawString(150, y, leave['start_date'])
        c.drawString(250, y, leave['end_date'])
        c.drawString(350, y, leave['reason'])
        y -= 20
        if y < 50:
            c.showPage()
            y = height - 50

    c.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name='approved_leaves.pdf', mimetype='application/pdf')

@staff_bp.route('/download-rejected-pdf')
@login_required
def download_rejected_pdf():
    if not current_user.is_staff:
        flash('Access denied')
        return redirect(url_for('leave.apply'))

    leaves = list(db.leaves.find({'status': 'Rejected'}))
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, height - 50, "NEC College - Rejected Leave Applications")

    c.setFont("Helvetica", 12)
    y = height - 100
    c.drawString(50, y, "Student Name")
    c.drawString(150, y, "Start Date")
    c.drawString(250, y, "End Date")
    c.drawString(350, y, "Reason")
    y -= 20

    for leave in leaves:
        user = User.get_by_id(leave['user_id'])
        c.drawString(50, y, str(user.username))
        c.drawString(150, y, leave['start_date'])
        c.drawString(250, y, leave['end_date'])
        c.drawString(350, y, leave['reason'])
        y -= 20
        if y < 50:
            c.showPage()
            y = height - 50

    c.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name='rejected_leaves.pdf', mimetype='application/pdf')

@staff_bp.route('/download-approved-docx')
@login_required
def download_approved_docx():
    if not current_user.is_staff:
        flash('Access denied')
        return redirect(url_for('leave.apply'))

    leaves = list(db.leaves.find({'status': 'Approved'}))
    doc = Document()
    doc.add_heading('NEC College - Approved Leave Applications', 0)

    table = doc.add_table(rows=1, cols=4)
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Student Name'
    hdr_cells[1].text = 'Start Date'
    hdr_cells[2].text = 'End Date'
    hdr_cells[3].text = 'Reason'

    for leave in leaves:
        user = User.get_by_id(leave['user_id'])
        row_cells = table.add_row().cells
        row_cells[0].text = str(user.username)
        row_cells[1].text = leave['start_date']
        row_cells[2].text = leave['end_date']
        row_cells[3].text = leave['reason']

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name='approved_leaves.docx', mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')

@staff_bp.route('/download-rejected-docx')
@login_required
def download_rejected_docx():
    if not current_user.is_staff:
        flash('Access denied')
        return redirect(url_for('leave.apply'))

    leaves = list(db.leaves.find({'status': 'Rejected'}))
    doc = Document()
    doc.add_heading('NEC College - Rejected Leave Applications', 0)

    table = doc.add_table(rows=1, cols=4)
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Student Name'
    hdr_cells[1].text = 'Start Date'
    hdr_cells[2].text = 'End Date'
    hdr_cells[3].text = 'Reason'

    for leave in leaves:
        user = User.get_by_id(leave['user_id'])
        row_cells = table.add_row().cells
        row_cells[0].text = str(user.username)
        row_cells[1].text = leave['start_date']
        row_cells[2].text = leave['end_date']
        row_cells[3].text = leave['reason']

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name='rejected_leaves.docx', mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')

@staff_bp.route('/download-summary-pdf')
@login_required
def download_summary_pdf():
    if not current_user.is_staff:
        flash('Access denied')
        return redirect(url_for('leave.apply'))

    leaves = list(db.leaves.find())
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, height - 50, "NEC College - Leave Summary Report")

    c.setFont("Helvetica", 12)
    y = height - 100
    c.drawString(50, y, "Student Name")
    c.drawString(150, y, "Start Date")
    c.drawString(250, y, "End Date")
    c.drawString(350, y, "Reason")
    c.drawString(450, y, "Status")
    y -= 20

    for leave in leaves:
        user = User.get_by_id(leave['user_id'])
        c.drawString(50, y, str(user.username))
        c.drawString(150, y, leave['start_date'])
        c.drawString(250, y, leave['end_date'])
        c.drawString(350, y, leave['reason'])
        c.drawString(450, y, leave['status'])
        y -= 20
        if y < 50:
            c.showPage()
            y = height - 50

    c.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name='leave_summary.pdf', mimetype='application/pdf')

@staff_bp.route('/download-summary-docx')
@login_required
def download_summary_docx():
    if not current_user.is_staff:
        flash('Access denied')
        return redirect(url_for('leave.apply'))

    leaves = list(db.leaves.find())
    doc = Document()
    doc.add_heading('NEC College - Leave Summary Report', 0)

    table = doc.add_table(rows=1, cols=5)
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Student Name'
    hdr_cells[1].text = 'Start Date'
    hdr_cells[2].text = 'End Date'
    hdr_cells[3].text = 'Reason'
    hdr_cells[4].text = 'Status'

    for leave in leaves:
        user = User.get_by_id(leave['user_id'])
        row_cells = table.add_row().cells
        row_cells[0].text = str(user.username)
        row_cells[1].text = leave['start_date']
        row_cells[2].text = leave['end_date']
        row_cells[3].text = leave['reason']
        row_cells[4].text = leave['status']

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name='leave_summary.docx', mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')

@staff_bp.route('/download-monthly-summary-pdf')
@login_required
def download_monthly_summary_pdf():
    if not current_user.is_staff:
        flash('Access denied')
        return redirect(url_for('leave.apply'))

    leaves = list(db.leaves.find())
    from collections import defaultdict
    monthly_data = defaultdict(list)

    for leave in leaves:
        start_date = leave['start_date']
        month_year = start_date.split('-')[1] + '-' + start_date.split('-')[0]  # MM-YYYY
        monthly_data[month_year].append(leave)

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    c.setFont("Helvetica-Bold", 16)
    c.drawString(150, height - 50, "NEC College - Monthly Leave Summary Report")

    y = height - 100
    for month, month_leaves in sorted(monthly_data.items()):
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y, f"Month: {month}")
        y -= 20

        c.setFont("Helvetica", 12)
        c.drawString(50, y, "Student Name")
        c.drawString(150, y, "Start Date")
        c.drawString(250, y, "End Date")
        c.drawString(350, y, "Reason")
        c.drawString(450, y, "Status")
        y -= 20

        for leave in month_leaves:
            user = User.get_by_id(leave['user_id'])
            c.drawString(50, y, str(user.username))
            c.drawString(150, y, leave['start_date'])
            c.drawString(250, y, leave['end_date'])
            c.drawString(350, y, leave['reason'])
            c.drawString(450, y, leave['status'])
            y -= 20
            if y < 50:
                c.showPage()
                y = height - 50

        y -= 20  

    c.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name='monthly_leave_summary.pdf', mimetype='application/pdf')

@staff_bp.route('/download-monthly-summary-docx')
@login_required
def download_monthly_summary_docx():
    if not current_user.is_staff:
        flash('Access denied')
        return redirect(url_for('leave.apply'))

    leaves = list(db.leaves.find())
    from collections import defaultdict
    monthly_data = defaultdict(list)

    for leave in leaves:
        start_date = leave['start_date']
        month_year = start_date.split('-')[1] + '-' + start_date.split('-')[0]  # MM-YYYY
        monthly_data[month_year].append(leave)

    doc = Document()
    doc.add_heading('NEC College - Monthly Leave Summary Report', 0)

    for month, month_leaves in sorted(monthly_data.items()):
        doc.add_heading(f'Month: {month}', level=1)

        table = doc.add_table(rows=1, cols=5)
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = 'Student Name'
        hdr_cells[1].text = 'Start Date'
        hdr_cells[2].text = 'End Date'
        hdr_cells[3].text = 'Reason'
        hdr_cells[4].text = 'Status'

        for leave in month_leaves:
            user = User.get_by_id(leave['user_id'])
            row_cells = table.add_row().cells
            row_cells[0].text = str(user.username)
            row_cells[1].text = leave['start_date']
            row_cells[2].text = leave['end_date']
            row_cells[3].text = leave['reason']
            row_cells[4].text = leave['status']

        doc.add_paragraph('')  

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name='monthly_leave_summary.docx', mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
