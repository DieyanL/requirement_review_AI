"""数据模型包"""

from .user import User, UserRole
from .semester import Semester
from .course import Course, CourseEnrollment
from .project import Project, FeaturePoint, InnovationPoint, ProjectFeature, ProjectInnovation
from .assignment import Assignment, AssignmentType
from .submission import Submission, SubmissionFile, SubmissionStatus
from .review import Review, ReviewComment
from .group import Group, GroupMember, GroupRole
from .score import (
    Score, ScoreType, GroupLeaderScore,
    PeerReview, TeacherScore, FinalScore
)
from .notification import Notification, NotificationType
from .ai_review import (
    AIReviewConfig, AIRubricItem, AIReviewResult,
    AIReviewDetail, AIReviewStatus
)

__all__ = [
    'User', 'UserRole',
    'Semester',
    'Course', 'CourseEnrollment',
    'Project', 'FeaturePoint', 'InnovationPoint',
    'ProjectFeature', 'ProjectInnovation',
    'Assignment', 'AssignmentType',
    'Submission', 'SubmissionFile', 'SubmissionStatus',
    'Review', 'ReviewComment',
    'Group', 'GroupMember', 'GroupRole',
    'Score', 'ScoreType', 'GroupLeaderScore',
    'PeerReview', 'TeacherScore', 'FinalScore',
    'Notification', 'NotificationType',
    'AIReviewConfig', 'AIRubricItem', 'AIReviewResult',
    'AIReviewDetail', 'AIReviewStatus',
]
