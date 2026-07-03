"""评分服务 - 三级评分体系"""

from datetime import datetime

from models.database import db
from models.score import (
    Score, ScoreType, GroupLeaderScore, PeerReview, TeacherScore, FinalScore,
    SCORE_WEIGHTS
)
from models.user import User


class ScoreService:
    """评分业务逻辑"""

    # ==================== 评分维度管理 ====================

    @staticmethod
    def create_dimension(data):
        """创建评分维度"""
        try:
            score_type = ScoreType(data['score_type'])
        except ValueError:
            return None, '无效的评分类型'

        dimension = Score(
            name=data['name'],
            description=data.get('description'),
            max_score=data.get('max_score', 100.0),
            score_type=score_type,
            weight=data.get('weight', 1.0),
            sort_order=data.get('sort_order', 0),
        )
        db.session.add(dimension)
        db.session.commit()
        return dimension, None

    @staticmethod
    def get_dimensions(score_type=None, page=1, page_size=50):
        """获取评分维度列表"""
        query = Score.query.filter_by(is_active=True)
        if score_type:
            try:
                query = query.filter_by(score_type=ScoreType(score_type))
            except ValueError:
                pass

        total = query.count()
        items = query.order_by(Score.sort_order.asc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        return [i.to_dict() for i in items], total

    @staticmethod
    def update_dimension(dimension_id, data):
        """更新评分维度"""
        dimension = db.session.get(Score, dimension_id)
        if not dimension:
            return None, '评分维度不存在'

        updatable = ['name', 'description', 'max_score', 'weight', 'sort_order', 'is_active']
        for field in updatable:
            if field in data:
                setattr(dimension, field, data[field])

        db.session.commit()
        return dimension, None

    @staticmethod
    def delete_dimension(dimension_id):
        """删除评分维度"""
        dimension = db.session.get(Score, dimension_id)
        if not dimension:
            return None, '评分维度不存在'

        dimension.is_active = False
        db.session.commit()
        return True, None

    # ==================== 组长评分 ====================

    @staticmethod
    def submit_leader_score(data):
        """提交组长评分"""
        score = GroupLeaderScore(
            group_id=data['group_id'],
            scorer_id=data['scorer_id'],
            target_id=data['target_id'],
            submission_id=data.get('submission_id'),
            dimension_id=data.get('dimension_id'),
            score=data['score'],
            comment=data.get('comment'),
        )
        db.session.add(score)
        db.session.commit()
        return score, None

    @staticmethod
    def batch_submit_leader_scores(scores_data):
        """批量提交组长评分"""
        results = []
        for item in scores_data:
            score = GroupLeaderScore(
                group_id=item['group_id'],
                scorer_id=item['scorer_id'],
                target_id=item['target_id'],
                submission_id=item.get('submission_id'),
                dimension_id=item.get('dimension_id'),
                score=item['score'],
                comment=item.get('comment'),
            )
            db.session.add(score)
            results.append(score)
        db.session.commit()
        return results, None

    @staticmethod
    def get_leader_scores(group_id=None, target_id=None, page=1, page_size=20):
        """获取组长评分列表"""
        query = GroupLeaderScore.query
        if group_id:
            query = query.filter_by(group_id=group_id)
        if target_id:
            query = query.filter_by(target_id=target_id)

        total = query.count()
        scores = query.order_by(GroupLeaderScore.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        return [s.to_dict() for s in scores], total

    # ==================== 组员互评 ====================

    @staticmethod
    def submit_peer_review(data):
        """提交组员互评"""
        review = PeerReview(
            group_id=data['group_id'],
            reviewer_id=data['reviewer_id'],
            target_id=data['target_id'],
            submission_id=data.get('submission_id'),
            dimension_id=data.get('dimension_id'),
            score=data['score'],
            comment=data.get('comment'),
            is_anonymous=data.get('is_anonymous', True),
        )
        db.session.add(review)
        db.session.commit()
        return review, None

    @staticmethod
    def batch_submit_peer_reviews(reviews_data):
        """批量提交组员互评"""
        results = []
        for item in reviews_data:
            review = PeerReview(
                group_id=item['group_id'],
                reviewer_id=item['reviewer_id'],
                target_id=item['target_id'],
                submission_id=item.get('submission_id'),
                dimension_id=item.get('dimension_id'),
                score=item['score'],
                comment=item.get('comment'),
                is_anonymous=item.get('is_anonymous', True),
            )
            db.session.add(review)
            results.append(review)
        db.session.commit()
        return results, None

    @staticmethod
    def get_peer_reviews(group_id=None, target_id=None, reviewer_id=None,
                         page=1, page_size=20):
        """获取组员互评列表"""
        query = PeerReview.query
        if group_id:
            query = query.filter_by(group_id=group_id)
        if target_id:
            query = query.filter_by(target_id=target_id)
        if reviewer_id:
            query = query.filter_by(reviewer_id=reviewer_id)

        total = query.count()
        reviews = query.order_by(PeerReview.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        return [r.to_dict() for r in reviews], total

    # ==================== 教师评分 ====================

    @staticmethod
    def submit_teacher_score(data):
        """提交教师评分"""
        score = TeacherScore(
            submission_id=data['submission_id'],
            teacher_id=data['teacher_id'],
            dimension_id=data.get('dimension_id'),
            score=data['score'],
            comment=data.get('comment'),
        )
        db.session.add(score)
        db.session.commit()
        return score, None

    @staticmethod
    def batch_submit_teacher_scores(scores_data):
        """批量提交教师评分"""
        results = []
        for item in scores_data:
            score = TeacherScore(
                submission_id=item['submission_id'],
                teacher_id=item['teacher_id'],
                dimension_id=item.get('dimension_id'),
                score=item['score'],
                comment=item.get('comment'),
            )
            db.session.add(score)
            results.append(score)
        db.session.commit()
        return results, None

    @staticmethod
    def get_teacher_scores(submission_id=None, teacher_id=None, page=1, page_size=20):
        """获取教师评分列表"""
        query = TeacherScore.query
        if submission_id:
            query = query.filter_by(submission_id=submission_id)
        if teacher_id:
            query = query.filter_by(teacher_id=teacher_id)

        total = query.count()
        scores = query.order_by(TeacherScore.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        return [s.to_dict() for s in scores], total

    # ==================== 最终成绩计算 ====================

    @staticmethod
    def calculate_final_score(student_id, project_id, course_id):
        """计算学生最终成绩"""
        # 获取组长评分
        leader_scores = GroupLeaderScore.query.filter_by(
            target_id=student_id
        ).all()
        leader_avg = (
            sum(s.score for s in leader_scores) / len(leader_scores)
            if leader_scores else 0
        )

        # 获取组员互评
        peer_reviews = PeerReview.query.filter_by(
            target_id=student_id
        ).all()
        peer_avg = (
            sum(r.score for r in peer_reviews) / len(peer_reviews)
            if peer_reviews else 0
        )

        # 获取教师评分
        from models.submission import Submission
        submissions = Submission.query.filter_by(
            project_id=project_id, student_id=student_id
        ).all()
        submission_ids = [s.id for s in submissions]

        teacher_scores = TeacherScore.query.filter(
            TeacherScore.submission_id.in_(submission_ids)
        ).all()
        teacher_avg = (
            sum(s.score for s in teacher_scores) / len(teacher_scores)
            if teacher_scores else 0
        )

        # 加权计算
        total = (
            leader_avg * SCORE_WEIGHTS[ScoreType.GROUP_LEADER] +
            peer_avg * SCORE_WEIGHTS[ScoreType.PEER_REVIEW] +
            teacher_avg * SCORE_WEIGHTS[ScoreType.TEACHER]
        )

        # 确定等级
        grade = _calculate_grade(total)

        # 保存最终成绩
        final = FinalScore.query.filter_by(
            student_id=student_id, project_id=project_id
        ).first()

        if not final:
            final = FinalScore(
                student_id=student_id,
                project_id=project_id,
                course_id=course_id,
            )
            db.session.add(final)

        final.leader_score = leader_avg
        final.peer_score = peer_avg
        final.teacher_score = teacher_avg
        final.total_score = round(total, 2)
        final.grade = grade
        final.calculated_at = datetime.now()
        final.updated_at = datetime.now()

        db.session.commit()
        return final, None

    @staticmethod
    def get_final_scores(project_id=None, student_id=None, course_id=None,
                         page=1, page_size=20):
        """获取最终成绩列表"""
        query = FinalScore.query
        if project_id:
            query = query.filter_by(project_id=project_id)
        if student_id:
            query = query.filter_by(student_id=student_id)
        if course_id:
            query = query.filter_by(course_id=course_id)

        total = query.count()
        scores = query.order_by(FinalScore.total_score.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        return [s.to_dict() for s in scores], total


def _calculate_grade(total_score):
    """根据分数计算等级"""
    if total_score >= 90:
        return 'A'
    elif total_score >= 80:
        return 'B'
    elif total_score >= 70:
        return 'C'
    elif total_score >= 60:
        return 'D'
    else:
        return 'F'
