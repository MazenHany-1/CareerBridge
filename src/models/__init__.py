from src.extensions import db

from src.models.enums import (
    UserRole,
    AccountStatus,
    VerificationStatus,
    ApplicationStatus,
    OpportunityType,
    OpportunityStatus,
    NotificationType,
)

from src.models.user import User
from src.models.student_profile import StudentProfile
from src.models.employer_profile import EmployerProfile
from src.models.cv import CV
from src.models.opportunity import Opportunity
from src.models.application import Application
from src.models.category import Category
from src.models.skill import Skill
from src.models.student_skill import StudentSkill
from src.models.opportunity_skill import OpportunitySkill
from src.models.notification import Notification
from src.models.message import Message
