"""课程服务"""

from datetime import datetime

from models.database import db
from models.user import User, UserRole
from models.semester import Semester
from models.course import Course, CourseEnrollment


class CourseService:
    """课程业务逻辑"""

    # ==================== 学期管理 ====================

    @staticmethod
    def create_semester(data):
        """创建学期"""
        semester = Semester(
            name=data['name'],
            academic_year=data['academic_year'],
            term_order=data['term_order'],
            start_date=data['start_date'],
            end_date=data['end_date'],
        )
        db.session.add(semester)
        db.session.commit()
        return semester, None

    @staticmethod
    def get_semesters(page=1, page_size=20):
        """获取学期列表"""
        query = Semester.query.order_by(Semester.start_date.desc())
        total = query.count()
        semesters = query.offset((page - 1) * page_size).limit(page_size).all()
        return [s.to_dict() for s in semesters], total

    @staticmethod
    def get_semester_by_id(semester_id):
        """根据ID获取学期"""
        return db.session.get(Semester, semester_id)

    @staticmethod
    def update_semester(semester_id, data):
        """更新学期"""
        semester = db.session.get(Semester, semester_id)
        if not semester:
            return None, '学期不存在'

        updatable = ['name', 'academic_year', 'term_order', 'start_date', 'end_date', 'is_current']
        for field in updatable:
            if field in data:
                setattr(semester, field, data[field])

        # 如果设置为当前学期，取消其他当前学期标记
        if data.get('is_current'):
            Semester.query.filter(
                Semester.id != semester_id, Semester.is_current == True
            ).update({'is_current': False})

        semester.updated_at = datetime.now()
        db.session.commit()
        return semester, None

    @staticmethod
    def delete_semester(semester_id):
        """删除学期"""
        semester = db.session.get(Semester, semester_id)
        if not semester:
            return None, '学期不存在'

        if semester.courses.count() > 0:
            return None, '该学期下存在课程，无法删除'

        db.session.delete(semester)
        db.session.commit()
        return True, None

    # ==================== 课程管理 ====================

    @staticmethod
    def create_course(data):
        """创建课程"""
        if Course.query.filter_by(code=data['code']).first():
            return None, '课程代码已存在'

        semester = db.session.get(Semester, data['semester_id'])
        if not semester:
            return None, '学期不存在'

        teacher = db.session.get(User, data['teacher_id'])
        if not teacher or teacher.role != UserRole.TEACHER:
            return None, '教师不存在或角色不正确'

        course = Course(
            name=data['name'],
            code=data['code'],
            description=data.get('description'),
            semester_id=data['semester_id'],
            teacher_id=data['teacher_id'],
            credits=data.get('credits', 0.0),
            max_students=data.get('max_students', 0),
        )
        db.session.add(course)
        db.session.commit()
        return course, None

    @staticmethod
    def get_courses(semester_id=None, teacher_id=None, keyword=None, page=1, page_size=20):
        """获取课程列表"""
        query = Course.query.filter_by(is_active=True)

        if semester_id:
            query = query.filter_by(semester_id=semester_id)
        if teacher_id:
            query = query.filter_by(teacher_id=teacher_id)
        if keyword:
            keyword_filter = f'%{keyword}%'
            query = query.filter(
                db.or_(
                    Course.name.like(keyword_filter),
                    Course.code.like(keyword_filter),
                )
            )

        total = query.count()
        courses = query.order_by(Course.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        return [c.to_dict() for c in courses], total

    @staticmethod
    def get_course_by_id(course_id):
        """根据ID获取课程"""
        return db.session.get(Course, course_id)

    @staticmethod
    def update_course(course_id, data):
        """更新课程"""
        course = db.session.get(Course, course_id)
        if not course:
            return None, '课程不存在'

        updatable = ['name', 'description', 'credits', 'max_students', 'is_active']
        for field in updatable:
            if field in data:
                setattr(course, field, data[field])

        course.updated_at = datetime.now()
        db.session.commit()
        return course, None

    @staticmethod
    def delete_course(course_id):
        """删除课程"""
        course = db.session.get(Course, course_id)
        if not course:
            return None, '课程不存在'

        course.is_active = False
        course.updated_at = datetime.now()
        db.session.commit()
        return True, None

    # ==================== 选课管理 ====================

    @staticmethod
    def enroll_student(course_id, student_id):
        """学生选课"""
        course = db.session.get(Course, course_id)
        if not course or not course.is_active:
            return None, '课程不存在或已关闭'

        student = db.session.get(User, student_id)
        if not student or student.role != UserRole.STUDENT:
            return None, '学生不存在或角色不正确'

        existing = CourseEnrollment.query.filter_by(
            course_id=course_id, student_id=student_id
        ).first()
        if existing:
            if existing.is_active:
                return None, '已选该课程'
            existing.is_active = True
            db.session.commit()
            return existing, None

        # 检查人数限制
        if course.max_students > 0:
            current_count = CourseEnrollment.query.filter_by(
                course_id=course_id, is_active=True
            ).count()
            if current_count >= course.max_students:
                return None, '课程人数已满'

        enrollment = CourseEnrollment(course_id=course_id, student_id=student_id)
        db.session.add(enrollment)
        db.session.commit()
        return enrollment, None

    @staticmethod
    def unenroll_student(course_id, student_id):
        """退选课程"""
        enrollment = CourseEnrollment.query.filter_by(
            course_id=course_id, student_id=student_id, is_active=True
        ).first()
        if not enrollment:
            return None, '未选该课程'

        enrollment.is_active = False
        db.session.commit()
        return True, None

    @staticmethod
    def get_course_students(course_id, page=1, page_size=50):
        """获取课程学生列表"""
        query = CourseEnrollment.query.filter_by(course_id=course_id, is_active=True)
        total = query.count()
        enrollments = query.offset((page - 1) * page_size).limit(page_size).all()
        return [e.to_dict() for e in enrollments], total

    @staticmethod
    def get_student_courses(student_id, page=1, page_size=20):
        """获取学生的课程列表"""
        enrollments = CourseEnrollment.query.filter_by(
            student_id=student_id, is_active=True
        ).all()
        course_ids = [e.course_id for e in enrollments]

        query = Course.query.filter(Course.id.in_(course_ids), Course.is_active == True)
        total = query.count()
        courses = query.order_by(Course.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        return [c.to_dict() for c in courses], total

    @staticmethod
    def get_teacher_courses(teacher_id, page=1, page_size=20):
        """获取教师的课程列表"""
        query = Course.query.filter_by(teacher_id=teacher_id, is_active=True)
        total = query.count()
        courses = query.order_by(Course.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        return [c.to_dict() for c in courses], total
