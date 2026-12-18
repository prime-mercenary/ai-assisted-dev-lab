# Database Schema

Database: SQLite file at `backend/instance/sms.db`, managed through Flask-SQLAlchemy models. Tables are created with `db.create_all()`.

## 1. Entity Relationship Overview

```
departments 1 ──< students >── 1 users
     │                │
     │                └──< enrollments >── courses >── 1 departments
     │                          │
     │                          ├──< attendance
     │                          └──< marks
```

- One **user** has at most one **student** (admin users have none).
- A **student** and a **course** each belong to one **department**.
- An **enrollment** links one student and one course. Attendance and marks hang off the enrollment, which is why unenrolling cascades to them.

## 2. Tables

### `users`
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, autoincrement |
| email | VARCHAR(120) | NOT NULL, UNIQUE (store lower-case) |
| password_hash | VARCHAR(255) | NOT NULL |
| role | VARCHAR(10) | NOT NULL, CHECK in (`admin`, `student`, `teacher`) |
| display_name | VARCHAR(100) | NOT NULL |
| is_active | BOOLEAN | NOT NULL, default true |
| created_at | DATETIME | NOT NULL, default now (UTC) |

### `departments`
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK |
| code | VARCHAR(10) | NOT NULL, UNIQUE |
| name | VARCHAR(100) | NOT NULL |

### `students`
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK |
| user_id | INTEGER | NOT NULL, UNIQUE, FK to `users.id` |
| roll_number | VARCHAR(15) | NOT NULL, UNIQUE |
| first_name | VARCHAR(50) | NOT NULL |
| last_name | VARCHAR(50) | NOT NULL |
| dob | DATE | NOT NULL |
| gender | VARCHAR(10) | NOT NULL, CHECK in (`male`, `female`, `other`) |
| phone | VARCHAR(10) | NULL |
| address | VARCHAR(255) | NULL |
| department_id | INTEGER | NOT NULL, FK to `departments.id` |
| semester | INTEGER | NOT NULL, CHECK 1 to 8 |
| admission_year | INTEGER | NOT NULL |
| status | VARCHAR(10) | NOT NULL, default `active`, CHECK in (`active`, `inactive`) |
| created_at | DATETIME | NOT NULL |
| updated_at | DATETIME | NOT NULL |

Indexes: `roll_number`, `department_id`, `status` (frequent filters).

### `courses`
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK |
| code | VARCHAR(10) | NOT NULL, UNIQUE |
| title | VARCHAR(100) | NOT NULL |
| credits | INTEGER | NOT NULL, CHECK 1 to 6 |
| semester | INTEGER | NOT NULL, CHECK 1 to 8 |
| description | VARCHAR(500) | NULL |
| department_id | INTEGER | NOT NULL, FK to `departments.id` |

*(Stretch: add `teacher_id INTEGER NULL FK users.id` for the Teacher role.)*

### `enrollments`
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK |
| student_id | INTEGER | NOT NULL, FK to `students.id` |
| course_id | INTEGER | NOT NULL, FK to `courses.id` |
| enrolled_on | DATE | NOT NULL, default today |
| | | **UNIQUE (student_id, course_id)** |

### `attendance`
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK |
| enrollment_id | INTEGER | NOT NULL, FK to `enrollments.id`, ON DELETE CASCADE |
| date | DATE | NOT NULL |
| status | VARCHAR(10) | NOT NULL, CHECK in (`present`, `absent`) |
| | | **UNIQUE (enrollment_id, date)** |

### `marks`
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK |
| enrollment_id | INTEGER | NOT NULL, FK to `enrollments.id`, ON DELETE CASCADE |
| exam_type | VARCHAR(15) | NOT NULL, CHECK in (`internal_1`, `internal_2`, `assignment`, `final`) |
| max_marks | INTEGER | NOT NULL, CHECK 1 to 100 |
| obtained_marks | NUMERIC(5,2) | NOT NULL, CHECK 0 <= obtained <= max_marks |
| | | **UNIQUE (enrollment_id, exam_type)** |

> SQLite does not enforce foreign keys unless you turn them on. Enable with `PRAGMA foreign_keys=ON` on each connection (an SQLAlchemy `event.listens_for(Engine, "connect")` hook), or delete children explicitly in the service. Use SQLAlchemy `cascade="all, delete-orphan"` on the relationship so cascades work either way.

## 3. Derived Values (never stored)

| Value | Formula |
|---|---|
| Attendance % per course | `present_count / classes_held * 100`, where `classes_held` = number of attendance rows for the enrollment |
| Low attendance | `percentage < 75` |
| Course percentage | `sum(obtained) / sum(max) * 100` over entered assessments |
| Letter grade, points | See grade table in `requirements.md` section 5.6 |

## 4. Seed Data (`backend/seed.py`)

Running `python seed.py` **drops and recreates** all tables, then inserts:

| Item | Count / content |
|---|---|
| Departments | CSE (Computer Science and Engineering), ISE (Information Science and Engineering), ECE (Electronics and Communication), ME (Mechanical), CE (Civil) |
| Admin | `admin@sms.test` / `Admin@123` |
| Students | 30, names from a hard-coded list, roll numbers like `CS2401`, `IS2402`, spread across departments and semesters 1-6, emails `<firstname>.<lastname>@sms.test`, all with password `Student@123`. Include **2 inactive** students |
| Courses | 10 (for example `CS301 Data Structures`, `CS302 Database Systems`, `MA201 Discrete Mathematics`, `EC201 Digital Electronics`), credits 2-4 |
| Enrollments | Each active student enrolled in 3-5 courses of their department/semester (deterministic: use a fixed `random.seed(42)`) |
| Attendance | 4 weeks of classes (about 12 dates, weekdays only) per enrollment; make a few students fall below 75% so the "Low" badge is visible |
| Marks | `internal_1` for all enrollments; `internal_2` for about half; vary scores so several grades appear |

**Demo logins (development only):**

| Role | Email | Password |
|---|---|---|
| Admin | `admin@sms.test` | `Admin@123` |
| Student | `asha.rao@sms.test` (first seeded student, adjust to your list) | `Student@123` |

These credentials exist only in seed data for local demos. Never reuse them anywhere real.

## 5. Common Queries (use the ORM, shown as plain SQL for understanding)

```sql
-- students of a course
SELECT s.* FROM students s
JOIN enrollments e ON e.student_id = s.id
WHERE e.course_id = :course_id AND s.status = 'active';

-- attendance % per course for one student
SELECT c.code,
       COUNT(a.id) AS classes_held,
       SUM(CASE WHEN a.status = 'present' THEN 1 ELSE 0 END) AS present
FROM enrollments e
JOIN courses c ON c.id = e.course_id
LEFT JOIN attendance a ON a.enrollment_id = e.id
WHERE e.student_id = :student_id
GROUP BY c.id;

-- students per department (dashboard)
SELECT d.code, COUNT(s.id)
FROM departments d LEFT JOIN students s ON s.department_id = d.id AND s.status = 'active'
GROUP BY d.id;
```
