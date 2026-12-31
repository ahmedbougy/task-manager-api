from .extensions import db, limiter
from .models import User, RefreshToken
from flask import request, jsonify
from flask_jwt_extended import create_access_token
from flask import Blueprint

import secrets
import hashlib
from datetime import datetime, timezone, timedelta

def create_refresh_token(user_id, family_id=None):

    raw_token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    if family_id is None :
        family_id = secrets.token_urlsafe(16)

    refresh_token = RefreshToken(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        family_id=family_id
    )

    db.session.add(refresh_token)
    db.session.commit()
    return raw_token, refresh_token

auth_bp = Blueprint('auth',__name__, url_prefix='/api/auth')
@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user.
    ---
    tags:
      - Auth
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - email
            - password
          properties:
            email:
              type: string
              example: "test@example.com"
            password:
              type: string
              example: "secret123"
    responses:
      201:
        description: User created successfully
      400:
        description: Invalid input (missing/invalid email or password)
      409:
        description: Email already exists
      429:
        description: Too many requests
    """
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
@limiter.limit("5 per minute")
def login():
    """
    Login and get access + refresh tokens.
    ---
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            email:
              type: string
              example: "test@example.com"
            password:
              type: string
              example: "secret123"
    responses:
      200:
        description: Login successful (returns access_token, refresh_token, user)
      400:
        description: Missing email or password
      401:
        description: Invalid credentials
    """

    data = request.get_json(silent=True) or {}
    if not data.get('email') or not data.get('password'):
        return jsonify({"error": "Email and password are required"}), 400
    
    email = data.get('email').lower().strip()
    password = data.get('password')
    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password=password):
        return jsonify({"error":"Invalid credentials"}), 401

    access_token = create_access_token(identity=str(user.id))

    raw_refresh, _ = create_refresh_token(user_id=user.id)
    return jsonify({
        "access_token": access_token,
        "refresh_token": raw_refresh,
        "user": user.to_dict()
    }), 200
    
@auth_bp.route('/refresh', methods=['POST'])
@limiter.limit("20 per minute")
def refresh():
    """
    Refresh access token using a refresh token.
    ---
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            refresh_token:
              type: string
              example: "your_refresh_token_here"
    responses:
      200:
        description: New access_token + refresh_token (rotation)
      400:
        description: Refresh token required
      401:
        description: Invalid, expired, or reuse detected
    """

    data = request.get_json(silent=True) or {}
    raw_token = data.get("refresh_token")
    if not raw_token:
        return jsonify({'error':"Refresh token required"}), 400

    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    refresh_token = RefreshToken.query.filter_by(token_hash=token_hash).first()
    if not refresh_token:
        return jsonify({"error":"Invalid or expired refresh token"}), 401
    if refresh_token.revoked_at is not None:
        RefreshToken.query.filter_by(family_id=refresh_token.family_id).update(
            {"revoked_at": datetime.now(timezone.utc)}
        )
        db.session.commit()
        return jsonify({"error": "Refresh token reuse detected"}), 401

    if not refresh_token.is_valid():
        return jsonify({"error":"Invalid or expired refresh token"}), 401
    
    # ✅ 3. إبطال القديم + إنشاء جديد (نفس العائلة)
    refresh_token.revoked_at = datetime.now(timezone.utc)

    new_raw, new_refresh = create_refresh_token(refresh_token.user_id, refresh_token.family_id)
    refresh_token.replaced_by_id = new_refresh.id 
    db.session.commit()

    access_token = create_access_token(identity=str(refresh_token.user_id))
    return jsonify({
        "access_token": access_token,
        "refresh_token": new_raw
        }), 200
    
@auth_bp.route("/logout", methods=['POST'])
def logout():
    """
    Logout — revoke a refresh token.
    ---
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            refresh_token:
              type: string
              example: "your_refresh_token_here"
    responses:
      200:
        description: Logged out successfully
      400:
        description: Refresh token required
      401:
        description: Invalid refresh token
    """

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

    