
from src.app import app
from src.models.user import User
from src.models.employer_profile import EmployerProfile
from src.models.opportunity import Opportunity
from src.models.application import Application
from src.models.enums import UserRole, VerificationStatus, OpportunityType

with app.app_context():

    total_students = User.query.filter_by(
        role=UserRole.STUDENT
    ).count()

    total_employers = User.query.filter_by(
        role=UserRole.EMPLOYER
    ).count()

    total_users = User.query.filter(
        User.role.in_([UserRole.STUDENT, UserRole.EMPLOYER])
    ).count()

    pending_companies = EmployerProfile.query.filter_by(
        verification_status=VerificationStatus.PENDING
    ).count()

    total_opportunities = Opportunity.query.count()

    total_jobs = Opportunity.query.filter_by(
        type=OpportunityType.JOB
    ).count()

    total_internships = Opportunity.query.filter_by(
        type=OpportunityType.INTERNSHIP
    ).count()

    total_applications = Application.query.count()

    print("\n========== DASHBOARD STATISTICS ==========")
    print("Total Users:", total_users)
    print("Total Students:", total_students)
    print("Total Employers:", total_employers)
    print("Pending Companies:", pending_companies)
    print("Total Opportunities:", total_opportunities)
    print("Job Vacancies:", total_jobs)
    print("Internships:", total_internships)
    print("Total Applications:", total_applications)

    print("\n========== VALIDATION ==========")
    print(
        "Users Check:",
        "PASS" if total_users == total_students + total_employers else "FAIL"
    )

    print(
        "Opportunities Check:",
        "PASS" if total_opportunities == total_jobs + total_internships else "CHECK"
    )

    print("==========================================")
