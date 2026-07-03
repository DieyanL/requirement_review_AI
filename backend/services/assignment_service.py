"""作业服务"""

from datetime import datetime

from models.database import db
from models.assignment import Assignment, AssignmentType


class AssignmentService:
    """作业业务逻辑"""

    @staticmethod
    def create_assignment(data):
        """创建作业"""
        try:
            assignment_type = AssignmentType(data['assignment_type'])
        except ValueError:
            return None, '无效的作业类型'

        assignment = Assignment(
            title=data['title'],
            description=data.get('description'),
            course_id=data['course_id'],
            assignment_type=assignment_type,
            max_score=data.get('max_score', 100.0),
            weight=data.get('weight', 25.0),
            due_date=data['due_date'],
            allow_late_submission=data.get('allow_late_submission', False),
            late_penalty=data.get('late_penalty', 10.0),
            template_file=data.get('template_file'),
            status=data.get('status', 'draft'),
        )
        db.session.add(assignment)
        db.session.commit()
        return assignment, None

    @staticmethod
    def get_assignment_by_id(assignment_id):
        """根据ID获取作业"""
        return db.session.get(Assignment, assignment_id)

    @staticmethod
    def get_assignments(course_id=None, assignment_type=None, status=None,
                        page=1, page_size=20):
        """获取作业列表"""
        query = Assignment.query

        if course_id:
            query = query.filter_by(course_id=course_id)
        if assignment_type:
            try:
                at = AssignmentType(assignment_type)
                query = query.filter_by(assignment_type=at)
            except ValueError:
                pass
        if status:
            query = query.filter_by(status=status)

        total = query.count()
        assignments = query.order_by(Assignment.due_date.asc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        return [a.to_dict() for a in assignments], total

    @staticmethod
    def update_assignment(assignment_id, data):
        """更新作业"""
        assignment = db.session.get(Assignment, assignment_id)
        if not assignment:
            return None, '作业不存在'

        updatable = [
            'title', 'description', 'max_score', 'weight', 'due_date',
            'allow_late_submission', 'late_penalty', 'template_file', 'status'
        ]
        for field in updatable:
            if field in data:
                setattr(assignment, field, data[field])

        if 'assignment_type' in data:
            try:
                assignment.assignment_type = AssignmentType(data['assignment_type'])
            except ValueError:
                pass

        assignment.updated_at = datetime.now()
        db.session.commit()
        return assignment, None

    @staticmethod
    def delete_assignment(assignment_id):
        """删除作业"""
        assignment = db.session.get(Assignment, assignment_id)
        if not assignment:
            return None, '作业不存在'

        db.session.delete(assignment)
        db.session.commit()
        return True, None

    @staticmethod
    def publish_assignment(assignment_id):
        """发布作业"""
        assignment = db.session.get(Assignment, assignment_id)
        if not assignment:
            return None, '作业不存在'

        assignment.status = 'published'
        assignment.updated_at = datetime.now()
        db.session.commit()
        return assignment, None

    @staticmethod
    def close_assignment(assignment_id):
        """关闭作业"""
        assignment = db.session.get(Assignment, assignment_id)
        if not assignment:
            return None, '作业不存在'

        assignment.status = 'closed'
        assignment.updated_at = datetime.now()
        db.session.commit()
        return assignment, None

    @staticmethod
    def get_assignment_types():
        """获取作业类型列表"""
        return [
            {'value': t.value, 'label': label}
            for t, label in {
                AssignmentType.VISION_SCOPE: '前景和范围文档',
                AssignmentType.USE_CASE: '用例文档',
                AssignmentType.PROTOTYPE: '原型设计及说明文档',
                AssignmentType.SRS: '需求规格说明书SRS',
            }.items()
        ]
