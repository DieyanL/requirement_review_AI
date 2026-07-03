"""通知模型"""

import enum
from datetime import datetime

from .database import db


class NotificationType(enum.Enum):
    """通知类型枚举"""
    SYSTEM = 'system'               # 系统通知
    ASSIGNMENT = 'assignment'       # 作业相关
    SUBMISSION = 'submission'       # 提交相关
    REVIEW = 'review'               # 评阅相关
    GROUP = 'group'                 # 分组相关
    SCORE = 'score'                 # 成绩相关
    COURSE = 'course'               # 课程相关


class Notification(db.Model):
    """通知表"""
    __tablename__ = 'notifications'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.Enum(NotificationType), default=NotificationType.SYSTEM, nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    read_at = db.Column(db.DateTime, nullable=True)
    related_id = db.Column(db.Integer, nullable=True, comment='关联业务ID')
    related_type = db.Column(db.String(50), nullable=True, comment='关联业务类型')
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # 关系
    recipient = db.relationship('User', foreign_keys=[recipient_id], back_populates='notifications')

    def to_dict(self):
        return {
            'id': self.id,
            'recipient_id': self.recipient_id,
            'sender_id': self.sender_id,
            'title': self.title,
            'content': self.content,
            'notification_type': self.notification_type.value if self.notification_type else None,
            'is_read': self.is_read,
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'related_id': self.related_id,
            'related_type': self.related_type,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f'<Notification {self.title}>'
