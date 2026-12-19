
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect


# Shared database extension
db = SQLAlchemy()


# Shared CSRF protection extension
csrf = CSRFProtect()
