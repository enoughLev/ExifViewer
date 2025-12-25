""" Тесты для HTTP API запросов ExifViewer """

import os
import pytest
from app import db
from app.models import Image, Comment, User


class TestImagesAPI:

    def test_get_images_list(self, client):
        """Тест получения списка изображений"""
        response = client.get('/api/images')
        assert response.status_code == 200
        data = response.get_json()
        assert 'images' in data


    def test_get_nonexistent_image(self, client):
        """Тест получения несуществующего изображения"""
        response = client.get('/api/images/99999')
        assert response.status_code == 404


    def test_get_nonexistent_image(self, authenticated_client):
        """Тест получения несуществующего изображения"""
        response = authenticated_client.get('/api/images/99999')
        assert response.status_code == 404


    def test_upload_image_unauthorized(self, client):
        """Тест загрузки изображения без авторизации"""
        response = client.post('/upload')
        assert response.status_code == 302  # Редирект на логин


    def test_update_image_unauthorized(self, client):
        """Тест обновления изображения без авторизации"""
        response = client.put('/api/images/1')
        assert response.status_code == 401  # Неавторизован
        assert b'Authentication required' in response.data


    def test_delete_image_unauthorized(self, client):
        """Тест удаления изображения без авторизации"""
        response = client.delete('/api/images/1')
        assert response.status_code == 401  # Неавторизован
        assert b'Authentication required' in response.data


class TestCommentsAPI:

    def test_comments_unauthorized(self, client):
        """Тест доступа к комментариям без авторизации"""
        response = client.get('/api/images/1/comments')
        assert response.status_code in [401, 404]

        response = client.post('/api/images/1/comments')
        assert response.status_code == 401
        assert b'Authentication required' in response.data

        response = client.delete('/api/comments/1')
        assert response.status_code == 401
        assert b'Authentication required' in response.data


class TestAPIAuthentication:
    """Тесты для аутентификации в API"""


    def test_unauthorized_access(self, client):
        """Тест доступа к защищенным эндпоинтам без авторизации"""
        # Попытка загрузить изображение без авторизации
        response = client.post('/upload')
        assert response.status_code == 302


    def test_authorized_access(self, authenticated_client):
        """Тест доступа к API с авторизацией"""
        response = authenticated_client.get('/api/images')
        assert response.status_code == 200
