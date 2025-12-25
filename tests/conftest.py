import pytest
import os
from app import create_app, db


@pytest.fixture(scope='session')
def app():
    from app.config import TestConfig
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture(scope='function')
def client(app):
    return app.test_client()


@pytest.fixture(scope='function')
def test_image_path():
    return os.path.join(os.path.dirname(__file__), 'test_img', 'test_image.jpeg')


@pytest.fixture(autouse=True)
def db_setup(app):
    """Очистка базы данных перед каждым тестом"""
    with app.app_context():
        db.session.remove()
        db.drop_all()
        db.create_all()


@pytest.fixture(scope='function')
def authenticated_client(client, app):
    with app.app_context():
        from app.models import User

        user = User(username='testuser', email='test@example.com')
        user.set_password('testpass')
        db.session.add(user)
        db.session.commit()

        client.post('/auth/login', data={
            'username': 'testuser',
            'password': 'testpass'
        }, follow_redirects=True)

        yield client
