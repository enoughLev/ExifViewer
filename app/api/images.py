from flask import jsonify, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
from datetime import datetime

from app import db
from app.api import bp
from app.models import Image
from app.utils.image_utils import extract_metadata, create_thumbnail, validate_image_file


def image_to_dict(img):
    return {
        'id': img.id,
        'title': img.title,
        'description': img.description,
        'filename': img.filename,
        'file_url': img.file_url,
        'thumbnail_url': img.thumbnail_url,
        'file_size': img.file_size,
        'width': img.width,
        'height': img.height,
        'format': img.format,
        'camera_make': img.camera_make,
        'camera_model': img.camera_model,
        'created_at': img.created_at.isoformat() if img.created_at else None
    }


@bp.route('/images', methods=['GET'])
def get_images():
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)
    # public_only = request.args.get('public_only', 'true').lower() == 'true'
    user_id = request.args.get('user_id', type=int)

    query = Image.query

    # Фильтр по автору
    if user_id:
        query = query.filter_by(user_id=user_id)

    # Сортировка по дате создания (новые сначала)
    query = query.order_by(Image.created_at.desc())

    images = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'images': [image_to_dict(image) for image in images.items],
        'meta': {
            'page': images.page,
            'per_page': images.per_page,
            'total_pages': images.pages,
            'total_items': images.total,
            'has_next': images.has_next,
            'has_prev': images.has_prev
        }
    })


@bp.route('/images/<int:id>', methods=['GET'])
def get_image(id):
    image = Image.query.get_or_404(id)
    return jsonify(image_to_dict(image))


@bp.route('/images', methods=['POST'])
@login_required
def create_image():
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No image file selected'}), 400

    # Валидация файла
    filename = secure_filename(file.filename)
    if not filename or not allowed_file(filename):
        return jsonify({'error': 'Invalid file type'}), 400

    temp_path = os.path.join(current_app.config['UPLOAD_FOLDER'], f'temp_{filename}')
    os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)

    try:

        file.save(temp_path)

        # Проверка формата файла
        if not validate_image_file(temp_path):
            os.remove(temp_path)
            return jsonify({'error': 'Invalid image file'}), 400

        # Имя файла с его датой загрузки
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        name, ext = os.path.splitext(filename)
        unique_filename = f"{name}_{timestamp}{ext}"
        final_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)

        os.rename(temp_path, final_path)

        metadata, exif_data, all_metadata = extract_metadata(final_path)
        thumbnail_path = create_thumbnail(final_path, unique_filename)

        image = Image(
            title=request.form.get('title', filename),
            description=request.form.get('description', ''),
            filename=unique_filename,
            filepath=final_path,
            thumbnail_path=thumbnail_path,
            file_size=os.path.getsize(final_path),
            user_id=current_user.id
        )

        if metadata:
            image.width = metadata.get('width')
            image.height = metadata.get('height')
            image.format = metadata.get('format')
            image.mime_type = metadata.get('mime_type')
            image.camera_make = metadata.get('camera_make')
            image.camera_model = metadata.get('camera_model')
            image.lens_model = metadata.get('lens_model')
            image.focal_length = metadata.get('focal_length')
            image.aperture = metadata.get('aperture')
            image.shutter_speed = metadata.get('shutter_speed')
            image.iso = metadata.get('iso')
            image.date_taken = metadata.get('date_taken')
            image.set_exif_dict(exif_data)
            image.set_all_metadata_dict(all_metadata)

        db.session.add(image)
        db.session.commit()

        return jsonify(image_to_dict(image)), 201

    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return jsonify({'error': str(e)}), 500


@bp.route('/images/<int:id>', methods=['PUT'])
@login_required
def update_image(id):
    image = Image.query.get_or_404(id)

    if image.user_id != current_user.id and not current_user.is_admin:
        return jsonify({'error': 'Access denied'}), 403

    data = request.get_json() or {}

    if 'title' in data:
        image.title = data['title']
    if 'description' in data:
        image.description = data['description']

    db.session.commit()

    return jsonify(image_to_dict(image))


@bp.route('/images/<int:id>', methods=['DELETE'])
@login_required
def delete_image(id):
    image = Image.query.get_or_404(id)

    if image.user_id != current_user.id and not current_user.is_admin:
        return jsonify({'error': 'Access denied'}), 403

    try:
        if os.path.exists(image.filepath):
            os.remove(image.filepath)
        if image.thumbnail_path and os.path.exists(image.thumbnail_path):
            os.remove(image.thumbnail_path)
    except OSError:
        pass

    db.session.delete(image)
    db.session.commit()

    return jsonify({'message': 'Image deleted successfully'}), 200

    db.session.delete(image)
    db.session.commit()

    return jsonify({'message': 'Image deleted successfully'}), 200


@bp.route('/images/<int:id>/metadata', methods=['GET'])
def get_image_metadata(id):
    image = Image.query.get_or_404(id)

    return jsonify({
        'id': image.id,
        'filename': image.filename,
        'file_size': image.file_size,
        'width': image.width,
        'height': image.height,
        'format': image.format,
        'mime_type': image.mime_type,
        'camera_make': image.camera_make,
        'camera_model': image.camera_model,
        'lens_model': image.lens_model,
        'focal_length': image.focal_length,
        'aperture': image.aperture,
        'shutter_speed': image.shutter_speed,
        'iso': image.iso,
        'date_taken': image.date_taken.isoformat() if image.date_taken else None,
        'exif_data': image.get_exif_dict()
    })


def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']
