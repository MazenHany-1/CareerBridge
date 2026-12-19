# CareerBridge – UI and Routing Repair

## What was updated
- Rebuilt the Student dashboard with application, opportunity, CV and profile summaries plus working quick links.
- Rebuilt the Employer dashboard with opportunity/application metrics and quick links.
- Added shared responsive dashboard styling.
- Added Student Profile, Company Profile, Employer Approval, Management and Notifications shortcuts to the navigation.
- Added CSRF hidden fields to every POST form that was missing one, including Admin user-status and category/skill actions.
- Corrected stale endpoint names in legacy opportunity/application templates.
- Added branded 400/401/403/404/500 error pages instead of raw server error pages.

## Important environment setup
1. Copy `.env.example` to `.env`.
2. Set `SECRET_KEY` to a private random value and enter the correct MySQL credentials.
3. Do not commit or share `.env`.
4. Activate your virtual environment and install dependencies:
   `python -m pip install -r requirements.txt`
5. Start the app from the CareerBridge folder:
   `python -m src.app`

## Validation performed on this package
- Python source syntax compilation: passed (`python -m compileall -q src tests`).
- Jinja template compilation: passed for all templates.
- Template endpoint reference audit: no unresolved `url_for()` endpoint names found.
- POST form CSRF audit: no POST form missing a CSRF token found.
- Full pytest execution could not be run in the packaging environment because Flask dependencies were unavailable and package installation was blocked by network access. Run `python -m pytest -v` in the project's configured virtual environment before deployment.

## Notes
The package intentionally excludes `.env`, `.git`, local uploaded CV files, Python caches, and backup copies. Your original database and local uploads are not included or changed.
