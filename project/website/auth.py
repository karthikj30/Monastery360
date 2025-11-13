from flask import Blueprint, Flask, render_template, request, flash, redirect, url_for, session, jsonify
from .models import User, Guide, Monastery360Coins, Transaction
from werkzeug.security import generate_password_hash, check_password_hash
from . import db
from flask_login import login_user, login_required, logout_user, current_user
from .email_utils import send_verification_email
from .email_utils import send_verification_email_debug
import logging

logger = logging.getLogger('email_utils')


auth = Blueprint('auth', __name__)


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        # Special case for admin user
        if email == 'itihaasdairy@gmail.com' and password == '12345678':
            # Create or get admin user
            admin_user = User.query.filter_by(email=email).first()
            if not admin_user:
                admin_user = User(
                    email=email,
                    first_name='itihaas',
                    password=generate_password_hash(password),
                    is_verified=True
                )
                db.session.add(admin_user)
                db.session.commit()
            
            login_user(admin_user, remember=True)
            flash('Logged in successfully!', category='success')
            return redirect(url_for('views.admin_dashboard'))

        # Regular user login
        user = User.query.filter_by(email=email).first()
        if user:
            if check_password_hash(user.password, password):
                if not user.is_verified:
                    flash('Please verify your email first.', category='error')
                    return redirect(url_for('auth.verify_email'))
                flash('Logged in successfully!', category='success')
                login_user(user, remember=True)
                return redirect(url_for('views.home'))
            else:
                flash('Incorrect password, try again.', category='error')
        else:
            flash('Email does not exist.', category='error')

    return render_template("login.html", user=current_user)


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth.route('/login/google')
def login_google():
    from flask import current_app
    if not hasattr(current_app, 'oauth') or current_app.oauth is None:
        flash('Google OAuth not configured.', 'error')
        return redirect(url_for('auth.login'))
    redirect_uri = url_for('auth.login_google_callback', _external=True)
    return current_app.oauth.google.authorize_redirect(redirect_uri)

@auth.route('/login/google/callback')
def login_google_callback():
    from flask import current_app
    if not hasattr(current_app, 'oauth') or current_app.oauth is None:
        flash('Google OAuth not configured.', 'error')
        return redirect(url_for('auth.login'))
    token = current_app.oauth.google.authorize_access_token()
    userinfo = current_app.oauth.google.userinfo()
    email = userinfo.get('email')
    name = userinfo.get('given_name') or userinfo.get('name') or 'User'
    if not email:
        flash('Google account email unavailable.', 'error')
        return redirect(url_for('auth.login'))
    user = User.query.filter_by(email=email).first()
    if not user:
        # Create verified user (Google validated email)
        user = User(email=email, first_name=name, password=generate_password_hash(os.urandom(16).hex()), is_verified=True)
        db.session.add(user)
        db.session.commit()
    login_user(user, remember=True)
    flash('Logged in with Google.', 'success')
    return redirect(url_for('views.home'))

