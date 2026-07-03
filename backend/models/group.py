"""分组模型"""

import enum
from datetime import datetime

from .database import db


class GroupRole(enum.Enum):
    """组内角色枚举"""
    LEADER = 'leader'
    MEMBER = 'member'


class Group(db.Model):
    """分组表"""
    __tablename__ = 'groups'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    description = db.Column(db.Text, nullable=True)
    max_members = db.Column(db.Integer, default=6, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    course = db.relationship('Course', back_populates='groups')
    members = db.relationship('GroupMember', back_populates='group',
                              lazy='dynamic', cascade='all, delete-orphan')
    projects = db.relationship('Project', back_populates='group', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'course_id': self.course_id,
            'course_name': self.course.name if self.course else None,
            'description': self.description,
            'max_members': self.max_members,
            'is_active': self.is_active,
            'members': [m.to_dict() for m in self.members],
            'member_count': self.members.count(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def to_brief(self):
        return {
            'id': self.id,
            'name': self.name,
            'member_count': self.members.count(),
        }

    def __repr__(self):
        return f'<Group {self.name}>'


class GroupMember(db.Model):
    """分组成员表"""
    __tablename__ = 'group_members'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    role = db.Column(db.Enum(GroupRole), default=GroupRole.MEMBER, nullable=False)
    joined_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # 关系
    group = db.relationship('Group', back_populates='members')
    user = db.relationship('User', back_populates='group_memberships')

    __table_args__ = (
        db.UniqueConstraint('group_id', 'user_id', name='uq_group_user'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'group_id': self.group_id,
            'user_id': self.user_id,
            'user_name': self.user.real_name if self.user else None,
            'student_id': self.user.student_id if self.user else None,
            'role': self.role.value if self.role else None,
            'joined_at': self.joined_at.isoformat() if self.joined_at else None,
        }

    def __repr__(self):
        return f'<GroupMember group={self.group_id} user={self.user_id}>'
