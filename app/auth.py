from flask import Blueprint, request, jsonify
from .models import User
from .extensions import db
from flask_jwt_extended import create_access_token

auth_bp = Blueprint('auth',__name__, url_prefix='/api/auth')
