from flask import request
from flask_restx import Namespace, Resource, fields
from ..utils.extentions import db, authorizations
from ..utils.models import Task
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from flask_restx import marshal

api = Namespace('tasks', description='Tasks', authorizations=authorizations)


task_model = api.model('Task', {
    'id': fields.Integer(readonly=True),
    'title': fields.String(required=True),
    'description': fields.String,
    'completed': fields.Boolean,
    'created_at': fields.DateTime(readonly=True),
    'updated_at': fields.DateTime(readonly=True),
})


pagination_model = api.model("PaginatedTasks", {
    "tasks": fields.List(fields.Nested(task_model)),
    "current_page": fields.Integer,
    "items_per_page": fields.Integer,
    "total_count": fields.Integer,
    "total_pages": fields.Integer
})


def get_identity_and_claims():
    identity = get_jwt_identity()
    claims = get_jwt()
    return identity, claims


@api.route('')
class TaskList(Resource):
    method_decorators = [jwt_required()]

    # GET ALL TASKS WITH PAGINATION AND FILTERING

    @api.marshal_list_with(pagination_model)
    @api.doc(
        summary="Fetch a paginated list of tasks with optional filtering by completion status.",
        description="Fetch a paginated list of tasks with optional filtering by completion status.",
        security="Bearer"
    )
    @api.doc(params={
        'page': 'Page number',
        'per_page': 'Items per page',
        'completed': 'Filter by completed: true/false'
    })
    @api.response(200, 'Success', [task_model])
    @api.response(400, 'Invalid parameters')
    @api.param('page', 'Page number')
    @api.param('per_page', 'Items per page')
    @api.param('completed', 'Filter: true/false')
    def get(self):

        identity, claims = get_identity_and_claims()
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        completed = request.args.get('completed')

        query = Task.query
        if completed is not None:
            if completed.lower() in ('true', '1'):
                query = query.filter_by(completed=True)
            elif completed.lower() in ('false', '0'):
                query = query.filter_by(completed=False)
            else:
                return {"message": "Invalid value for completed. Use true/false or 1/0."}, 400

        paginated_data = query.order_by(Task.created_at.asc()).paginate(
            page=page, per_page=per_page, error_out=False)

        # Non-admin users can only see their own tasks
        if not claims.get("is_admin", False):
            paginated_data.items = [
                task for task in paginated_data.items if task.user_id == int(identity)]

        return {
            "current_page": paginated_data.page,
            "items_per_page": paginated_data.per_page,
            "total_count": paginated_data.total,
            "total_pages": paginated_data.pages,
            "tasks": marshal(paginated_data.items, task_model)
        }, 200

    # CREATE A NEW TASK
    @api.expect(task_model)
    @api.doc(security='Bearer', description="Create a new task.")
    @api.marshal_with(task_model, code=201)
    def post(self):
        identity = get_jwt_identity()
        print("Identity:", identity)
        data = request.json
        task = Task(title=data['title'], description=data.get(
            'description'), completed=data.get('completed', False), user_id=identity)
        db.session.add(task)
        db.session.commit()
        return task, 201


@api.route('/<int:id>')
@api.doc(security='Bearer')
class TaskResource(Resource):
    method_decorators = [jwt_required()]

    # GET A TASK BY ID
    @api.response(200, 'Success', task_model)
    @api.response(404, 'Task not found')
    @api.doc(description="Get a task by its ID.")
    @api.marshal_with(task_model)
    def get(self, id):
        identity = get_jwt_identity()
        claims = get_jwt()
        if id is None:
            return {"message": "Task ID is required"}, 400
        task = Task.query.get(id)
        if not task:
            return {"message": f"Task with id {id} not found"}, 404
        is_admin = claims.get("is_admin", False)

        # Users can only access their own tasks unless they are admin
        if not is_admin and task.user_id != identity:
            return {'message': 'You do not have permission to view this task'}, 403
        return task

    # UPDATE A TASK BY ID
    @api.doc(security='Bearer', description="Update a task by its ID.")
    @api.expect(task_model)
    @api.marshal_with(task_model)
    def put(self, id):
        identity = get_jwt_identity()
        claims = get_jwt()
        is_admin = claims.get('is_admin', False)
        task = Task.query.get_or_404(id)

        # Users can only update their own tasks unless they are admin
        if not is_admin and task.user_id != int(identity):
            return {'message': 'You do not have permission to view this task'}, 403

        if not task:
            return {"message": f"Task with id {id} not found"}, 404

        data = request.json
        task.title = data.get('title', task.title)
        task.description = data.get('description', task.description)
        if 'completed' in data:
            task.completed = data['completed']

        db.session.commit()
        return task

    @api.doc(security='Bearer', description="Delete a task by its ID.")
    def delete(self, id):
        identity = get_jwt_identity()
        claims = get_jwt()
        is_admin = claims.get('is_admin', False)
        task = Task.query.get_or_404(id)

        # Users can only delete their own tasks unless they are admin
        if not is_admin and task.user_id != int(identity):
            return {'message': 'You do not have permission to update this task'}, 403
        if not task:
            return {"message": f"Task with id {id} not found"}, 404

        db.session.delete(task)
        db.session.commit()
        return {'message': 'Deleted'}, 200
