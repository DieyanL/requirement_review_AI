"""路由包"""

from .auth import auth_bp
from .user import user_bp
from .semester import semester_bp
from .course import course_bp
from .project import project_bp
from .assignment import assignment_bp
from .submission import submission_bp
from .review import review_bp
from .group import group_bp
from .score import score_bp
from .notification import notification_bp
from .stats import stats_bp
from .ai_review import ai_review_bp


def register_routes(app):
    """注册所有蓝图"""
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(user_bp, url_prefix='/api/users')
    app.register_blueprint(semester_bp, url_prefix='/api/semesters')
    app.register_blueprint(course_bp, url_prefix='/api/courses')
    app.register_blueprint(project_bp, url_prefix='/api/projects')
    app.register_blueprint(assignment_bp, url_prefix='/api/assignments')
    app.register_blueprint(submission_bp, url_prefix='/api/submissions')
    app.register_blueprint(review_bp, url_prefix='/api/reviews')
    app.register_blueprint(group_bp, url_prefix='/api/groups')
    app.register_blueprint(score_bp, url_prefix='/api/scores')
    app.register_blueprint(notification_bp, url_prefix='/api/notifications')
    app.register_blueprint(stats_bp, url_prefix='/api/stats')
    app.register_blueprint(ai_review_bp, url_prefix='/api/ai-review')
