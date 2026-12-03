from datetime import datetime
from src.extensions import db

class CV(db.Model):
    __tablename__ = "cv"

    cv_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.student_id"), unique=True)
    file_name = db.Column(db.String(255))
    file_path = db.Column(db.String(255))
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)

    student = db.relationship("StudentProfile", back_populates="cv")
    applications = db.relationship("Application", back_populates="cv")
