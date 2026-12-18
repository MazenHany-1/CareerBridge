
from src.extensions import db
from src.models.category import Category


DEFAULT_CATEGORIES = [
    ("Software Development", "Software engineering and programming opportunities"),
    ("Data Science & AI", "Data science, machine learning, and artificial intelligence"),
    ("Cybersecurity", "Information security and cybersecurity opportunities"),
    ("Business & Management", "Business administration and management opportunities"),
    ("Marketing", "Digital marketing, branding, and advertising opportunities"),
    ("Design", "UI/UX and graphic design opportunities"),
    ("Engineering", "Engineering and technical opportunities"),
    ("Finance & Accounting", "Finance, banking, and accounting opportunities"),
]


def seed_categories():
    added_count = 0

    for name, description in DEFAULT_CATEGORIES:
        category = Category.query.filter_by(
            category_name=name
        ).first()

        if category is None:
            db.session.add(
                Category(
                    category_name=name,
                    description=description
                )
            )
            added_count += 1

    db.session.commit()
    return added_count
