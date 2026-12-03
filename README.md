# CareerBridge – Internship and Career Portal

## 1. Project Overview
CareerBridge is a web application that connects students with employers and provides a platform for discovering and applying to job and internship opportunities.

The system supports student profiles, CV management, opportunity management, applications, messaging, notifications, and administrator management.

## 2. Technologies
- Python
- Flask
- Flask-SQLAlchemy
- MySQL
- PyMySQL
- HTML
- CSS
- JavaScript

## 3. Architecture
The project follows the Model–View–Controller (MVC) architecture:

- **Models:** Represent database entities and relationships.
- **Views:** Handle routes through Flask Blueprints and display HTML templates.
- **Controllers:** Handle application logic and connect Views with Models.

## 4. Project Structure

```text
CareerBridge/
├── docs/
├── deployment/
├── tests/
├── src/
│   ├── models/
│   ├── controllers/
│   ├── views/
│   ├── templates/
│   ├── static/
│   ├── utils/
│   ├── uploads/
│   ├── app.py
│   ├── config.py
│   └── extensions.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 5. Prerequisites
Before running the project, install:

- Python 3.10 or later
- MySQL Server
- Git

## 6. Installation and Setup

### Step 1: Clone the Repository

```bash
git clone <https://github.com/MazenHany-1/careerBridge>
cd careerBridge
```

### Step 2: Create and Activate a Virtual Environment

```bash
python -m venv venv
source venv/Scripts/activate
```

For Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Create the MySQL Database

Open MySQL and execute:

```sql
CREATE DATABASE careerbridge_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

### Step 5: Configure Environment Variables

Create a local `.env` file in the project root by copying `.env.example`.

Update the values according to your local MySQL configuration:

```env
SECRET_KEY=your_secret_key

DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=careerbridge_db
DB_USER=root
DB_PASSWORD=your_mysql_password

UPLOAD_FOLDER=src/uploads
MAX_CONTENT_LENGTH=5242880
```

**Important:** Never commit or upload the `.env` file to GitHub.

### Step 6: Run the Application

```bash
python -m src.app
```

Open the application at:

```text
http://127.0.0.1:5000
```

Database connectivity can be checked at:

```text
http://127.0.0.1:5000/db-check
```

## 7. Team Git Workflow

Each team member should work on a separate branch.

1. Get the latest shared branch:

```bash
git checkout Radwa
git pull origin Radwa
```

2. Create a personal working branch:

```bash
git checkout -b member-name-feature
```

3. Make and test your changes.

4. Commit your work:

```bash
git add .
git commit -m "Describe your changes"
```

5. Push your branch:

```bash
git push -u origin member-name-feature
```

6. Open a Pull Request targeting the shared `Radwa` branch.

Do not push directly to another member's branch. Coordinate changes to shared Controller files before editing them.

## 8. Team Responsibilities

- **Jana:** Registration, Login/Logout, and Profile Management.
- **Radwa:** Upload/Update CV, Create Opportunity, and Edit/Close Opportunity.
- **Sama:** Search/Filter Opportunities, Apply, and View/Withdraw Applications.
- **Mazen:** Accept/Reject Applications, Employer Approval, and Admin Management.

## 9. Important Notes

- CV files support PDF and DOCX formats, with a maximum size of 5 MB.
- Each student can have one current CV. Uploading a new CV replaces the previous one.
- Uploaded CV files are stored outside the database; their file information and path are stored in the database.
- All team members should use the same agreed database schema.
- Do not commit passwords, secret keys, or uploaded CV files.

## 10. Project Status

The initial shared project structure, Flask application setup, database connection configuration, model scaffolding, Controller scaffolding, and initial View–Controller connections have been prepared.

Feature implementation, final database schema verification, and full application testing are part of the remaining development work.