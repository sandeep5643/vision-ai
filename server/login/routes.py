from flask import Blueprint, request, jsonify, make_response
from database.db_manager import DatabaseManager
from login.auth_utils import hash_password, verify_password, create_token
from config import Config

login_bp = Blueprint("login_bp", __name__)

@login_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')

        if not username or not password:
            return jsonify({'success': False, 'message': 'Username and password required'}), 400

        db = DatabaseManager()
        connection = db.get_connection()
        if not connection:
            return jsonify({'success': False, 'message': 'DB connection failed'}), 500

        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s AND is_active=TRUE", (username,))
        user = cursor.fetchone()

        if user and verify_password(password, user['password_hash']):
            token = create_token(user['id'], user['username'])

            return jsonify({
                'success': True,
                'message': 'Login successful',
                'token': token,
                'user': {
                    'id': user['id'],
                    'username': user['username'],
                    'full_name': user['full_name'],
                    'email': user['email'],
                }
            })

        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@login_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        email = data.get('email', "")
        full_name = data.get('full_name', "")

        db = DatabaseManager()
        conn = db.get_connection()
        if not conn:
            return jsonify({'success': False, 'message': 'DB failed'}), 500

        cursor = conn.cursor()

        cursor.execute("SELECT id FROM users WHERE username=%s", (username,))
        if cursor.fetchone():
            return jsonify({'success': False, 'message': 'Username exists'}), 400

        hashed = hash_password(password).decode('utf-8')
        cursor.execute(
            "INSERT INTO users(username, password_hash, email, full_name) VALUES (%s, %s, %s, %s)",
            (username, hashed, email, full_name)
        )

        conn.commit()
        return jsonify({'success': True, 'message': 'Registered successfully'})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@login_bp.route('/logout', methods=['POST'])
def logout():
    return jsonify({'success': True, 'message': 'Logged out successfully'})
