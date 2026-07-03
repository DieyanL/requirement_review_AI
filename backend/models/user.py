"""用户模型"""

import enum
from datetime import datetime

from .database import db


class UserRole(enum.Enum):
    """用户角色枚举"""
    STUDENT = 'student'
    TEACHER = 'teacher'
    ADMIN = 'admin'


class User(db.Model):
    """用户表"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    real_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    role = db.Column(db.Enum(UserRole), nullable=False, default=UserRole.STUDENT)
    student_id = db.Column(db.String(30), unique=True, nullable=True, index=True)
    teacher_id = db.Column(db.String(30), unique=True, nullable=True)
    avatar_url = db.Column(db.String(500), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    enrollments = db.relationship('CourseEnrollment', back_populates='student', lazy='dynamic')
    taught_courses = db.relationship('Course', back_populates='teacher', lazy='dynamic')
    submissions = db.relationship('Submission', back_populates='student', lazy='dynamic')
    reviews = db.relationship('Review', back_populates='reviewer', lazy='dynamic')
    group_memberships = db.relationship('GroupMember', back_populates='user', lazy='dynamic')
    leader_scores_given = db.relationship('GroupLeaderScore', foreign_keys='GroupLeaderScore.scorer_id', back_populates='scorer', lazy='dynamic')
    leader_scores_received = db.relationship('GroupLeaderScore', foreign_keys='GroupLeaderScore.target_id', back_populates='target', lazy='dynamic')
    peer_reviews_given = db.relationship('PeerReview', foreign_keys='PeerReview.reviewer_id', back_populates='reviewer', lazy='dynamic')
    peer_reviews_received = db.relationship('PeerReview', foreign_keys='PeerReview.target_id', back_populates='target', lazy='dynamic')
    teacher_scores_given = db.relationship('TeacherScore', back_populates='teacher', lazy='dynamic')
    notifications = db.relationship('Notification', foreign_keys='Notification.recipient_id', back_populates='recipient', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'real_name': self.real_name,
            'email': self.email,
            'phone': self.phone,
            'role': self.role.value if self.role else None,
            'student_id': self.student_id,
            'teacher_id': self.teacher_id,
            'avatar_url': self.avatar_url,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    def to_brief(self):
        return {
            'id': self.id,
            'username': self.username,
            'real_name': self.real_name,
            'role': self.role.value if self.role else None,
            'avatar_url': self.avatar_url,
        }

    def __repr__(self):
        return f'<User {self.username}>'
