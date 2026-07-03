"""评阅模型"""

from datetime import datetime

from .database import db


class Review(db.Model):
    """评阅表"""
    __tablename__ = 'reviews'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    submission_id = db.Column(db.Integer, db.ForeignKey('submissions.id'), nullable=False)
    assignment_id = db.Column(db.Integer, db.ForeignKey('assignments.id'), nullable=False)
    reviewer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    score = db.Column(db.Float, nullable=True, comment='评阅分数')
    content = db.Column(db.Text, nullable=True, comment='总体评语')
    is_completed = db.Column(db.Boolean, default=False, nullable=False)
    review_time = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    submission = db.relationship('Submission', back_populates='reviews')
    assignment = db.relationship('Assignment', back_populates='reviews')
    reviewer = db.relationship('User', back_populates='reviews')
    comments = db.relationship('ReviewComment', back_populates='review',
                               lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'submission_id': self.submission_id,
            'assignment_id': self.assignment_id,
            'reviewer_id': self.reviewer_id,
            'reviewer_name': self.reviewer.real_name if self.reviewer else None,
            'score': self.score,
            'content': self.content,
            'is_completed': self.is_completed,
            'review_time': self.review_time.isoformat() if self.review_time else None,
            'comments': [c.to_dict() for c in self.comments],
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f'<Review {self.id} by reviewer={self.reviewer_id}>'


class ReviewComment(db.Model):
    """评阅评论表（按维度/行进行评论）"""
    __tablename__ = 'review_comments'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    review_id = db.Column(db.Integer, db.ForeignKey('reviews.id'), nullable=False)
    dimension = db.Column(db.String(100), nullable=True, comment='评分维度')
    line_number = db.Column(db.Integer, nullable=True, comment='行号（文档内联评论）')
    content = db.Column(db.Text, nullable=False)
    score = db.Column(db.Float, nullable=True, comment='该维度分数')
    max_score = db.Column(db.Float, nullable=True, comment='该维度满分')
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # 关系
    review = db.relationship('Review', back_populates='comments')

    def to_dict(self):
        return {
            'id': self.id,
            'review_id': self.review_id,
            'dimension': self.dimension,
            'line_number': self.line_number,
            'content': self.content,
            'score': self.score,
            'max_score': self.max_score,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f'<ReviewComment {self.id}>'