@auth.route('/oauth-diagnostics')
def oauth_diagnostics():
    """Returns basic OAuth configuration details (no secrets)."""
    from flask import current_app
    try:
        redirect_uri = url_for('auth.login_google_callback', _external=True)
        has_oauth = hasattr(current_app, 'oauth') and current_app.oauth is not None
        client_id = os.environ.get('GOOGLE_OAUTH_CLIENT_ID')
        return jsonify({
            'success': True,
            'has_oauth': has_oauth,
            'client_id_present': bool(client_id),
            'client_id_snippet': (client_id[:12] + '...') if client_id else None,
            'computed_redirect_uri': redirect_uri,
            'tip': 'Ensure this exact redirect URI is added in Google Cloud Console > OAuth client > Authorized redirect URIs.'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@auth.route('/sign-up', methods=['GET', 'POST'])
def sign_up():
    if request.method == 'POST':
        email = request.form.get('email')
        first_name = request.form.get('firstName')
        password1 = request.form.get('password1')
        password2 = request.form.get('password2')

        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already exists.', category='error')
        elif len(email) < 4:
            flash('Email must be greater than 3 characters.', category='error')
        elif len(first_name) < 2:
            flash('First name must be greater than 1 character.', category='error')
        elif password1 != password2:
            flash('Passwords don\'t match.', category='error')
        elif len(password1) < 7:
            flash('Password must be at least 7 characters.', category='error')
        else:
            new_user = User(
                email=email,
                first_name=first_name,
                password=generate_password_hash(password1),
                is_verified=False
            )
            db.session.add(new_user)
            db.session.commit()
            
            # Generate and send verification code
            verification_code = new_user.generate_verification_code()
            db.session.commit()
            
            # Try to send verification email
            email_sent = send_verification_email(email, verification_code)
            
            # Always store the verification code in session as backup
            session['email_for_verification'] = email
            session['verification_code'] = verification_code
            
            if email_sent:
                flash('Please check your email for verification code.', category='success')
            else:
                flash('Email service temporarily unavailable. Please check the debug page for your verification code.', category='warning')
            
            return redirect(url_for('auth.verify_email'))

    return render_template("sign_up.html", user=current_user)


@auth.route('/verify-email', methods=['GET', 'POST'])
def verify_email():
    if 'email_for_verification' not in session:
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        verification_code = request.form.get('verification_code')
        user = User.query.filter_by(email=session['email_for_verification']).first()
        
        if not user:
            flash('User not found.', category='error')
            return redirect(url_for('auth.login'))
        
        # Check verification code from database or session backup
        if user.verify_code(verification_code) or (session.get('verification_code') and session.get('verification_code') == verification_code):
            db.session.commit()
            session.pop('email_for_verification', None)
            session.pop('verification_code', None)
            flash('Email verified successfully!', category='success')
            login_user(user, remember=True)
            return redirect(url_for('views.home'))
        else:
            flash('Invalid or expired verification code.', category='error')
    
    return render_template('verify_email.html', user=current_user)


@auth.route('/resend-verification')
def resend_verification():
    if 'email_for_verification' not in session:
        return redirect(url_for('auth.login'))
    
    user = User.query.filter_by(email=session['email_for_verification']).first()
    if not user:
        flash('User not found.', category='error')
        return redirect(url_for('auth.login'))
    
    verification_code = user.generate_verification_code()
    db.session.commit()
    
    if send_verification_email(user.email, verification_code):
        flash('Verification code resent. Please check your email.', category='success')
    else:
        flash('Error sending verification email. Please try again.', category='error')
    
    return redirect(url_for('auth.verify_email'))


@auth.route('/guide-signup', methods=['GET', 'POST'])
def guide_signup():
    if request.method == 'POST':
        email = request.form.get('email')
        first_name = request.form.get('firstName')
        password1 = request.form.get('password1')
        password2 = request.form.get('password2')
        phone = request.form.get('phone')

        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already exists.', category='error')
        elif len(email) < 4:
            flash('Email must be greater than 3 characters.', category='error')
        elif len(first_name) < 2:
            flash('First name must be greater than 1 character.', category='error')
        elif password1 != password2:
            flash('Passwords don\'t match.', category='error')
        elif len(password1) < 7:
            flash('Password must be at least 7 characters.', category='error')
        else:
            try:
                # Create new user with is_guide=True and is_verified=False
                new_user = User(
                    email=email,
                    first_name=first_name,
                    password=generate_password_hash(password1),
                    is_guide=True,
                    is_verified=False
                )
                db.session.add(new_user)
                db.session.flush()

                # Create guide profile with basic info
                guide = Guide(
                    user_id=new_user.id,
                    name=first_name,
                    phone=phone
                )
                db.session.add(guide)
                
                # Generate and send verification code
                verification_code = new_user.generate_verification_code()
                db.session.commit()
                
                if send_verification_email(email, verification_code):
                    session['email_for_verification'] = email
                    flash('Please check your email for verification code.', category='success')
                    return redirect(url_for('auth.verify_email'))
                else:
                    flash('Error sending verification email. Please try again.', category='error')
                    db.session.delete(new_user)
                    db.session.commit()

            except Exception as e:
                db.session.rollback()
                flash('An error occurred while creating your account.', category='error')
                print(e)

    return render_template("guide_signup.html", user=current_user)


@auth.route('/test-email')
def test_email():
    """Test email functionality - for debugging purposes"""
    try:
        from .email_utils import send_verification_email
        test_code = "123456"
        test_email = "karthikjanardhan5@student.sfit.ac.in"  # Use the actual email from logs
        
        logger.info(f'Testing email sending to {test_email}')
        if send_verification_email(test_email, test_code):
            return jsonify({'success': True, 'message': 'Test email sent successfully'})
        else:
            return jsonify({'success': False, 'message': 'Failed to send test email'})
    except Exception as e:
        logger.error(f'Test email error: {str(e)}')
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@auth.route('/email-test-verbose')
def email_test_verbose():
    """Run verbose provider attempts and return structured diagnostics."""
    try:
        target = request.args.get('email', 'test@example.com')
        code = request.args.get('code', '123456')
        result = send_verification_email_debug(target, code)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@auth.route('/check-email-config')
def check_email_config():
    """Check email configuration - for debugging purposes"""
    try:
        from flask import current_app
        
        config_status = {
            'MAIL_SERVER': current_app.config.get('MAIL_SERVER'),
            'MAIL_PORT': current_app.config.get('MAIL_PORT'),
            'MAIL_USE_SSL': current_app.config.get('MAIL_USE_SSL'),
            'MAIL_USE_TLS': current_app.config.get('MAIL_USE_TLS'),
            'MAIL_USERNAME': current_app.config.get('MAIL_USERNAME'),
            'MAIL_DEFAULT_SENDER': current_app.config.get('MAIL_DEFAULT_SENDER'),
            'EMAIL_USER_ENV': current_app.config.get('EMAIL_USER'),
            'EMAIL_PASSWORD_ENV': 'Set' if current_app.config.get('EMAIL_PASSWORD') else 'Not Set'
        }
        
        return jsonify({
            'success': True, 
            'config': config_status,
            'message': 'Email configuration retrieved'
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@auth.route('/email-diagnostics')
def email_diagnostics():
    """Deep diagnostics: environment, connectivity, provider readiness."""
    import os, socket, ssl, time
    from flask import current_app
    diagnostics = {}
    host = current_app.config.get('MAIL_SERVER', 'smtp.gmail.com')
    port = current_app.config.get('MAIL_PORT', 587)
    start = time.time()
    # Check DNS resolution
    try:
        dns_ip = socket.gethostbyname(host)
        diagnostics['dns_resolution'] = {'status': 'ok', 'ip': dns_ip}
    except Exception as e:
        diagnostics['dns_resolution'] = {'status': 'error', 'error': str(e)}
    # Check TCP connectivity
    try:
        s = socket.create_connection((host, port), timeout=5)
        diagnostics['tcp_connect'] = {'status': 'ok', 'peer': s.getpeername()}
        if current_app.config.get('MAIL_USE_TLS'):
            context = ssl.create_default_context()
            with context.wrap_socket(s, server_hostname=host) as tls_sock:
                diagnostics['starttls'] = {'status': 'ok', 'cipher': tls_sock.cipher()}
        else:
            s.close()
    except Exception as e:
        diagnostics['tcp_connect'] = {'status': 'error', 'error': str(e)}
    # Env vars
    email_user = os.environ.get('EMAIL_USER')
    email_password = os.environ.get('EMAIL_PASSWORD')
    sendgrid_key = os.environ.get('SENDGRID_API_KEY')
    diagnostics['env'] = {
        'EMAIL_USER': 'set' if email_user else 'missing',
        'EMAIL_PASSWORD': 'set' if email_password else 'missing',
        'EMAIL_PASSWORD_length': len(email_password.replace(' ', '')) if email_password else 0,
        'SENDGRID_API_KEY': 'set' if sendgrid_key else 'missing'
    }
    diagnostics['config'] = {
        'MAIL_SERVER': host,
        'MAIL_PORT': port,
        'MAIL_USE_TLS': current_app.config.get('MAIL_USE_TLS'),
        'MAIL_USE_SSL': current_app.config.get('MAIL_USE_SSL'),
        'MAIL_DEFAULT_SENDER': current_app.config.get('MAIL_DEFAULT_SENDER')
    }
    diagnostics['duration_ms'] = int((time.time() - start) * 1000)
    return jsonify({'success': True, 'diagnostics': diagnostics})

@auth.route('/debug-otp')
def debug_otp():
    """Debug endpoint to show current OTP codes"""
    try:
        from flask import session
        from .models import User
        
        # Get current verification codes from database
        pending_users = User.query.filter_by(is_verified=False).all()
        
        otp_codes = []
        for user in pending_users:
            if user.verification_code and user.verification_code_timestamp:
                from datetime import datetime, timedelta
                # Check if code is still valid (within 10 minutes)
                if datetime.now() - user.verification_code_timestamp <= timedelta(minutes=10):
                    otp_codes.append({
                        'email': user.email,
                        'code': user.verification_code,
                        'timestamp': user.verification_code_timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                        'expires_in': f"{10 - int((datetime.now() - user.verification_code_timestamp).total_seconds() / 60)} minutes"
                    })
        
        return jsonify({
            'success': True,
            'otp_codes': otp_codes,
            'message': f'Found {len(otp_codes)} active OTP codes'
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@auth.route('/debug-otp-page')
def debug_otp_page():
    """Debug page to show current OTP codes in a user-friendly format"""
    return render_template('debug_otp.html')

@auth.route('/update-coins', methods=['POST'])
@login_required
def update_coins():
    try:
        data = request.get_json()
        reward_coins = data.get('reward_coins', 0)
        used_coins = data.get('used_coins', 0)
        transaction_id = data.get('transaction_id')

        # Get or create Monastery360Coins record for the user
        monastery360_coins = Monastery360Coins.query.filter_by(user_id=current_user.id).first()
        if not monastery360_coins:
            monastery360_coins = Monastery360Coins(user_id=current_user.id, coins=0)
            db.session.add(monastery360_coins)

        # Update coins balance
        current_balance = monastery360_coins.coins
        new_balance = current_balance + reward_coins - used_coins
        monastery360_coins.coins = new_balance

        # Create transaction record
        transaction = Transaction(
            user_id=current_user.id,
            amount=reward_coins,
            transaction_type='reward' if reward_coins > 0 else 'payment',
            transaction_id=transaction_id
        )
        db.session.add(transaction)

        # Commit changes
        db.session.commit()

        return jsonify({
            'success': True,
            'new_balance': new_balance
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

