from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from .models import Task
from .extensions import db, limiter

task_bp = Blueprint("tasks", __name__, url_prefix="/api")
@task_bp.route('/tasks', methods=["POST"])
@jwt_required()
@limiter.limit("20 per minute")
def create_task():
    """
    Create a new task.
    ---
    security:
      - Bearer: []
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - title
          properties:
            title:
              type: string
              example: "شراء الحليب"
            description:
              type: string
              example: "من السوبرماركت"
            completed:
              type: boolean
              example: false
    responses:
      201:
        description: Task created successfully
      400:
        description: Invalid input (missing title)
      401:
        description: Missing or invalid access token
      409:
        description: Task already exists
      429:
        description: Too many requests
    """

    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    if not data:
        return jsonify({"error":"there is no data"}), 400
    title = data.get("title", "").strip()
    description = data.get("description", "").strip()
    completed = bool(data.get("completed", False))

    if not title:
        return jsonify({"error":"you have to write a title for your task"}), 400
    
    old_task = Task.query.filter_by(
        title=title,
        description=description,
        completed=completed,
        user_id=user_id
    ).first()

    if old_task:
        return jsonify({"error": "this task is already registered"}), 409

    new_task = Task(title=title, description=description, completed=completed, user_id=user_id)
    db.session.add(new_task)
    db.session.commit()

    return jsonify({
        "message":"Task created successfully",
        "task": new_task.to_dict()
    }), 201


@task_bp.route('/tasks', methods=["GET"])
@jwt_required()
def get_tasks():
    """
    List all tasks for the current user.
    ---
    security:
      - Bearer: []
    responses:
      200:
        description: List of user's tasks with count
      401:
        description: Missing or invalid access token
    """


    user_id = int(get_jwt_identity())
    tasks = Task.query.filter_by(user_id=user_id).all()
    if not tasks :
        return jsonify({"tasks":[], "count": 0}), 200

    return jsonify({
        "tasks": [task.to_dict() for task in tasks],
        "count": len(tasks)
    }), 200

@task_bp.route('/tasks/<int:task_id>', methods=["GET"])
@jwt_required()
def get_task(task_id):
    """
    Get a single task by ID.
    ---
    security:
      - Bearer: []
    parameters:
      - name: task_id
        in: path
        required: true
        type: integer
        example: 1
    responses:
      200:
        description: Task details
      401:
        description: Missing or invalid access token
      404:
        description: Task not found or not owned by user
    """

    user_id = int(get_jwt_identity())
    task = Task.query.filter_by(id=task_id).first()
    if not task or task.user_id != user_id :
        return jsonify({"error": "Task not found"}), 404

    return jsonify({
        "task": task.to_dict()
    }), 200

@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    """
    Update a task by ID (partial update).
    ---
    security:
      - Bearer: []
    parameters:
      - name: task_id
        in: path
        required: true
        type: integer
        example: 1
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            title:
              type: string
              example: "عنوان جديد"
            description:
              type: string
              example: "وصف جديد"
            completed:
              type: boolean
              example: true
    responses:
      200:
        description: Task updated
      400:
        description: Title cannot be empty
      401:
        description: Missing or invalid access token
      404:
        description: Task not found or not owned by user
    """

    user_id = int(get_jwt_identity())
    task = Task.query.filter_by(id=task_id).first()

    if not task or task.user_id != user_id :
        return jsonify({"error": "Task not found"}), 404

    data = request.get_json(silent=True) or {}

    if "title" in data:
        title = data["title"].strip()
        if not title:
            return jsonify({"error": "Title cannot be empty"}), 400
        task.title = title

    if "description" in data:
        task.description = data["description"].strip()

    if "completed" in data:
        task.completed = bool(data["completed"])

    db.session.commit()
    return jsonify({
        "message": "Task updated",
        "task": task.to_dict()
    }), 200

@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    """
    Delete a task by ID.
    ---
    security:
      - Bearer: []
    parameters:
      - name: task_id
        in: path
        required: true
        type: integer
        example: 1
    responses:
      200:
        description: Task deleted
      401:
        description: Missing or invalid access token
      404:
        description: Task not found or not owned by user
    """

    user_id = int(get_jwt_identity())
    task = Task.query.filter_by(id=task_id).first()

    if not task or task.user_id != user_id :
        return jsonify({"error": "Task not found"}), 404

    task_to_dict = task.to_dict()
    db.session.delete(task)
    db.session.commit()
    return jsonify({
        "message":"Task deleted",
        "deleted_task": task_to_dict
    }), 200