from .extensions import db
from .models import User, RefreshToken
from flask import request, jsonify
from flask_jwt_extended import create_access_token
from flask import Blueprint

import secrets
import hashlib
from datetime import datetime, timezone, timedelta

def create_refresh_token(user_id):
    raw_token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    refresh_token = RefreshToken(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=datetime.now(timezone.utc) + timedelta(days=7)
    )

    db.session.add(refresh_token)
    db.session.commit()
    return raw_token

auth_bp = Blueprint('auth',__name__, url_prefix='/api/auth')
@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json(silent=True) or {}
    if not data.get('email') or not data.get('password') :
        return jsonify({'error':'there is no data'}), 400 
    email = data.get('email').lower().strip()
    password = data.get('password')
    if not email or '@' not in email:
        return jsonify({'error':'Invalid email'}), 400
    if not password or len(password) < 8 :
        return jsonify({'error':'Invalid password'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already exists"}), 409

    new_user = User(email=email)
    new_user.set_password(password=password)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({
        "message" : "User created successfully",
        "user" : new_user.to_dict(),
    }), 201

@auth_bp.route('/login', methods=['POST'])

def login():
    data = request.get_json(silent=True) or {}
    if not data.get('email') or not data.get('password'):
        return jsonify({"error": "Email and password are required"}), 400
    
    email = data.get('email').lower().strip()
    password = data.get('password')
    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password=password):
        return jsonify({"error":"Invalid credentials"}), 401

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(user.id)
    return jsonify({
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user.to_dict()
    }), 200
    
@auth_bp.route('/refresh', methods=['POST'])
def refresh():
    data = request.get_json(silent=True) or {}
    raw_token = data.get("refresh_token")
    if not raw_token:
        return jsonify({'error':"Refresh token required"}), 400

    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    refresh_token = RefreshToken.query.filter_by(token_hash=token_hash).first()
    if not refresh_token or not refresh_token.is_valid():
        return jsonify({"error":"Invalid or expired refresh token"}), 401

    access_token = create_access_token(identity=str(refresh_token.user_id))
    return jsonify({"access_token": access_token}), 200
    
@auth_bp.route("/logout", methods=['POST'])
def logout():
    data = request.get_json(silent=True) or {}
    raw_token = data.get("refresh_token")
    if not raw_token:
        return jsonify({"error": "Refresh token required"}), 400
    
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    refresh_token = RefreshToken.query.filter_by(token_hash=token_hash).first()
    if not refresh_token:
        return jsonify({"error": "Invalid refresh token"}), 401
    
    if refresh_token.revoked_at :
        return jsonify({"message":"Registration successful — Already logged out"}), 200

    refresh_token.revoked_at = datetime.now(timezone.utc)
    db.session.commit()
    return jsonify({"message": "Logged out successfully"}), 200

    