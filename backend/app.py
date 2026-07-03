"""Flask应用主入口"""

import os

from flask import Flask
from flask_cors import CORS

from config import config
from models.database import db
from routes import register_routes


def create_app(config_name=None):
    """创建Flask应用工厂"""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')

    app = Flask(__name__)

    # 加载配置 - 支持传入字符串或配置类
    if isinstance(config_name, str):
        app.config.from_object(config.get(config_name, config['default']))
    else:
        app.config.from_object(config_name)

    # 初始化扩展
    db.init_app(app)
    CORS(app, origins=app.config.get('CORS_ORIGINS', ['*']), supports_credentials=True)

    # 确保上传目录存在
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # 注册路由
    register_routes(app)

    # 健康检查接口
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return {'status': 'ok', 'message': '系统运行正常'}

    # 创建所有数据库表
    with app.app_context():
        from models.user import User
        from models.semester import Semester
        from models.course import Course, CourseEnrollment
        from models.project import Project, ProjectFeature, ProjectInnovation
        from models.assignment import Assignment
        from models.submission import Submission, SubmissionFile
        from models.review import Review, ReviewComment
        from models.group import Group, GroupMember
        from models.score import Score, GroupLeaderScore, PeerReview, TeacherScore, FinalScore
        from models.notification import Notification
        from models.ai_review import (
            AIReviewConfig, AIRubricItem, AIReviewResult, AIReviewDetail
        )

        db.create_all()

        # 初始化默认管理员账户
        _init_admin(app)

    return app


def _init_admin(app):
    """初始化默认管理员账户"""
    from werkzeug.security import generate_password_hash
    from models.user import User, UserRole

    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            password_hash=generate_password_hash('admin123456'),
            real_name='系统管理员',
            email='admin@bishe.com',
            role=UserRole.ADMIN,
        )
        db.session.add(admin)
        db.session.commit()
        app.logger.info('默认管理员账户已创建: admin / admin123456')


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
