"""分组服务"""

from datetime import datetime

from models.database import db
from models.group import Group, GroupMember, GroupRole
from models.user import User, UserRole


class GroupService:
    """分组业务逻辑"""

    @staticmethod
    def create_group(data):
        """创建分组"""
        group = Group(
            name=data['name'],
            course_id=data['course_id'],
            description=data.get('description'),
            max_members=data.get('max_members', 6),
        )
        db.session.add(group)
        db.session.flush()

        # 如果指定了组长，自动添加为成员
        if data.get('leader_id'):
            leader = db.session.get(User, data['leader_id'])
            if leader and leader.role == UserRole.STUDENT:
                member = GroupMember(
                    group_id=group.id,
                    user_id=leader.id,
                    role=GroupRole.LEADER,
                )
                db.session.add(member)

        db.session.commit()
        return group, None

    @staticmethod
    def get_group_by_id(group_id):
        """根据ID获取分组"""
        return db.session.get(Group, group_id)

    @staticmethod
    def get_groups(course_id=None, keyword=None, page=1, page_size=20):
        """获取分组列表"""
        query = Group.query.filter_by(is_active=True)

        if course_id:
            query = query.filter_by(course_id=course_id)
        if keyword:
            query = query.filter(Group.name.contains(keyword))

        total = query.count()
        groups = query.order_by(Group.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        return [g.to_dict() for g in groups], total

    @staticmethod
    def update_group(group_id, data):
        """更新分组"""
        group = db.session.get(Group, group_id)
        if not group:
            return None, '分组不存在'

        updatable = ['name', 'description', 'max_members', 'is_active']
        for field in updatable:
            if field in data:
                setattr(group, field, data[field])

        group.updated_at = datetime.now()
        db.session.commit()
        return group, None

    @staticmethod
    def delete_group(group_id):
        """删除分组"""
        group = db.session.get(Group, group_id)
        if not group:
            return None, '分组不存在'

        if group.projects.count() > 0:
            return None, '该分组下存在项目，无法删除'

        group.is_active = False
        group.updated_at = datetime.now()
        db.session.commit()
        return True, None

    # ==================== 成员管理 ====================

    @staticmethod
    def add_member(group_id, user_id):
        """添加成员"""
        group = db.session.get(Group, group_id)
        if not group:
            return None, '分组不存在'

        if not group.is_active:
            return None, '分组已关闭'

        user = db.session.get(User, user_id)
        if not user or user.role != UserRole.STUDENT:
            return None, '用户不存在或不是学生'

        existing = GroupMember.query.filter_by(group_id=group_id, user_id=user_id).first()
        if existing:
            return None, '该用户已在分组中'

        # 检查人数上限
        if group.members.count() >= group.max_members:
            return None, '分组人数已满'

        member = GroupMember(group_id=group_id, user_id=user_id)
        db.session.add(member)
        db.session.commit()
        return member, None

    @staticmethod
    def remove_member(group_id, user_id):
        """移除成员"""
        member = GroupMember.query.filter_by(group_id=group_id, user_id=user_id).first()
        if not member:
            return None, '成员不存在'

        if member.role == GroupRole.LEADER:
            return None, '不能直接移除组长，请先更换组长'

        db.session.delete(member)
        db.session.commit()
        return True, None

    @staticmethod
    def set_leader(group_id, user_id):
        """设置组长"""
        group = db.session.get(Group, group_id)
        if not group:
            return None, '分组不存在'

        # 移除旧组长身份
        old_leader = GroupMember.query.filter_by(
            group_id=group_id, role=GroupRole.LEADER
        ).first()
        if old_leader:
            old_leader.role = GroupRole.MEMBER

        # 设置新组长
        member = GroupMember.query.filter_by(group_id=group_id, user_id=user_id).first()
        if not member:
            # 如果不在组内，先添加
            member = GroupMember(group_id=group_id, user_id=user_id)

        member.role = GroupRole.LEADER
        if member not in db.session:
            db.session.add(member)

        db.session.commit()
        return member, None

    @staticmethod
    def get_group_members(group_id):
        """获取分组成员列表"""
        members = GroupMember.query.filter_by(group_id=group_id).all()
        return [m.to_dict() for m in members]

    @staticmethod
    def get_user_groups(user_id):
        """获取用户所在的分组"""
        memberships = GroupMember.query.filter_by(user_id=user_id).all()
        groups = []
        for m in memberships:
            group = m.group
            if group and group.is_active:
                groups.append(group.to_dict())
        return groups
