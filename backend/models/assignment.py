"""作业模型"""

import enum
from datetime import datetime

from .database import db


class AssignmentType(enum.Enum):
    """作业类型枚举"""
    VISION_SCOPE = 'vision_scope'           # 前景和范围文档
    USE_CASE = 'use_case'                   # 用例文档
    PROTOTYPE = 'prototype'                 # 原型设计及说明文档
    SRS = 'srs'                             # 需求规格说明书


ASSIGNMENT_TYPE_LABELS = {
    AssignmentType.VISION_SCOPE: '前景和范围文档',
    AssignmentType.USE_CASE: '用例文档',
    AssignmentType.PROTOTYPE: '原型设计及说明文档',
    AssignmentType.SRS: '需求规格说明书SRS',
}


class Assignment(db.Model):
    """作业表（教师发布的作业任务）"""
    __tablename__ = 'assignments'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    assignment_type = db.Column(db.Enum(AssignmentType), nullable=False)
    max_score = db.Column(db.Float, default=100.0, nullable=False)
    weight = db.Column(db.Float, default=25.0, nullable=False, comment='在总成绩中的权重%')
    due_date = db.Column(db.DateTime, nullable=False)
    allow_late_submission = db.Column(db.Boolean, default=False, nullable=False)
    late_penalty = db.Column(db.Float, default=10.0, comment='迟交扣分比例%')
    template_file = db.Column(db.String(500), nullable=True, comment='模板文件路径')
    status = db.Column(db.String(20), default='draft', nullable=False,
                       comment='draft/published/closed')
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    course = db.relationship('Course', back_populates='assignments')
    submissions = db.relationship('Submission', back_populates='assignment', lazy='dynamic')
    reviews = db.relationship('Review', back_populates='assignment', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'course_id': self.course_id,
            'assignment_type': self.assignment_type.value if self.assignment_type else None,
            'assignment_type_label': ASSIGNMENT_TYPE_LABELS.get(self.assignment_type, ''),
            'max_score': self.max_score,
            'weight': self.weight,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'allow_late_submission': self.allow_late_submission,
            'late_penalty': self.late_penalty,
            'template_file': self.template_file,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def to_brief(self):
        return {
            'id': self.id,
            'title': self.title,
            'assignment_type': self.assignment_type.value if self.assignment_type else None,
            'assignment_type_label': ASSIGNMENT_TYPE_LABELS.get(self.assignment_type, ''),
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'max_score': self.max_score,
            'status': self.status,
        }

    def __repr__(self):
        return f'<Assignment {self.title}>'
