from enum import Enum


class UserRole(Enum):
    STUDENT = "STUDENT"
    EMPLOYER = "EMPLOYER"
    ADMIN = "ADMIN"


class AccountStatus(Enum):
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"


class VerificationStatus(Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class ApplicationStatus(Enum):
    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    WITHDRAWN = "WITHDRAWN"


class OpportunityType(Enum):
    JOB = "JOB"
    INTERNSHIP = "INTERNSHIP"


class OpportunityStatus(Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"


class NotificationType(Enum):
    APPLICATION_UPDATE = "APPLICATION_UPDATE"
    MESSAGE = "MESSAGE"
    ANNOUNCEMENT = "ANNOUNCEMENT"