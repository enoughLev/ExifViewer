
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms import StringField, TextAreaField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Length

class UploadImageForm(FlaskForm):
    # Форма загрузки изображения
    title = StringField('Название', validators=[
        DataRequired(message='Название обязательно'),
        Length(min=1, max=200, message='Название должно быть от 1 до 200 символов')
    ])
    description = TextAreaField('Описание', validators=[
        Length(max=1000, message='Описание не должно превышать 1000 символов')
    ])
    image = FileField('Изображение', validators=[
        FileRequired(message='Файл обязателен'),
        FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff'],
                   message='Допустимые форматы: JPG, PNG, GIF, BMP, TIFF')
    ])
    submit = SubmitField('Загрузить')

class EditImageForm(FlaskForm):
    # Форма редактирования изображения
    title = StringField('Название', validators=[
        DataRequired(message='Название обязательно'),
        Length(min=1, max=200, message='Название должно быть от 1 до 200 символов')
    ])
    description = TextAreaField('Описание', validators=[
        Length(max=1000, message='Описание не должно превышать 1000 символов')
    ])
    submit = SubmitField('Сохранить изменения')

class CommentForm(FlaskForm):
    # Форма комментария
    content = TextAreaField('Комментарий', validators=[
        DataRequired(message='Комментарий не может быть пустым'),
        Length(min=1, max=500, message='Комментарий должен быть от 1 до 500 символов')
    ])
    submit = SubmitField('Добавить комментарий')
