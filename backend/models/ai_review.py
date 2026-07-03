"""AI智能评改数据模型"""

import enum
from datetime import datetime

from .database import db
from .assignment import AssignmentType


class AIReviewStatus(enum.Enum):
    """AI评阅状态枚举"""
    COMPLETED = 'completed'
    PENDING = 'pending'
    FAILED = 'failed'


class AIReviewConfig(db.Model):
    """AI评分配置 - 教师为作业类型配置的AI评分方案"""
    __tablename__ = 'ai_review_configs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(200), nullable=False, comment='方案名称')
    assignment_type = db.Column(db.Enum(AssignmentType), nullable=False, comment='关联作业类型')
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='创建教师')
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False, comment='关联课程')
    is_enabled = db.Column(db.Boolean, default=True, nullable=False, comment='是否启用')
    total_score = db.Column(db.Float, default=100.0, nullable=False, comment='总分默认100')
    description = db.Column(db.Text, nullable=True, comment='方案描述')
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    teacher = db.relationship('User', foreign_keys=[teacher_id])
    course = db.relationship('Course', foreign_keys=[course_id])
    rubric_items = db.relationship(
        'AIRubricItem', back_populates='config',
        lazy='dynamic', cascade='all, delete-orphan',
        order_by='AIRubricItem.sort_order'
    )
    review_results = db.relationship(
        'AIReviewResult', back_populates='config',
        lazy='dynamic', cascade='all, delete-orphan'
    )

    def to_dict(self, include_items=False):
        data = {
            'id': self.id,
            'name': self.name,
            'assignment_type': self.assignment_type.value if self.assignment_type else None,
            'teacher_id': self.teacher_id,
            'teacher_name': self.teacher.real_name if self.teacher else None,
            'course_id': self.course_id,
            'is_enabled': self.is_enabled,
            'total_score': self.total_score,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_items:
            data['rubric_items'] = [
                item.to_dict() for item in self.rubric_items.order_by(
                    AIRubricItem.sort_order
                ).all()
            ]
        return data

    def __repr__(self):
        return f'<AIReviewConfig {self.name}>'


class AIRubricItem(db.Model):
    """AI评分点 - 方案下的具体评分维度"""
    __tablename__ = 'ai_rubric_items'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    config_id = db.Column(db.Integer, db.ForeignKey('ai_review_configs.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False, comment='评分点名称')
    description = db.Column(db.Text, nullable=True, comment='评分标准描述')
    max_score = db.Column(db.Float, nullable=False, comment='该评分点满分')
    weight = db.Column(db.Float, nullable=False, comment='权重比例, 如25表示25%')
    keywords = db.Column(db.Text, nullable=True, comment='关键词JSON数组')
    regex_patterns = db.Column(db.Text, nullable=True, comment='正则匹配模式JSON数组')
    sort_order = db.Column(db.Integer, default=0, nullable=False, comment='排序')
    min_word_count = db.Column(db.Integer, default=0, nullable=False, comment='最低字数要求')
    check_structure = db.Column(db.Boolean, default=False, nullable=False, comment='是否检查文档结构')
    structure_keywords = db.Column(db.Text, nullable=True, comment='结构关键词JSON数组')
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    config = db.relationship('AIReviewConfig', back_populates='rubric_items')
    detail_scores = db.relationship(
        'AIReviewDetail', back_populates='rubric_item',
        lazy='dynamic', cascade='all, delete-orphan'
    )

    def to_dict(self):
        import json
        return {
            'id': self.id,
            'config_id': self.config_id,
            'name': self.name,
            'description': self.description,
            'max_score': self.max_score,
            'weight': self.weight,
            'keywords': json.loads(self.keywords) if self.keywords else [],
            'regex_patterns': json.loads(self.regex_patterns) if self.regex_patterns else [],
            'sort_order': self.sort_order,
            'min_word_count': self.min_word_count,
            'check_structure': self.check_structure,
            'structure_keywords': (
                json.loads(self.structure_keywords) if self.structure_keywords else []
            ),
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f'<AIRubricItem {self.name}>'


class AIReviewResult(db.Model):
    """AI评阅结果 - 对某次提交的AI自动评分"""
    __tablename__ = 'ai_review_results'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    submission_id = db.Column(db.Integer, db.ForeignKey('submissions.id'), nullable=False)
    config_id = db.Column(db.Integer, db.ForeignKey('ai_review_configs.id'), nullable=False)
    total_score = db.Column(db.Float, nullable=True, comment='AI评总分')
    status = db.Column(
        db.Enum(AIReviewStatus), default=AIReviewStatus.PENDING, nullable=False
    )
    ai_feedback = db.Column(db.Text, nullable=True, comment='AI生成的综合评语')
    reviewed_at = db.Column(db.DateTime, nullable=True, comment='评阅完成时间')
    is_adopted_by_teacher = db.Column(db.Boolean, default=False, nullable=False, comment='教师是否采纳')
    adopted_teacher_id = db.Column(
        db.Integer, db.ForeignKey('users.id'), nullable=True, comment='采纳教师ID'
    )
    adopted_at = db.Column(db.DateTime, nullable=True, comment='采纳时间')
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # 关系
    submission = db.relationship(
        'Submission', back_populates='ai_review_results',
        foreign_keys=[submission_id]
    )
    config = db.relationship('AIReviewConfig', back_populates='review_results')
    adopted_teacher = db.relationship('User', foreign_keys=[adopted_teacher_id])
    detail_scores = db.relationship(
        'AIReviewDetail', back_populates='result',
        lazy='dynamic', cascade='all, delete-orphan'
    )

    def to_dict(self, include_details=False):
        data = {
            'id': self.id,
            'submission_id': self.submission_id,
            'config_id': self.config_id,
            'config_name': self.config.name if self.config else None,
            'total_score': self.total_score,
            'status': self.status.value if self.status else None,
            'ai_feedback': self.ai_feedback,
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'is_adopted_by_teacher': self.is_adopted_by_teacher,
            'adopted_teacher_id': self.adopted_teacher_id,
            'adopted_at': self.adopted_at.isoformat() if self.adopted_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
        if include_details:
            data['detail_scores'] = [
                d.to_dict() for d in self.detail_scores.all()
            ]
        return data

    def __repr__(self):
        return f'<AIReviewResult submission={self.submission_id} score={self.total_score}>'


class AIReviewDetail(db.Model):
    """AI评分明细 - 每个评分点的得分"""
    __tablename__ = 'ai_review_details'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    result_id = db.Column(db.Integer, db.ForeignKey('ai_review_results.id'), nullable=False)
    rubric_item_id = db.Column(db.Integer, db.ForeignKey('ai_rubric_items.id'), nullable=False)
    score = db.Column(db.Float, nullable=False, comment='该评分点得分')
    max_score = db.Column(db.Float, nullable=False, comment='该评分点满分')
    weight = db.Column(db.Float, nullable=False, comment='权重')
    weighted_score = db.Column(db.Float, nullable=False, comment='加权得分')
    feedback = db.Column(db.Text, nullable=True, comment='该评分点的AI评语')
    matched_keywords = db.Column(db.Text, nullable=True, comment='匹配到的关键词JSON')
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # 关系
    result = db.relationship('AIReviewResult', back_populates='detail_scores')
    rubric_item = db.relationship('AIRubricItem', back_populates='detail_scores')

    def to_dict(self):
        import json
        return {
            'id': self.id,
            'result_id': self.result_id,
            'rubric_item_id': self.rubric_item_id,
            'rubric_item_name': self.rubric_item.name if self.rubric_item else None,
            'score': self.score,
            'max_score': self.max_score,
            'weight': self.weight,
            'weighted_score': self.weighted_score,
            'feedback': self.feedback,
            'matched_keywords': (
                json.loads(self.matched_keywords) if self.matched_keywords else []
            ),
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return (
            f'<AIReviewDetail result={self.result_id} '
            f'item={self.rubric_item_id} score={self.score}>'
        )
