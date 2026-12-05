
from src.app import app
from src.extensions import db
import src.models

with app.app_context():
    db.create_all()

    print("Database tables created successfully!")

    for table in db.metadata.sorted_tables:
        print(table.name)

