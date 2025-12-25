import os
from app import create_app

app = create_app()

if __name__ == '__main__':
    upload_folder = app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)
    os.makedirs(os.path.join(upload_folder, 'thumbnails'), exist_ok=True)

    app.run(host='0.0.0.0', port=8080, debug=app.config['DEBUG'])
