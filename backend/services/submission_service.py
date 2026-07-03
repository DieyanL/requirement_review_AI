"""提交服务"""

import os
from datetime import datetime

from models.database import db
from models.submission import Submission, SubmissionFile, SubmissionStatus
from models.assignment import Assignment
from utils.file_upload import save_file, delete_file


class SubmissionService:
    """提交业务逻辑"""

    @staticmethod
    def create_submission(data):
        """创建提交"""
        submission = Submission(
            assignment_id=data['assignment_id'],
            project_id=data['project_id'],
            student_id=data['student_id'],
            title=data['title'],
            content=data.get('content'),
            status=SubmissionStatus.DRAFT,
            version=1,
        )
        db.session.add(submission)
        db.session.commit()
        return submission, None

    @staticmethod
    def submit_assignment(submission_id, files=None):
        """正式提交作业"""
        submission = db.session.get(Submission, submission_id)
        if not submission:
            return None, '提交不存在'

        # 检查是否已过截止日期
        assignment = submission.assignment
        if assignment and assignment.due_date:
            if datetime.now() > assignment.due_date:
                if not assignment.allow_late_submission:
                    return None, '已过截止日期，不允许迟交'
                submission.is_late = True

        submission.status = SubmissionStatus.SUBMITTED
        submission.submit_time = datetime.now()
        submission.updated_at = datetime.now()

        # 处理文件上传
        if files:
            for file in files:
                if file and file.filename:
                    file_path, error = save_file(
                        file,
                        subfolder=f'submissions/{submission_id}'
                    )
                    if error:
                        return None, f'文件上传失败: {error}'

                    submission_file = SubmissionFile(
                        submission_id=submission.id,
                        filename=os.path.basename(file_path),
                        original_filename=file.filename,
                        file_path=file_path,
                        file_size=os.path.getsize(
                            os.path.join(
                                db.get_app().config['UPLOAD_FOLDER'], file_path
                            )
                        ),
                        file_type=file.content_type,
                    )
                    db.session.add(submission_file)

        db.session.commit()
        return submission, None

    @staticmethod
    def resubmit(submission_id, data=None, files=None):
        """重新提交（创建新版本）"""
        original = db.session.get(Submission, submission_id)
        if not original:
            return None, '原提交不存在'

        new_submission = Submission(
            assignment_id=original.assignment_id,
            project_id=original.project_id,
            student_id=original.student_id,
            title=data.get('title', original.title) if data else original.title,
            content=data.get('content', original.content) if data else original.content,
            status=SubmissionStatus.DRAFT,
            version=original.version + 1,
        )
        db.session.add(new_submission)
        db.session.flush()

        # 处理新文件
        if files:
            for file in files:
                if file and file.filename:
                    file_path, error = save_file(
                        file,
                        subfolder=f'submissions/{new_submission.id}'
                    )
                    if error:
                        continue

                    submission_file = SubmissionFile(
                        submission_id=new_submission.id,
                        filename=os.path.basename(file_path),
                        original_filename=file.filename,
                        file_path=file_path,
                        file_size=os.path.getsize(
                            os.path.join(
                                db.get_app().config['UPLOAD_FOLDER'], file_path
                            )
                        ),
                        file_type=file.content_type,
                    )
                    db.session.add(submission_file)

        db.session.commit()
        return new_submission, None

    @staticmethod
    def get_submission_by_id(submission_id):
        """根据ID获取提交"""
        return db.session.get(Submission, submission_id)

    @staticmethod
    def get_submissions(assignment_id=None, project_id=None, student_id=None,
                        status=None, page=1, page_size=20):
        """获取提交列表"""
        query = Submission.query

        if assignment_id:
            query = query.filter_by(assignment_id=assignment_id)
        if project_id:
            query = query.filter_by(project_id=project_id)
        if student_id:
            query = query.filter_by(student_id=student_id)
        if status:
            try:
                s = SubmissionStatus(status)
                query = query.filter_by(status=s)
            except ValueError:
                pass

        total = query.count()
        submissions = query.order_by(Submission.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        return [s.to_dict() for s in submissions], total

    @staticmethod
    def update_submission(submission_id, data):
        """更新提交（仅草稿状态）"""
        submission = db.session.get(Submission, submission_id)
        if not submission:
            return None, '提交不存在'

        if submission.status != SubmissionStatus.DRAFT:
            return None, '只能编辑草稿状态的提交'

        updatable = ['title', 'content']
        for field in updatable:
            if field in data:
                setattr(submission, field, data[field])

        submission.updated_at = datetime.now()
        db.session.commit()
        return submission, None

    @staticmethod
    def delete_submission(submission_id):
        """删除提交"""
        submission = db.session.get(Submission, submission_id)
        if not submission:
            return None, '提交不存在'

        # 删除关联文件
        for f in submission.files:
            delete_file(f.file_path)

        db.session.delete(submission)
        db.session.commit()
        return True, None

    @staticmethod
    def delete_submission_file(file_id):
        """删除提交中的文件"""
        sf = db.session.get(SubmissionFile, file_id)
        if not sf:
            return None, '文件不存在'

        delete_file(sf.file_path)
        db.session.delete(sf)
        db.session.commit()
        return True, None

    @staticmethod
    def get_submission_stats(assignment_id):
        """获取作业提交统计"""
        assignment = db.session.get(Assignment, assignment_id)
        if not assignment:
            return None, '作业不存在'

        total_submissions = Submission.query.filter_by(
            assignment_id=assignment_id
        ).count()

        submitted = Submission.query.filter_by(
            assignment_id=assignment_id,
            status=SubmissionStatus.SUBMITTED,
        ).count()

        reviewed = Submission.query.filter_by(
            assignment_id=assignment_id,
            status=SubmissionStatus.REVIEWED,
        ).count()

        late = Submission.query.filter_by(
            assignment_id=assignment_id,
            is_late=True,
        ).count()

        return {
            'assignment_id': assignment_id,
            'total_submissions': total_submissions,
            'submitted_count': submitted,
            'reviewed_count': reviewed,
            'late_count': late,
        }
