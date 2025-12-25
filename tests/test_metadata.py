"""Тесты для  извлечения метаданных изображений """

import pytest
from app.utils.image_utils import extract_metadata, validate_image_file


class TestMetadataExtraction:

    def test_extract_metadata_from_test_image(self, test_image_path, app):
        """Тест извлечения метаданных из тестового изображения"""
        with app.app_context():
            metadata, exif_data, full_metadata = extract_metadata(test_image_path)

            assert metadata is not None
            assert isinstance(metadata, dict)

            assert 'width' in metadata
            assert 'height' in metadata
            assert 'format' in metadata

            assert metadata['width'] > 0
            assert metadata['height'] > 0

    def test_validate_image_file_valid(self, test_image_path):
        """Тест валидации корректного файла изображения"""
        assert validate_image_file(test_image_path) == True

    def test_validate_image_file_invalid(self):
        """Тест валидации некорректного файла"""
        assert validate_image_file('/nonexistent/file.jpg') == False
        assert validate_image_file('/tmp/empty.txt') == False

    def test_metadata_contains_exif_data(self, test_image_path, app):
        """Тест, что метаданные содержат EXIF данные"""
        with app.app_context():
            metadata, exif_data, full_metadata = extract_metadata(test_image_path)

            assert exif_data is not None
            assert isinstance(exif_data, dict)

    def test_image_dimensions_correct(self, test_image_path, app):
        with app.app_context():
            metadata, exif_data, full_metadata = extract_metadata(test_image_path)

            width = metadata.get('width')
            height = metadata.get('height')

            assert isinstance(width, int)
            assert isinstance(height, int)
            assert width > 0
            assert height > 0
