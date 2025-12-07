from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_restx import Api


db = SQLAlchemy()
jwt = JWTManager()
authorizations = {
    "Bearer": {
        "type": "apiKey",
        "in": "header",
        "name": "Authorization",
        "description": "Add: Bearer <your_token>"
    }
}
api = Api(title="Flask Task Manager", version="1.0",
          doc='/docs', authorizations=authorizations, description='Task Manager API')
