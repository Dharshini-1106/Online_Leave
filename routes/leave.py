from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from flask_mail import Message
from models import Leave
from datetime import datetime

leave_bp = Blueprint('leave', __name__)


@leave_bp.route('/user-dashboard')
@login_required
def user_dashboard():
    leaves = Leave.get_by_user(current_user.get_id())
    return render_template('user_dashboard.html', leaves=leaves)


@leave_bp.route('/apply', methods=['GET', 'POST'])
@login_required
def apply():
    if current_user.is_admin or current_user.is_staff:
        flash('Admins and staff cannot apply for leave')
        if current_user.is_admin:
            return redirect(url_for('admin.admin_dashboard'))
        else:
            return redirect(url_for('staff.staff_dashboard'))

    if request.method == 'POST':
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        reason = request.form.get('reason')

        leave = Leave(current_user.get_id(), start_date, end_date, reason)
        leave.save()

        # Sending email is optional; don't fail the request if SMTP is misconfigured.
        try:
            msg = Message(
                'Leave Application Submitted',
                sender=current_app.config.get('MAIL_USERNAME'),
                recipients=[current_user.email],
            )
            msg.body = (
                f'Dear {current_user.username},\n\n'
                f'Your leave application from {start_date} to {end_date} for the reason: {reason} '
                f'has been submitted successfully.\n\n'
                f'Regards,\nLeave Management System\nNEC College'
            )
            current_app.mail.send(msg)
        except Exception as e:
            # Keep UI working even when Gmail credentials/app password are wrong.
            flash(f'Leave Applied Successfully! (Email not sent: {e.__class__.__name__})')
        else:
            flash('Leave Applied Successfully!')

        return redirect(url_for('leave.user_dashboard'))

    return render_template('apply_leave.html')

