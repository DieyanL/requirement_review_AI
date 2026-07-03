"""提交模型"""

import enum
from datetime import datetime

from .database import db


class SubmissionStatus(enum.Enum):
    """提交状态枚举"""
    DRAFT = 'draft'
    SUBMITTED = 'submitted'
    REVIEWING = 'reviewing'
    REVIEWED = 'reviewed'
    RETURNED = 'returned'


class Submission(db.Model):
    """提交表"""
    __tablename__ = 'submissions'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    assignment_id = db.Column(db.Integer, db.ForeignKey('assignments.id'), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=True, comment='提交说明/文本内容')
    status = db.Column(db.Enum(SubmissionStatus), default=SubmissionStatus.DRAFT, nullable=False)
    submit_time = db.Column(db.DateTime, nullable=True)
    is_late = db.Column(db.Boolean, default=False, nullable=False)
    version = db.Column(db.Integer, default=1, nullable=False, comment='提交版本号')
    total_score = db.Column(db.Float, nullable=True, comment='总得分')
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    assignment = db.relationship('Assignment', back_populates='submissions')
    project = db.relationship('Project', back_populates='submissions')
    student = db.relationship('User', back_populates='submissions')
    files = db.relationship('SubmissionFile', back_populates='submission',
                            lazy='dynamic', cascade='all, delete-orphan')
    reviews = db.relationship('Review', back_populates='submission', lazy='dynamic')
    ai_review_results = db.relationship(
        'AIReviewResult', back_populates='submission',
        lazy='dynamic', cascade='all, delete-orphan'
    )

    def to_dict(self):
        return {
            'id': self.id,
            'assignment_id': self.assignment_id,
            'project_id': self.project_id,
            'project_name': self.project.name if self.project else None,
            'student_id': self.student_id,
            'student_name': self.student.real_name if self.student else None,
            'title': self.title,
            'content': self.content,
            'status': self.status.value if self.status else None,
            'submit_time': self.submit_time.isoformat() if self.submit_time else None,
            'is_late': self.is_late,
            'version': self.version,
            'total_score': self.total_score,
            'files': [f.to_dict() for f in self.files],
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f'<Submission {self.id} by student={self.student_id}>'


class SubmissionFile(db.Model):
    """提交文件表"""
    __tablename__ = 'submission_files'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    submission_id = db.Column(db.Integer, db.ForeignKey('submissions.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.BigInteger, nullable=False)
    file_type = db.Column(db.String(50), nullable=True)
    upload_time = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # 关系
    submission = db.relationship('Submission', back_populates='files')

    def to_dict(self):
        return {
            'id': self.id,
            'submission_id': self.submission_id,
            'filename': self.filename,
            'original_filename': self.original_filename,
            'file_path': self.file_path,
            'file_size': self.file_size,
            'file_type': self.file_type,
            'upload_time': self.upload_time.isoformat() if self.upload_time else None,
        }

    def __repr__(self):
        return f'<SubmissionFile {self.original_filename}>'
