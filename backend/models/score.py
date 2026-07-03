"""评分模型 - 三级评分体系"""

import enum
from datetime import datetime

from .database import db


class ScoreType(enum.Enum):
    """评分类型枚举"""
    GROUP_LEADER = 'group_leader'   # 组长评分 30%
    PEER_REVIEW = 'peer_review'     # 组员互评 20%
    TEACHER = 'teacher'             # 教师评分 50%


# 评分权重配置
SCORE_WEIGHTS = {
    ScoreType.GROUP_LEADER: 0.30,
    ScoreType.PEER_REVIEW: 0.20,
    ScoreType.TEACHER: 0.50,
}


class Score(db.Model):
    """评分维度定义表（评分标准）"""
    __tablename__ = 'score_dimensions'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    max_score = db.Column(db.Float, default=100.0, nullable=False)
    score_type = db.Column(db.Enum(ScoreType), nullable=False)
    weight = db.Column(db.Float, default=1.0, nullable=False, comment='该维度权重')
    sort_order = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'max_score': self.max_score,
            'score_type': self.score_type.value if self.score_type else None,
            'weight': self.weight,
            'sort_order': self.sort_order,
            'is_active': self.is_active,
        }

    def __repr__(self):
        return f'<Score {self.name}>'


class GroupLeaderScore(db.Model):
    """组长评分表"""
    __tablename__ = 'group_leader_scores'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.id'), nullable=False)
    scorer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='组长ID')
    target_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='被评分组员ID')
    submission_id = db.Column(db.Integer, db.ForeignKey('submissions.id'), nullable=True)
    dimension_id = db.Column(db.Integer, db.ForeignKey('score_dimensions.id'), nullable=True)
    score = db.Column(db.Float, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    scorer = db.relationship('User', foreign_keys=[scorer_id], back_populates='leader_scores_given')
    target = db.relationship('User', foreign_keys=[target_id], back_populates='leader_scores_received')

    def to_dict(self):
        return {
            'id': self.id,
            'group_id': self.group_id,
            'scorer_id': self.scorer_id,
            'scorer_name': self.scorer.real_name if self.scorer else None,
            'target_id': self.target_id,
            'target_name': self.target.real_name if self.target else None,
            'submission_id': self.submission_id,
            'dimension_id': self.dimension_id,
            'score': self.score,
            'comment': self.comment,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f'<GroupLeaderScore group={self.group_id} target={self.target_id}>'


class PeerReview(db.Model):
    """组员互评表"""
    __tablename__ = 'peer_reviews'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.id'), nullable=False)
    reviewer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='评分人')
    target_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='被评分人')
    submission_id = db.Column(db.Integer, db.ForeignKey('submissions.id'), nullable=True)
    dimension_id = db.Column(db.Integer, db.ForeignKey('score_dimensions.id'), nullable=True)
    score = db.Column(db.Float, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    is_anonymous = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    reviewer = db.relationship('User', foreign_keys=[reviewer_id], back_populates='peer_reviews_given')
    target = db.relationship('User', foreign_keys=[target_id], back_populates='peer_reviews_received')

    def to_dict(self):
        return {
            'id': self.id,
            'group_id': self.group_id,
            'reviewer_id': self.reviewer_id,
            'reviewer_name': None if self.is_anonymous else (
                self.reviewer.real_name if self.reviewer else None
            ),
            'target_id': self.target_id,
            'target_name': self.target.real_name if self.target else None,
            'submission_id': self.submission_id,
            'dimension_id': self.dimension_id,
            'score': self.score,
            'comment': self.comment,
            'is_anonymous': self.is_anonymous,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f'<PeerReview group={self.group_id} target={self.target_id}>'


class TeacherScore(db.Model):
    """教师评分表"""
    __tablename__ = 'teacher_scores'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    submission_id = db.Column(db.Integer, db.ForeignKey('submissions.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    dimension_id = db.Column(db.Integer, db.ForeignKey('score_dimensions.id'), nullable=True)
    score = db.Column(db.Float, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    teacher = db.relationship('User', back_populates='teacher_scores_given')

    def to_dict(self):
        return {
            'id': self.id,
            'submission_id': self.submission_id,
            'teacher_id': self.teacher_id,
            'teacher_name': self.teacher.real_name if self.teacher else None,
            'dimension_id': self.dimension_id,
            'score': self.score,
            'comment': self.comment,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f'<TeacherScore submission={self.submission_id}>'


class FinalScore(db.Model):
    """最终成绩表"""
    __tablename__ = 'final_scores'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    leader_score = db.Column(db.Float, nullable=True, comment='组长评分加权结果')
    peer_score = db.Column(db.Float, nullable=True, comment='组员互评加权结果')
    teacher_score = db.Column(db.Float, nullable=True, comment='教师评分加权结果')
    total_score = db.Column(db.Float, nullable=True, comment='最终总分')
    grade = db.Column(db.String(5), nullable=True, comment='等级 A/B/C/D/F')
    comment = db.Column(db.Text, nullable=True)
    calculated_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    project = db.relationship('Project', back_populates='final_scores')

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'project_id': self.project_id,
            'course_id': self.course_id,
            'leader_score': self.leader_score,
            'peer_score': self.peer_score,
            'teacher_score': self.teacher_score,
            'total_score': self.total_score,
            'grade': self.grade,
            'comment': self.comment,
            'calculated_at': self.calculated_at.isoformat() if self.calculated_at else None,
        }

    def __repr__(self):
        return f'<FinalScore student={self.student_id} total={self.total_score}>'
