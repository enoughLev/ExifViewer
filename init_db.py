from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    print("Создание таблиц...")
    db.create_all()

    # Создание администратора если его нет
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            email='admin@example.com',
            is_admin=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Администратор создан: admin / admin123")

    print("База данных готова!")
