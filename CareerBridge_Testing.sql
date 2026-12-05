
-- ==========================================
-- CareerBridge Database Setup
-- ==========================================

CREATE DATABASE IF NOT EXISTS careerbridge_db;

USE careerbridge_db;

-- Create Database User
CREATE USER IF NOT EXISTS
'careerbridge_user'@'127.0.0.1'
IDENTIFIED BY 'YOUR_PASSWORD';

-- Grant Permissions
GRANT ALL PRIVILEGES ON careerbridge_db.*
TO 'careerbridge_user'@'127.0.0.1';

FLUSH PRIVILEGES;

-- Verify Database
SHOW DATABASES;

-- Select Database
USE careerbridge_db;

-- Show Existing Tables
SHOW TABLES;

-- Verify User Permissions
SHOW GRANTS FOR 'careerbridge_user'@'127.0.0.1';




SHOW GRANTS FOR 'careerbridge_user'@'localhost';

ALTER USER 'careerbridge_user'@'localhost'
IDENTIFIED BY 'asdasd01129107071';

ALTER USER 'careerbridge_user'@'127.0.0.1'
IDENTIFIED BY 'asdasd01129107071';

FLUSH PRIVILEGES;


SELECT * FROM user;



DESCRIBE user;
DESCRIBE student;
DESCRIBE company;
DESCRIBE cv;
DESCRIBE category;
DESCRIBE skill;
DESCRIBE student_skill;
DESCRIBE opportunity;
DESCRIBE opportunity_skill;
DESCRIBE application;
DESCRIBE notification;
DESCRIBE message;


# Useres INFO
SELECT
    user_id,
    name,
    email,
    role,
    account_status
FROM user;



#Students

SELECT
    user_id,
    name,
    email,
    account_status
FROM user
WHERE role = 'STUDENT';



# Company / Empolyer
SELECT
    user_id,
    name,
    email,
    account_status
FROM user
WHERE role = 'EMPLOYER';

# ADMIN
SELECT *
FROM user
WHERE role = 'ADMIN';


#SHOW SUSPEND
SELECT
    user_id,
    name,
    email,
    role,
    account_status
FROM user
WHERE account_status = 'SUSPENDED';




SELECT *
FROM company;


# COMPANY INFO
SELECT
    c.company_id,
    c.company_name,
    c.verification_status,
    u.name,
    u.email
FROM company c
JOIN user u
ON c.user_id = u.user_id;


SELECT *
FROM application;



SELECT
    a.application_id,
    u.name AS student_name,
    u.email,
    a.opportunity_id,
    a.status,
    a.submitted_at
FROM application a
JOIN student s
    ON a.student_id = s.student_id
JOIN user u
    ON s.user_id = u.user_id;

# APP UNDER_REVIEW
SELECT *
FROM application
WHERE status IN ('SUBMITTED', 'UNDER_REVIEW');



SELECT
    n.notification_id,
    u.name,
    u.email,
    n.message,
    n.notification_type,
    n.created_at,
    n.read_at
FROM notification n
JOIN user u
ON n.user_id = u.user_id
ORDER BY n.created_at DESC;


#SHOW TOTAL USER
SELECT COUNT(*) AS total_users
FROM user;

SELECT COUNT(*) AS total_students
FROM student;

SELECT COUNT(*) AS total_companies
FROM company;

SELECT COUNT(*) AS total_opportunities
FROM opportunity;

SELECT COUNT(*) AS total_applications
FROM application;

SELECT COUNT(*) AS total_notifications
FROM notification;

