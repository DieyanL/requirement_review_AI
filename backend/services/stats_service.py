"""统计分析服务"""

from sqlalchemy import func

from models.database import db
from models.user import User, UserRole
from models.course import Course, CourseEnrollment
from models.project import Project
from models.submission import Submission, SubmissionStatus
from models.review import Review
from models.score import FinalScore, GroupLeaderScore, PeerReview, TeacherScore


class StatsService:
    """统计分析业务逻辑"""

    @staticmethod
    def get_overview_stats():
        """获取系统概览统计"""
        total_students = User.query.filter_by(role=UserRole.STUDENT, is_active=True).count()
        total_teachers = User.query.filter_by(role=UserRole.TEACHER, is_active=True).count()
        total_courses = Course.query.filter_by(is_active=True).count()
        total_projects = Project.query.count()
        total_submissions = Submission.query.count()
        total_reviews = Review.query.count()

        return {
            'total_students': total_students,
            'total_teachers': total_teachers,
            'total_courses': total_courses,
            'total_projects': total_projects,
            'total_submissions': total_submissions,
            'total_reviews': total_reviews,
        }

    @staticmethod
    def get_course_stats(course_id):
        """获取课程统计"""
        # 学生数量
        student_count = CourseEnrollment.query.filter_by(
            course_id=course_id, is_active=True
        ).count()

        # 项目数量
        project_count = Project.query.filter_by(course_id=course_id).count()

        # 提交统计
        from models.assignment import Assignment
        assignments = Assignment.query.filter_by(course_id=course_id).all()
        assignment_ids = [a.id for a in assignments]

        total_submissions = Submission.query.filter(
            Submission.assignment_id.in_(assignment_ids)
        ).count()

        submitted = Submission.query.filter(
            Submission.assignment_id.in_(assignment_ids),
            Submission.status.in_([SubmissionStatus.SUBMITTED, SubmissionStatus.REVIEWED])
        ).count()

        reviewed = Submission.query.filter(
            Submission.assignment_id.in_(assignment_ids),
            Submission.status == SubmissionStatus.REVIEWED
        ).count()

        return {
            'course_id': course_id,
            'student_count': student_count,
            'project_count': project_count,
            'assignment_count': len(assignments),
            'total_submissions': total_submissions,
            'submitted_count': submitted,
            'reviewed_count': reviewed,
            'submission_rate': round(submitted / total_submissions * 100, 2) if total_submissions > 0 else 0,
        }

    @staticmethod
    def get_project_stats(project_id):
        """获取项目统计"""
        submissions = Submission.query.filter_by(project_id=project_id).all()

        total = len(submissions)
        submitted = sum(1 for s in submissions if s.status in (
            SubmissionStatus.SUBMITTED, SubmissionStatus.REVIEWED
        ))
        reviewed = sum(1 for s in submissions if s.status == SubmissionStatus.REVIEWED)

        # 成绩统计
        final_score = FinalScore.query.filter_by(project_id=project_id).first()
        avg_score = None
        if final_score:
            avg_score = final_score.total_score

        return {
            'project_id': project_id,
            'total_submissions': total,
            'submitted_count': submitted,
            'reviewed_count': reviewed,
            'average_score': avg_score,
        }

    @staticmethod
    def get_score_distribution(course_id=None, project_id=None):
        """获取成绩分布"""
        query = FinalScore.query
        if course_id:
            query = query.filter_by(course_id=course_id)
        if project_id:
            query = query.filter_by(project_id=project_id)

        scores = query.all()

        distribution = {'A': 0, 'B': 0, 'C': 0, 'D': 0, 'F': 0}
        total_score = 0
        count = 0

        for s in scores:
            if s.grade in distribution:
                distribution[s.grade] += 1
            if s.total_score is not None:
                total_score += s.total_score
                count += 1

        avg_score = round(total_score / count, 2) if count > 0 else 0

        return {
            'distribution': distribution,
            'average_score': avg_score,
            'total_count': len(scores),
        }

    @staticmethod
    def get_submission_timeline(course_id):
        """获取提交时间线（按日期统计提交数量）"""
        from models.assignment import Assignment

        assignments = Assignment.query.filter_by(course_id=course_id).all()
        assignment_ids = [a.id for a in assignments]

        results = db.session.query(
            func.date(Submission.submit_time).label('date'),
            func.count(Submission.id).label('count')
        ).filter(
            Submission.assignment_id.in_(assignment_ids),
            Submission.submit_time.isnot(None)
        ).group_by(
            func.date(Submission.submit_time)
        ).order_by(
            func.date(Submission.submit_time)
        ).all()

        return [
            {'date': str(r.date), 'count': r.count}
            for r in results
        ]

    @staticmethod
    def get_teacher_workload(teacher_id):
        """获取教师工作量统计"""
        courses = Course.query.filter_by(teacher_id=teacher_id, is_active=True).count()

        # 该教师课程的提交总数
        taught_courses = Course.query.filter_by(teacher_id=teacher_id).all()
        course_ids = [c.id for c in taught_courses]

        from models.assignment import Assignment
        assignments = Assignment.query.filter(
            Assignment.course_id.in_(course_ids)
        ).all()
        assignment_ids = [a.id for a in assignments]

        total_submissions = Submission.query.filter(
            Submission.assignment_id.in_(assignment_ids)
        ).count()

        # 评阅数量
        total_reviews = Review.query.filter(
            Review.reviewer_id == teacher_id
        ).count()

        completed_reviews = Review.query.filter(
            Review.reviewer_id == teacher_id,
            Review.is_completed == True
        ).count()

        return {
            'teacher_id': teacher_id,
            'active_courses': courses,
            'total_submissions': total_submissions,
            'total_reviews': total_reviews,
            'completed_reviews': completed_reviews,
            'review_completion_rate': (
                round(completed_reviews / total_reviews * 100, 2)
                if total_reviews > 0 else 0
            ),
        }
