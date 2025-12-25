from flask import render_template, flash, redirect, url_for, request, send_from_directory, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os

from app import db
from app.main import bp
from app.main.forms import UploadImageForm, EditImageForm, CommentForm
from app.models import Image, Comment, User

@bp.route('/')
def root():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    else:
        from app.auth.forms import LoginForm, RegistrationForm
        login_form = LoginForm()
        register_form = RegistrationForm()
        return render_template('home.html', title='ExifViewer', login_form=login_form, register_form=register_form)

@bp.route('/index')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    images = Image.query.order_by(Image.created_at.desc()).paginate(page=page, per_page=12, error_out=False)
    return render_template('index.html', title='Галерея', images=images)

@bp.route('/image/<int:id>')
@login_required
def image(id):
    image = Image.query.get_or_404(id)
    comments = image.comments.order_by(Comment.created_at.asc()).all()
    form = CommentForm()
    return render_template('image.html', title=image.title, image=image, comments=comments, form=form)

@bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    form = UploadImageForm()

    if form.validate_on_submit():
        file = form.image.data
        if file:
            filename = secure_filename(file.filename)
            if not allowed_file(filename):
                flash('Недопустимый тип файла.', 'error')
                return redirect(request.url)

            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            name, ext = os.path.splitext(filename)
            unique_filename = f"{name}_{timestamp}{ext}"

            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
            os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(filepath)

            from app.utils.image_utils import extract_metadata, create_thumbnail
            metadata, exif_data, all_metadata = extract_metadata(filepath)
            thumbnail_path = create_thumbnail(filepath, unique_filename)

            image = Image(
                title=form.title.data,
                description=form.description.data,
                filename=unique_filename,
                filepath=filepath,
                thumbnail_path=thumbnail_path,
                file_size=os.path.getsize(filepath),
                user_id=current_user.id
            )

            # Заполняем метаданные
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

            db.session.add(image)
            db.session.commit()

            flash('Изображение успешно загружено!', 'success')
            return redirect(url_for('main.image', id=image.id))

    return render_template('upload.html', title='Загрузить изображение', form=form)

@bp.route('/image/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_image(id):
    image = Image.query.get_or_404(id)

    if image.user_id != current_user.id and not current_user.is_admin:
        flash('У вас нет прав для редактирования этого изображения.', 'error')
        return redirect(url_for('main.image', id=id))

    form = EditImageForm()
    if form.validate_on_submit():
        image.title = form.title.data
        image.description = form.description.data
        db.session.commit()

        flash('Изображение обновлено.', 'success')
        return redirect(url_for('main.image', id=image.id))

    form.title.data = image.title
    form.description.data = image.description

    return render_template('edit_image.html', title='Редактировать изображение', form=form, image=image)

@bp.route('/image/<int:id>/delete', methods=['POST'])
@login_required
def delete_image(id):
    image = Image.query.get_or_404(id)

    if image.user_id != current_user.id and not current_user.is_admin:
        flash('У вас нет прав для удаления этого изображения.', 'error')
        return redirect(url_for('main.image', id=id))

    try:
        if os.path.exists(image.filepath):
            os.remove(image.filepath)
        if image.thumbnail_path and os.path.exists(image.thumbnail_path):
            os.remove(image.thumbnail_path)
    except OSError:
        pass

    db.session.delete(image)
    db.session.commit()

    flash('Изображение удалено.', 'success')
    return redirect(url_for('main.user', username=current_user.username))

@bp.route('/image/<int:id>/comment', methods=['POST'])
@login_required
def add_comment(id):
    image = Image.query.get_or_404(id)
    form = CommentForm()

    if form.validate_on_submit():
        comment = Comment(
            content=form.content.data,
            user_id=current_user.id,
            image_id=image.id
        )
        db.session.add(comment)
        db.session.commit()
        flash('Комментарий добавлен.', 'success')
    else:
        flash('Ошибка при добавлении комментария.', 'error')

    return redirect(url_for('main.image', id=image.id))

@bp.route('/comment/<int:id>/delete', methods=['POST'])
@login_required
def delete_comment(id):
    comment = Comment.query.get_or_404(id)

    if comment.user_id != current_user.id and not current_user.is_admin:
        flash('У вас нет прав для удаления этого комментария.', 'error')
        return redirect(url_for('main.image', id=comment.image_id))

    db.session.delete(comment)
    db.session.commit()

    flash('Комментарий удален.', 'success')
    return redirect(url_for('main.image', id=comment.image_id))

@bp.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)

@bp.route('/uploads/thumbnails/<filename>')
def uploaded_thumbnail(filename):
    thumbnail_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], 'thumbnails')
    return send_from_directory(thumbnail_dir, filename)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']
