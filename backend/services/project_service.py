"""项目服务"""

from datetime import datetime

from models.database import db
from models.project import Project, FeaturePoint, InnovationPoint, ProjectFeature, ProjectInnovation


class ProjectService:
    """项目业务逻辑"""

    # ==================== 项目管理 ====================

    @staticmethod
    def create_project(data):
        """创建项目"""
        project = Project(
            name=data['name'],
            description=data.get('description'),
            course_id=data['course_id'],
            group_id=data.get('group_id'),
            status=data.get('status', 'active'),
        )
        db.session.add(project)
        db.session.commit()
        return project, None

    @staticmethod
    def get_project_by_id(project_id):
        """根据ID获取项目"""
        return db.session.get(Project, project_id)

    @staticmethod
    def get_projects(course_id=None, group_id=None, keyword=None, page=1, page_size=20):
        """获取项目列表"""
        query = Project.query

        if course_id:
            query = query.filter_by(course_id=course_id)
        if group_id:
            query = query.filter_by(group_id=group_id)
        if keyword:
            query = query.filter(Project.name.contains(keyword))

        total = query.count()
        projects = query.order_by(Project.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        return [p.to_dict() for p in projects], total

    @staticmethod
    def update_project(project_id, data):
        """更新项目"""
        project = db.session.get(Project, project_id)
        if not project:
            return None, '项目不存在'

        updatable = ['name', 'description', 'status', 'group_id']
        for field in updatable:
            if field in data:
                setattr(project, field, data[field])

        project.updated_at = datetime.now()
        db.session.commit()
        return project, None

    @staticmethod
    def delete_project(project_id):
        """删除项目"""
        project = db.session.get(Project, project_id)
        if not project:
            return None, '项目不存在'

        db.session.delete(project)
        db.session.commit()
        return True, None

    # ==================== 功能点管理 ====================

    @staticmethod
    def create_feature_point(data):
        """创建功能点"""
        fp = FeaturePoint(
            name=data['name'],
            description=data.get('description'),
            category=data.get('category'),
            priority=data.get('priority', 0),
        )
        db.session.add(fp)
        db.session.commit()
        return fp, None

    @staticmethod
    def get_feature_points(keyword=None, category=None, page=1, page_size=50):
        """获取功能点列表"""
        query = FeaturePoint.query
        if keyword:
            query = query.filter(FeaturePoint.name.contains(keyword))
        if category:
            query = query.filter_by(category=category)

        total = query.count()
        items = query.order_by(FeaturePoint.priority.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        return [i.to_dict() for i in items], total

    @staticmethod
    def update_feature_point(fp_id, data):
        """更新功能点"""
        fp = db.session.get(FeaturePoint, fp_id)
        if not fp:
            return None, '功能点不存在'

        updatable = ['name', 'description', 'category', 'priority']
        for field in updatable:
            if field in data:
                setattr(fp, field, data[field])

        db.session.commit()
        return fp, None

    @staticmethod
    def delete_feature_point(fp_id):
        """删除功能点"""
        fp = db.session.get(FeaturePoint, fp_id)
        if not fp:
            return None, '功能点不存在'

        db.session.delete(fp)
        db.session.commit()
        return True, None

    # ==================== 创新点管理 ====================

    @staticmethod
    def create_innovation_point(data):
        """创建创新点"""
        ip = InnovationPoint(
            name=data['name'],
            description=data.get('description'),
            category=data.get('category'),
        )
        db.session.add(ip)
        db.session.commit()
        return ip, None

    @staticmethod
    def get_innovation_points(keyword=None, category=None, page=1, page_size=50):
        """获取创新点列表"""
        query = InnovationPoint.query
        if keyword:
            query = query.filter(InnovationPoint.name.contains(keyword))
        if category:
            query = query.filter_by(category=category)

        total = query.count()
        items = query.order_by(InnovationPoint.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        return [i.to_dict() for i in items], total

    @staticmethod
    def update_innovation_point(ip_id, data):
        """更新创新点"""
        ip = db.session.get(InnovationPoint, ip_id)
        if not ip:
            return None, '创新点不存在'

        updatable = ['name', 'description', 'category']
        for field in updatable:
            if field in data:
                setattr(ip, field, data[field])

        db.session.commit()
        return ip, None

    @staticmethod
    def delete_innovation_point(ip_id):
        """删除创新点"""
        ip = db.session.get(InnovationPoint, ip_id)
        if not ip:
            return None, '创新点不存在'

        db.session.delete(ip)
        db.session.commit()
        return True, None

    # ==================== 项目-功能点关联 ====================

    @staticmethod
    def add_feature_to_project(project_id, feature_point_id, custom_description=None):
        """为项目添加功能点"""
        existing = ProjectFeature.query.filter_by(
            project_id=project_id, feature_point_id=feature_point_id
        ).first()
        if existing:
            return None, '该功能点已关联到此项目'

        pf = ProjectFeature(
            project_id=project_id,
            feature_point_id=feature_point_id,
            custom_description=custom_description,
        )
        db.session.add(pf)
        db.session.commit()
        return pf, None

    @staticmethod
    def remove_feature_from_project(project_id, feature_point_id):
        """从项目移除功能点"""
        pf = ProjectFeature.query.filter_by(
            project_id=project_id, feature_point_id=feature_point_id
        ).first()
        if not pf:
            return None, '关联不存在'

        db.session.delete(pf)
        db.session.commit()
        return True, None

    @staticmethod
    def update_project_feature(pf_id, data):
        """更新项目功能点状态"""
        pf = db.session.get(ProjectFeature, pf_id)
        if not pf:
            return None, '关联不存在'

        updatable = ['custom_description', 'implementation_status']
        for field in updatable:
            if field in data:
                setattr(pf, field, data[field])

        db.session.commit()
        return pf, None

    # ==================== 项目-创新点关联 ====================

    @staticmethod
    def add_innovation_to_project(project_id, innovation_point_id, custom_description=None):
        """为项目添加创新点"""
        existing = ProjectInnovation.query.filter_by(
            project_id=project_id, innovation_point_id=innovation_point_id
        ).first()
        if existing:
            return None, '该创新点已关联到此项目'

        pi = ProjectInnovation(
            project_id=project_id,
            innovation_point_id=innovation_point_id,
            custom_description=custom_description,
        )
        db.session.add(pi)
        db.session.commit()
        return pi, None

    @staticmethod
    def remove_innovation_from_project(project_id, innovation_point_id):
        """从项目移除创新点"""
        pi = ProjectInnovation.query.filter_by(
            project_id=project_id, innovation_point_id=innovation_point_id
        ).first()
        if not pi:
            return None, '关联不存在'

        db.session.delete(pi)
        db.session.commit()
        return True, None

    @staticmethod
    def update_project_innovation(pi_id, data):
        """更新项目创新点状态"""
        pi = db.session.get(ProjectInnovation, pi_id)
        if not pi:
            return None, '关联不存在'

        updatable = ['custom_description', 'implementation_status']
        for field in updatable:
            if field in data:
                setattr(pi, field, data[field])

        db.session.commit()
        return pi, None
