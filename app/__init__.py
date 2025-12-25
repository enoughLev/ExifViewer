import os
import secrets
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_cors import CORS
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()

def create_app(config_object=None):
    app = Flask(__name__)

    if config_object:
        app.config.from_object(config_object)
    else:
        app.config.from_object('app.config.Config')
        app.config['SECRET_KEY'] = secrets.token_hex(32)  # Новый ключ при каждом новом запуске


    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    CORS(app)
    csrf.init_app(app)

    login_manager.login_view = 'main.root'

    from app.api import bp as api_bp
    app.register_blueprint(api_bp, url_prefix='/api')

    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from app.main import bp as main_bp
    app.register_blueprint(main_bp)

    # Маршрут для Swagger
    @app.route('/api/docs')
    def swagger_ui():
        import os
        import json

        swagger_path = os.path.join(app.root_path, 'static', 'swagger.json')
        with open(swagger_path, 'r', encoding='utf-8') as f:
            swagger_data = json.load(f)

        swagger_data['host'] = 'localhost:5000'
        swagger_data['schemes'] = ['http']

        return render_template('swagger_ui.html', swagger_spec=json.dumps(swagger_data, ensure_ascii=False))

    @app.route('/swagger.json')
    def swagger_json():
        import os
        import json

        swagger_path = os.path.join(app.root_path, 'static', 'swagger.json')
        with open(swagger_path, 'r', encoding='utf-8') as f:
            swagger_data = json.load(f)

        # Обновим host и schemes для текущего окружения
        swagger_data['host'] = 'localhost:5000'
        swagger_data['schemes'] = ['http']

        response = json.dumps(swagger_data, ensure_ascii=False, indent=2)
        return response, 200, {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type, Authorization',
            'Cache-Control': 'no-cache'
        }

    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        return User.query.get(int(user_id))

    @login_manager.unauthorized_handler
    def unauthorized():
        """Обработчик неавторизованных запросов"""
        from flask import request, jsonify
        if request.path.startswith('/api/'):
            # Для API возвращаем JSON
            return jsonify({'error': 'Authentication required'}), 401
        else:
            # Для веб-интерфейса редирект
            from flask import redirect, url_for
            return redirect(url_for('main.root'))

    @app.shell_context_processor
    def make_shell_context():
        from app.models import User, Image, Comment
        return {'db': db, 'User': User, 'Image': Image, 'Comment': Comment}

    return app
