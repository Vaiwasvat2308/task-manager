from datetime import timedelta
from flask import request
from flask_restx import Namespace, Resource, fields
from ..utils.extentions import db
from ..utils.models import User
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token


api = Namespace('auth', description='Authentication')


register_model = api.model('Register', {
    'username': fields.String(required=True, description='Username'),
    'password': fields.String(
        required=True,
        description='Password (min 8 chars: 1 uppercase, 1 lowercase, 1 number, 1 special: @$!%*?&)'
    ),
    'is_admin': fields.Boolean(default=False, description='Admin status')
})


login_model = api.model('Login', {
    'username': fields.String(required=True),
    'password': fields.String(required=True)
})


def is_strong_password(password: str) -> bool:
    if len(password) < 8:
        return False
    if not any(c.isupper() for c in password):
        return False
    if not any(c.islower() for c in password):
        return False
    if not any(c.isdigit() for c in password):
        return False
    if not any(c in '@$!%*?&' for c in password):
        return False
    return True


@api.route('/register')
@api.doc(discription="User Registration Endpoint")
class Register(Resource):
    @api.expect(register_model)
    def post(self):
        data = request.json
        username = data.get('username')
        password = data.get('password')
        is_admin = data.get('is_admin', False)

        if not username or not password:
            return {'message': 'Username and password are required'}, 400

        if User.query.filter_by(username=username).first():
            return {'message': 'User already exists'}, 400

        if not is_strong_password(password):
            return {
                'message': 'Password must be at least 8 characters long and contain: '
                           'uppercase letter, lowercase letter, number, and special character (@$!%*?&)'
            }, 400

        hashed_password = generate_password_hash(password)
        new_user = User(username=username,
                        password_hash=hashed_password, is_admin=is_admin)
        db.session.add(new_user)
        db.session.commit()
        return {'message': 'User created'}, 201


@api.route('/login')
@api.doc(discription="User Login Endpoint")
class Login(Resource):
    @api.expect(login_model)
    def post(self):

        data = request.json
        user = User.query.filter_by(username=data['username']).first()
        if not user or not check_password_hash(user.password_hash, data['password']):
            return {'message': 'Invalid credentials'}, 401
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={
                "is_admin": user.is_admin
            },
            expires_delta=timedelta(hours=12))
        return {'access_token': access_token}
