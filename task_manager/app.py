from flask import Flask
from .config.config import Config
from .utils.extentions import db, jwt, api
from .routes.auth import api as auth_ns
from .routes.tasks import api as tasks_ns


def create_app(config_class=Config):

    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)
    api.init_app(app)

    with app.app_context():
        # db.drop_all()
        db.create_all()
        print('Database initialized')

    # register namespaces
    api.add_namespace(auth_ns, path='/auth')
    api.add_namespace(tasks_ns, path='/tasks')

    @app.route('/')
    def index():
        return api.render_doc()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
