import os
import json
from datetime import datetime
from app import db

class Image(db.Model):
    __tablename__ = 'images'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    filename = db.Column(db.String(255), nullable=False)
    filepath = db.Column(db.String(500), nullable=False)
    thumbnail_path = db.Column(db.String(500))
    file_size = db.Column(db.Integer, nullable=False)
    width = db.Column(db.Integer)
    height = db.Column(db.Integer)
    format = db.Column(db.String(10))
    mime_type = db.Column(db.String(50))

    exif_data = db.Column(db.Text)
    all_metadata = db.Column(db.Text)
    camera_model = db.Column(db.String(100))
    camera_make = db.Column(db.String(100))
    lens_model = db.Column(db.String(100))
    focal_length = db.Column(db.Float)
    aperture = db.Column(db.Float)
    shutter_speed = db.Column(db.String(20))
    iso = db.Column(db.Integer)
    date_taken = db.Column(db.DateTime)

    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    comments = db.relationship('Comment', backref='image', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Image {self.title}>'

    @property
    def file_url(self):
        return f'/uploads/{self.filename}'

    @property
    def thumbnail_url(self):
        if self.thumbnail_path and os.path.exists(self.thumbnail_path):
            filename = os.path.basename(self.thumbnail_path)
            return f'/uploads/thumbnails/{filename}'
        return self.file_url

    def get_all_metadata_dict(self):
        metadata = {}

        if self.camera_make:
            metadata['Camera Make'] = self.camera_make
        if self.camera_model:
            metadata['Camera Model'] = self.camera_model
        if self.lens_model:
            metadata['Lens Model'] = self.lens_model
        if self.focal_length:
            metadata['Focal Length'] = f'{self.focal_length}mm'
        if self.aperture:
            metadata['Aperture'] = f'f/{self.aperture}'
        if self.shutter_speed:
            metadata['Shutter Speed'] = self.shutter_speed
        if self.iso:
            metadata['ISO'] = self.iso
        if self.date_taken:
            metadata['Date Taken'] = self.date_taken.strftime('%Y-%m-%d %H:%M:%S')
        if self.width and self.height:
            metadata['Dimensions'] = f'{self.width}x{self.height}'
        if self.format:
            metadata['Format'] = self.format
        if self.file_size:
            metadata['File Size'] = f'{self.file_size / 1024:.1f} KB'

        return metadata
