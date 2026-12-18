
from src.app import app
from src.seed.seed_categories import seed_categories

with app.app_context():
    added = seed_categories()
    print(f"Added {added} categories.")
