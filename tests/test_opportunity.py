from werkzeug.datastructures import MultiDict

from src.extensions import db
from src.models.opportunity import Opportunity
from src.models.enums import OpportunityStatus
from src.controllers.opportunity_controller import OpportunityController


def opportunity_form(title="Python Developer"):
    return MultiDict([
        ("title", title),
        ("description", "Develop Python applications"),
        ("requirements", "Python knowledge"),
        ("location", "Cairo"),
        ("type", "JOB"),
        ("category_id", "1"),
        ("duration", "3 months"),
        ("deadline", "2027-01-31"),
    ])


def test_create_opportunity(company, category):
    success, message = OpportunityController.save_opportunity(
        company.company_id,
        opportunity_form()
    )

    assert success is True

    opportunity = Opportunity.query.first()

    assert opportunity is not None
    assert opportunity.title == "Python Developer"
    assert opportunity.company_id == company.company_id
    assert opportunity.status == OpportunityStatus.OPEN


def test_edit_opportunity(company, category):
    success, _ = OpportunityController.save_opportunity(
        company.company_id,
        opportunity_form()
    )
    assert success is True

    opportunity = Opportunity.query.first()

    updated_form = opportunity_form("Senior Python Developer")

    success, message = OpportunityController.save_opportunity(
        company.company_id,
        updated_form,
        opportunity.opportunity_id
    )

    assert success is True

    db.session.refresh(opportunity)

    assert opportunity.title == "Senior Python Developer"


def test_close_opportunity(company, category):
    success, _ = OpportunityController.save_opportunity(
        company.company_id,
        opportunity_form()
    )
    assert success is True

    opportunity = Opportunity.query.first()

    success, message = OpportunityController.close_opportunity(
        company.company_id,
        opportunity.opportunity_id
    )

    assert success is True

    db.session.refresh(opportunity)

    assert opportunity.status == OpportunityStatus.CLOSED


def test_company_cannot_edit_another_company_opportunity(
    company,
    other_company,
    category
):
    success, _ = OpportunityController.save_opportunity(
        company.company_id,
        opportunity_form()
    )
    assert success is True

    opportunity = Opportunity.query.first()

    success, message = OpportunityController.save_opportunity(
        other_company.company_id,
        opportunity_form("Unauthorized Edit"),
        opportunity.opportunity_id
    )

    assert success is False

    db.session.refresh(opportunity)

    assert opportunity.title == "Python Developer"


def test_company_cannot_close_another_company_opportunity(
    company,
    other_company,
    category
):
    success, _ = OpportunityController.save_opportunity(
        company.company_id,
        opportunity_form()
    )
    assert success is True

    opportunity = Opportunity.query.first()

    success, message = OpportunityController.close_opportunity(
        other_company.company_id,
        opportunity.opportunity_id
    )

    assert success is False

    db.session.refresh(opportunity)

    assert opportunity.status == OpportunityStatus.OPEN


def test_closed_opportunity_cannot_be_edited(company, category):
    success, _ = OpportunityController.save_opportunity(
        company.company_id,
        opportunity_form()
    )
    assert success is True

    opportunity = Opportunity.query.first()

    CV_ID = opportunity.opportunity_id

    success, _ = OpportunityController.close_opportunity(
        company.company_id,
        CV_ID
    )
    assert success is True

    success, message = OpportunityController.save_opportunity(
        company.company_id,
        opportunity_form("Changed Title"),
        CV_ID
    )

    assert success is False
    assert "Closed" in message

def test_create_internship(company, category):
    form = opportunity_form()
    form["type"] = "INTERNSHIP"
    form["duration"] = "3 months"

    success, message = OpportunityController.save_opportunity(
        company.company_id,
        form
    )

    assert success is True

    internship = Opportunity.query.first()

    assert internship.type.name == "INTERNSHIP"
    assert internship.duration == "3 months"


def test_internship_requires_duration(company, category):
    form = opportunity_form()
    form["type"] = "INTERNSHIP"
    form["duration"] = ""

    success, message = OpportunityController.save_opportunity(
        company.company_id,
        form
    )

    assert success is False
    assert "Duration" in message


def test_opportunity_requires_deadline(company, category):
    form = opportunity_form()
    form["deadline"] = ""

    success, message = OpportunityController.save_opportunity(
        company.company_id,
        form
    )

    assert success is False
    assert "Deadline" in message


def test_opportunity_requires_requirements(company, category):
    form = opportunity_form()
    form["requirements"] = ""

    success, message = OpportunityController.save_opportunity(
        company.company_id,
        form
    )

    assert success is False
    assert "Requirements" in message


def test_job_requires_description(company, category):
    form = opportunity_form()
    form["description"] = ""

    success, message = OpportunityController.save_opportunity(
        company.company_id,
        form
    )

    assert success is False
    assert "Description" in message


def test_job_does_not_store_duration(company, category):
    form = opportunity_form()
    form["duration"] = "3 months"

    success, message = OpportunityController.save_opportunity(
        company.company_id,
        form
    )

    assert success is True

    job = Opportunity.query.first()

    assert job.type.name == "JOB"
    assert job.duration is None
