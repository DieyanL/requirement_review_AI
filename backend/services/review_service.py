"""评阅服务"""

from datetime import datetime

from models.database import db
from models.review import Review, ReviewComment
from models.submission import Submission, SubmissionStatus


class ReviewService:
    """评阅业务逻辑"""

    @staticmethod
    def create_review(data):
        """创建评阅"""
        review = Review(
            submission_id=data['submission_id'],
            assignment_id=data['assignment_id'],
            reviewer_id=data['reviewer_id'],
            content=data.get('content'),
            score=data.get('score'),
            is_completed=False,
        )
        db.session.add(review)
        db.session.flush()

        # 更新提交状态为评审中
        submission = db.session.get(Submission, data['submission_id'])
        if submission:
            submission.status = SubmissionStatus.REVIEWING

        db.session.commit()
        return review, None

    @staticmethod
    def complete_review(review_id, data=None):
        """完成评阅"""
        review = db.session.get(Review, review_id)
        if not review:
            return None, '评阅不存在'

        review.is_completed = True
        review.review_time = datetime.now()

        if data:
            if 'score' in data:
                review.score = data['score']
            if 'content' in data:
                review.content = data['content']

        review.updated_at = datetime.now()

        # 更新提交状态为已评阅
        submission = review.submission
        if submission:
            # 计算总分
            total = 0
            max_total = 0
            for comment in review.comments:
                if comment.score is not None and comment.max_score is not None:
                    total += comment.score
                    max_total += comment.max_score

            if max_total > 0:
                submission.total_score = (total / max_total) * 100
            submission.status = SubmissionStatus.REVIEWED
            submission.updated_at = datetime.now()

        db.session.commit()
        return review, None

    @staticmethod
    def get_review_by_id(review_id):
        """根据ID获取评阅"""
        return db.session.get(Review, review_id)

    @staticmethod
    def get_reviews(submission_id=None, assignment_id=None, reviewer_id=None,
                    is_completed=None, page=1, page_size=20):
        """获取评阅列表"""
        query = Review.query

        if submission_id:
            query = query.filter_by(submission_id=submission_id)
        if assignment_id:
            query = query.filter_by(assignment_id=assignment_id)
        if reviewer_id:
            query = query.filter_by(reviewer_id=reviewer_id)
        if is_completed is not None:
            query = query.filter_by(is_completed=is_completed)

        total = query.count()
        reviews = query.order_by(Review.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        return [r.to_dict() for r in reviews], total

    @staticmethod
    def update_review(review_id, data):
        """更新评阅"""
        review = db.session.get(Review, review_id)
        if not review:
            return None, '评阅不存在'

        if review.is_completed:
            return None, '评阅已完成，无法修改'

        updatable = ['content', 'score']
        for field in updatable:
            if field in data:
                setattr(review, field, data[field])

        review.updated_at = datetime.now()
        db.session.commit()
        return review, None

    @staticmethod
    def delete_review(review_id):
        """删除评阅"""
        review = db.session.get(Review, review_id)
        if not review:
            return None, '评阅不存在'

        db.session.delete(review)
        db.session.commit()
        return True, None

    # ==================== 评阅评论管理 ====================

    @staticmethod
    def add_comment(review_id, data):
        """添加评阅评论"""
        review = db.session.get(Review, review_id)
        if not review:
            return None, '评阅不存在'

        if review.is_completed:
            return None, '评阅已完成，无法添加评论'

        comment = ReviewComment(
            review_id=review_id,
            dimension=data.get('dimension'),
            line_number=data.get('line_number'),
            content=data['content'],
            score=data.get('score'),
            max_score=data.get('max_score'),
        )
        db.session.add(comment)
        db.session.commit()
        return comment, None

    @staticmethod
    def update_comment(comment_id, data):
        """更新评阅评论"""
        comment = db.session.get(ReviewComment, comment_id)
        if not comment:
            return None, '评论不存在'

        if comment.review.is_completed:
            return None, '评阅已完成，无法修改评论'

        updatable = ['dimension', 'line_number', 'content', 'score', 'max_score']
        for field in updatable:
            if field in data:
                setattr(comment, field, data[field])

        db.session.commit()
        return comment, None

    @staticmethod
    def delete_comment(comment_id):
        """删除评阅评论"""
        comment = db.session.get(ReviewComment, comment_id)
        if not comment:
            return None, '评论不存在'

        if comment.review.is_completed:
            return None, '评阅已完成，无法删除评论'

        db.session.delete(comment)
        db.session.commit()
        return True, None

    @staticmethod
    def get_review_stats(assignment_id):
        """获取评阅统计"""
        reviews = Review.query.filter_by(assignment_id=assignment_id).all()

        total = len(reviews)
        completed = sum(1 for r in reviews if r.is_completed)
        avg_score = (
            sum(r.score for r in reviews if r.score is not None) / completed
            if completed > 0 else 0
        )

        return {
            'assignment_id': assignment_id,
            'total_reviews': total,
            'completed_reviews': completed,
            'pending_reviews': total - completed,
            'average_score': round(avg_score, 2),
        }
