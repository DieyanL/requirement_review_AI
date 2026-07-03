"""统计分析路由"""

from flask import Blueprint, request

from services.stats_service import StatsService
from utils.response import success_response, error_response
from utils.auth import login_required, role_required

stats_bp = Blueprint('stats', __name__)


@stats_bp.route('/overview', methods=['GET'])
@login_required
@role_required('admin')
def get_overview_stats():
    """获取系统概览统计"""
    stats = StatsService.get_overview_stats()
    return success_response(stats)


@stats_bp.route('/course/<int:course_id>', methods=['GET'])
@login_required
@role_required('teacher', 'admin')
def get_course_stats(course_id):
    """获取课程统计"""
    stats = StatsService.get_course_stats(course_id)
    return success_response(stats)


@stats_bp.route('/project/<int:project_id>', methods=['GET'])
@login_required
def get_project_stats(project_id):
    """获取项目统计"""
    stats = StatsService.get_project_stats(project_id)
    return success_response(stats)


@stats_bp.route('/scores/distribution', methods=['GET'])
@login_required
@role_required('teacher', 'admin')
def get_score_distribution():
    """获取成绩分布"""
    course_id = request.args.get('course_id', type=int)
    project_id = request.args.get('project_id', type=int)

    stats = StatsService.get_score_distribution(
        course_id=course_id, project_id=project_id
    )
    return success_response(stats)


@stats_bp.route('/submissions/timeline/<int:course_id>', methods=['GET'])
@login_required
@role_required('teacher', 'admin')
def get_submission_timeline(course_id):
    """获取提交时间线"""
    timeline = StatsService.get_submission_timeline(course_id)
    return success_response(timeline)


@stats_bp.route('/teacher/<int:teacher_id>/workload', methods=['GET'])
@login_required
@role_required('teacher', 'admin')
def get_teacher_workload(teacher_id):
    """获取教师工作量统计"""
    stats = StatsService.get_teacher_workload(teacher_id)
    return success_response(stats)
