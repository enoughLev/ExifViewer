""" Тесты для аутентификации и авторизации """

import os
import pytest
from app import db, create_app
from app.models import User


class TestAuthentication:


    def test_user_registration(self, client, app):
        """Тест регистрации нового пользователя"""
        with app.app_context():
            response = client.post('/auth/register', data={
                'username': 'newuser',
                'email': 'newuser@example.com',
                'password': 'testpass123',
                'password2': 'testpass123',
                'submit': 'Зарегистрироваться'
            })

            # Проверяем успешную регистрацию (редирект на логин)
            assert response.status_code == 302

            # Проверяем, что пользователь создан в базе данных
            user = User.query.filter_by(username='newuser').first()
            assert user is not None
            assert user.email == 'newuser@example.com'
            assert user.check_password('testpass123')

            # Очистка
            db.session.delete(user)
            db.session.commit()


    def test_user_login_success(self, client, app):
        with app.app_context():
            # Создаем тестового пользователя
            user = User(username='testuser', email='test@example.com')
            user.set_password('testpass')
            db.session.add(user)
            db.session.commit()

            response = client.post('/auth/login', data={
                'username': 'testuser',
                'password': 'testpass',
                'submit': 'Войти'
            })

            assert response.status_code == 302  # Редирект на главную

            db.session.delete(user)
            db.session.commit()


    def test_user_login_failure(self, client, app):
        """Тест неудачного входа пользователя"""
        with app.app_context():
            response = client.post('/auth/login', data={
                'username': 'nonexistent',
                'password': 'wrongpass',
                'submit': 'Войти'
            }, follow_redirects=True)

            assert response.status_code == 200
            assert 'Неверное имя пользователя или пароль' in response.get_data(
                as_text=True) or 'Войти' in response.get_data(as_text=True)


    def test_logout(self, client, app):
        """Тест выхода из системы"""
        with app.app_context():
            # Создаем и авторизуемся
            user = User(username='testuser', email='test@example.com')
            user.set_password('testpass')
            db.session.add(user)
            db.session.commit()

            client.post('/auth/login', data={
                'username': 'testuser',
                'password': 'testpass',
                'submit': 'Войти'
            })

            response = client.get('/auth/logout', follow_redirects=True)
            assert response.status_code == 200

            db.session.delete(user)
            db.session.commit()


    def test_protected_route_requires_auth(self, client, app):
        """Тест, что защищенные маршруты требуют аутентификации"""
        response = client.get('/index', follow_redirects=True)
        assert response.status_code == 200
        assert 'Войти' in response.get_data(as_text=True)


    def test_password_hashing(self, app):
        """Тест хэширования паролей"""
        with app.app_context():
            user = User(username='testuser', email='test@example.com')
            user.set_password('mypassword')

            assert user.password_hash != 'mypassword'
            assert user.check_password('mypassword')
            assert not user.check_password('wrongpassword')


    def test_duplicate_username_registration(self, client, app):
        with app.app_context():
            user = User(username='existinguser', email='existing@example.com')
            user.set_password('testpass')
            db.session.add(user)
            db.session.commit()

            response = client.post('/auth/register', data={
                'username': 'existinguser',
                'email': 'different@example.com',
                'password': 'testpass123',
                'password2': 'testpass123',
                'submit': 'Зарегистрироваться'
            }, follow_redirects=True)

            assert response.status_code == 200

            # Очистка
            db.session.delete(user)
            db.session.commit()


    def test_session_invalidation_on_restart(self, app):
        # Тестируем генерацию нового секретного ключа при каждом запуске
        first_app = create_app()
        first_secret = first_app.config['SECRET_KEY']

        second_app = create_app()
        second_secret = second_app.config['SECRET_KEY']

        assert first_secret != second_secret
        assert len(first_secret) == 64
        assert len(second_secret) == 64
