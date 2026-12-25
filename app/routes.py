from .extensions import db
from .models import User
from flask import request, jsonify
from flask_jwt_extended import create_access_token
from flask import Blueprint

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
    return jsonify({
        "access_token": access_token,
        "user": user.to_dict()
    }), 200
    

    