"""学期模型"""

from datetime import datetime

from .database import db


class Semester(db.Model):
    """学期表"""
    __tablename__ = 'semesters'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    academic_year = db.Column(db.String(20), nullable=False)
    term_order = db.Column(db.Integer, nullable=False, comment='1=上学期, 2=下学期, 3=暑期')
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    is_current = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    courses = db.relationship('Course', back_populates='semester', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'academic_year': self.academic_year,
            'term_order': self.term_order,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'is_current': self.is_current,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f'<Semester {self.name}>'
