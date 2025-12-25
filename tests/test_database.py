""" Тесты для операций с базой данных """

import pytest
from app import db
from app.models import Image, User


class TestDatabaseOperations:

    def test_create_user(self, app):
        """Тест создания пользователя"""
        with app.app_context():
            user = User(username='dbuser1', email='db1@example.com')
            user.set_password('testpass')

            db.session.add(user)
            db.session.commit()

            assert user.id is not None
            assert user.check_password('testpass')

            db.session.delete(user)
            db.session.commit()


    def test_create_and_read_image(self, app):
        """Тест создания и чтения изображения"""
        with app.app_context():
            # Создаем пользователя
            user = User(username='dbuser2', email='db2@example.com')
            user.set_password('testpass')
            db.session.add(user)
            db.session.commit()

            image = Image(
                title='Тестовое изображение',
                filename='test.jpg',
                filepath='/tmp/test.jpg',
                file_size=1024,
                width=800,
                height=600,
                user_id=user.id
            )

            db.session.add(image)
            db.session.commit()

            retrieved_image = Image.query.get(image.id)
            assert retrieved_image is not None
            assert retrieved_image.title == 'Тестовое изображение'

            db.session.delete(image)
            db.session.delete(user)
            db.session.commit()


    def test_update_and_delete_image(self, app):
        """Тест обновления и удаления изображения"""
        with app.app_context():
            # Создаем пользователя и фиксируем его
            user = User(username='dbuser3', email='db3@example.com')
            user.set_password('testpass')
            db.session.add(user)
            db.session.commit()

            image = Image(
                title='Старое название',
                filename='test.jpg',
                filepath='/tmp/test.jpg',
                file_size=1024,
                width=800,
                height=600,
                user_id=user.id
            )
            db.session.add(image)
            db.session.commit()

            image.title = 'Новое название'
            db.session.commit()

            updated_image = Image.query.get(image.id)
            assert updated_image.title == 'Новое название'

            db.session.delete(image)
            db.session.commit()

            deleted_image = Image.query.get(image.id)
            assert deleted_image is None

            db.session.delete(user)
            db.session.commit()
