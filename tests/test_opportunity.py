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