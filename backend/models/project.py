"""项目模型"""

from datetime import datetime

from .database import db


class Project(db.Model):
    """项目表"""
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.id'), nullable=True)
    status = db.Column(db.String(20), default='active', nullable=False,
                       comment='active/inactive/completed')
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    course = db.relationship('Course', back_populates='projects')
    group = db.relationship('Group', back_populates='projects')
    project_features = db.relationship('ProjectFeature', back_populates='project',
                                       lazy='dynamic', cascade='all, delete-orphan')
    project_innovations = db.relationship('ProjectInnovation', back_populates='project',
                                          lazy='dynamic', cascade='all, delete-orphan')
    submissions = db.relationship('Submission', back_populates='project', lazy='dynamic')
    final_scores = db.relationship('FinalScore', back_populates='project', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'course_id': self.course_id,
            'group_id': self.group_id,
            'group_name': self.group.name if self.group else None,
            'status': self.status,
            'features': [pf.to_dict() for pf in self.project_features],
            'innovations': [pi.to_dict() for pi in self.project_innovations],
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def to_brief(self):
        return {
            'id': self.id,
            'name': self.name,
            'group_name': self.group.name if self.group else None,
            'status': self.status,
        }

    def __repr__(self):
        return f'<Project {self.name}>'


class FeaturePoint(db.Model):
    """功能点表"""
    __tablename__ = 'feature_points'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(50), nullable=True, comment='功能分类')
    priority = db.Column(db.Integer, default=0, comment='优先级 0=普通 1=重要 2=核心')
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # 关系
    project_features = db.relationship('ProjectFeature', back_populates='feature_point',
                                       lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'priority': self.priority,
        }

    def __repr__(self):
        return f'<FeaturePoint {self.name}>'


class InnovationPoint(db.Model):
    """创新点表"""
    __tablename__ = 'innovation_points'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(50), nullable=True, comment='创新分类')
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # 关系
    project_innovations = db.relationship('ProjectInnovation', back_populates='innovation_point',
                                          lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
        }

    def __repr__(self):
        return f'<InnovationPoint {self.name}>'


class ProjectFeature(db.Model):
    """项目-功能点关联表"""
    __tablename__ = 'project_features'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    feature_point_id = db.Column(db.Integer, db.ForeignKey('feature_points.id'), nullable=False)
    custom_description = db.Column(db.Text, nullable=True)
    implementation_status = db.Column(db.String(20), default='pending',
                                      comment='pending/in_progress/completed')
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # 关系
    project = db.relationship('Project', back_populates='project_features')
    feature_point = db.relationship('FeaturePoint', back_populates='project_features')

    __table_args__ = (
        db.UniqueConstraint('project_id', 'feature_point_id', name='uq_project_feature'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'feature_point_id': self.feature_point_id,
            'feature_name': self.feature_point.name if self.feature_point else None,
            'custom_description': self.custom_description,
            'implementation_status': self.implementation_status,
        }

    def __repr__(self):
        return f'<ProjectFeature project={self.project_id} feature={self.feature_point_id}>'


class ProjectInnovation(db.Model):
    """项目-创新点关联表"""
    __tablename__ = 'project_innovations'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    innovation_point_id = db.Column(db.Integer, db.ForeignKey('innovation_points.id'), nullable=False)
    custom_description = db.Column(db.Text, nullable=True)
    implementation_status = db.Column(db.String(20), default='pending',
                                      comment='pending/in_progress/completed')
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # 关系
    project = db.relationship('Project', back_populates='project_innovations')
    innovation_point = db.relationship('InnovationPoint', back_populates='project_innovations')

    __table_args__ = (
        db.UniqueConstraint('project_id', 'innovation_point_id', name='uq_project_innovation'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'innovation_point_id': self.innovation_point_id,
            'innovation_name': self.innovation_point.name if self.innovation_point else None,
            'custom_description': self.custom_description,
            'implementation_status': self.implementation_status,
        }

    def __repr__(self):
        return f'<ProjectInnovation project={self.project_id} innovation={self.innovation_point_id}>'
