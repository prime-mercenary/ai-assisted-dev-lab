# Requirements: Student Management System (SMS)

**Version:** 1.0 | **Audience:** 3rd-semester B.Tech CS students | **Build time:** about 10 hours over 2 days
**Stack:** React (JavaScript) + HTML/CSS (no UI library) + Python Flask + SQLite

> Read this file fully before you write `plan.md`. Every requirement has an ID (for example `FR-STU-01`). Reference these IDs in your plan, your commits and your tests.

---

## 1. Purpose

A college office currently tracks students, courses, attendance and marks in spreadsheets. This causes duplicate records, typing mistakes, and no way for students to see their own data. The SMS is a web application where:

- **Admin staff** manage students, courses, enrollments, attendance and marks.
- **Students** log in and see their own profile, courses, attendance and marks (read-only).

## 2. Goals and Non-Goals

**Goals**
1. A working, demo-ready web app with a React frontend talking to a Flask REST API.
2. Secure login with role-based access (admin vs student).
3. Clean, validated data entry with helpful error messages.
4. Code that is organized, readable and documented, so another student can run it from your README.

**Non-goals (do NOT build these)**
- Email or SMS sending, forgot-password by email
- Fee/payment management, timetables, hostel, library
- File uploads (photos, documents)
- Real-time features (websockets, notifications)
- Cloud deployment (optional stretch only)
- Multi-college / multi-tenant support

## 3. Users and Roles

| Role | Who | Can do |
|---|---|---|
| **Admin** | Office staff / HOD | Everything: manage students, courses, enrollments, attendance, marks, view dashboard |
| **Student** | Enrolled student | View **only their own** profile, courses, attendance, marks. Change own password |
| **Teacher** *(stretch)* | Faculty | Out of MVP. In the MVP, the admin performs attendance and marks entry. See section 10 |

Authorization is enforced **on the backend** (API returns 401/403). The frontend only hides things for convenience. Hiding a button is not security.

## 4. Priorities (MoSCoW)

| Tag | Meaning | Target |
|---|---|---|
| **Must** | App is not acceptable without it | Done by end of Day 1 + first half of Day 2 |
| **Should** | Expected in a good submission | Done by end of Day 2 |
| **Could** | Only if you finish early | Bonus |

## 5. Functional Requirements

Each requirement has acceptance criteria (AC) in *Given / When / Then* form. A requirement is done only when its AC pass **in the running app**.

### 5.1 Authentication and Authorization (AUTH)

| ID | Requirement | Pri |
|---|---|---|
| FR-AUTH-01 | User logs in with email + password | Must |
| FR-AUTH-02 | Session persists across page reload until the token expires (60 min) | Must |
| FR-AUTH-03 | User can log out; session data is cleared | Must |
| FR-AUTH-04 | Role-based access on both API and UI routes | Must |
| FR-AUTH-05 | Deactivated users cannot log in | Must |
| FR-AUTH-06 | User can change own password | Should |

**Acceptance criteria**
- **FR-AUTH-01:** Given valid credentials, when I submit the login form, then I land on `/dashboard` (admin) or `/me` (student). Given wrong email or wrong password, then I see the same message "Invalid email or password" (never reveal which part was wrong). The submit button is disabled while the request is running.
- **FR-AUTH-02:** Given I am logged in, when I refresh, then I stay logged in. Given my token expired, when I make any request, then I am sent to `/login` with the message "Session expired, please log in again".
- **FR-AUTH-03:** Given I click Logout, then the token is removed from storage and pressing Back does not show protected pages.
- **FR-AUTH-04:** Given I am a student, when I open `/students` by typing the URL, then I am redirected to `/me`. When I call an admin API with my token, then I get `403`. Given no token, protected APIs return `401`.
- **FR-AUTH-05:** Given an account with `is_active = false`, login fails with the standard invalid message and status `401`.
- **FR-AUTH-06:** Given the correct current password and a valid new password (see section 7), the password changes and old password stops working. A wrong current password returns an error on the field `current_password`.

### 5.2 Student Management (STU), Admin only

| ID | Requirement | Pri |
|---|---|---|
| FR-STU-01 | Create a student record (this also creates their login account) | Must |
| FR-STU-02 | List students with pagination (10 per page) | Must |
| FR-STU-03 | Search by name, roll number or email (case-insensitive) | Must |
| FR-STU-04 | Filter by department, semester and status | Should |
| FR-STU-05 | Sort by name, roll number or semester | Could |
| FR-STU-06 | View a student detail page (profile, courses, attendance, marks) | Must |
| FR-STU-07 | Edit a student (roll number cannot change) | Must |
| FR-STU-08 | Deactivate / reactivate a student (no hard delete) | Must |
| FR-STU-09 | Export the current filtered list as CSV | Could |

**Acceptance criteria**
- **FR-STU-01:** Given valid data, when I submit, then the student appears in the list, a login account exists with role `student`, and the response contains a one-time `temp_password` which the UI shows once in a copyable box with the warning "Shown only once". Given a duplicate roll number or email, I get a `409` and the form shows "Roll number already exists" / "Email already exists" next to the right field. Given invalid data, each bad field shows its own message (see validation rules, section 7).
- **FR-STU-02:** Given 25 students, the list shows 10 per page with "Page 1 of 3", Previous/Next buttons (disabled at the ends) and the total count.
- **FR-STU-03:** Given I type "ana" in search, then after 300 ms of no typing the list shows matches on first name, last name, roll number or email containing "ana" (any case). Search resets to page 1. Zero matches shows an empty state: "No students match your search".
- **FR-STU-04:** Filters combine with search (AND). A "Clear filters" button resets everything.
- **FR-STU-06:** Detail page shows personal info, department, semester, status badge, enrolled courses, per-course attendance % and marks (empty states if none).
- **FR-STU-07:** Roll number field is read-only on the edit form. Changing email updates the login email too. Saving shows a success toast.
- **FR-STU-08:** Given I click Deactivate, a confirm dialog appears ("Deactivate Asha Rao? She will no longer be able to log in."). After confirming, status becomes `inactive`, the student cannot log in, and their data remains. Reactivate reverses it.

### 5.3 Course Management (CRS), Admin only for writes

| ID | Requirement | Pri |
|---|---|---|
| FR-CRS-01 | Create a course (code, title, credits, department, semester, description) | Must |
| FR-CRS-02 | List, search (code/title) and filter (department, semester) courses | Must |
| FR-CRS-03 | Course detail page with the list of enrolled students | Must |
| FR-CRS-04 | Edit a course (code cannot change) | Must |
| FR-CRS-05 | Delete a course only if it has no enrollments | Should |

**Acceptance criteria**
- **FR-CRS-01:** Duplicate course code returns `409` and the form shows "Course code already exists".
- **FR-CRS-03:** Shows course info, enrollment count and a table of enrolled students (roll number, name, link to student).
- **FR-CRS-05:** Given a course with enrollments, delete returns `409` with message "Cannot delete a course that has enrolled students". The UI shows this message in a toast. Given a course without enrollments, a confirm dialog then deletes it.

### 5.4 Enrollment (ENR), Admin only

| ID | Requirement | Pri |
|---|---|---|
| FR-ENR-01 | Enroll a student in a course (from the course page) | Must |
| FR-ENR-02 | Prevent duplicate enrollment | Must |
| FR-ENR-03 | Only active students can be enrolled | Must |
| FR-ENR-04 | Unenroll a student (also removes their attendance and marks for that course) | Should |

**Acceptance criteria**
- **FR-ENR-01:** On the course detail page I pick a student (searchable dropdown or select) and click Enroll. The table updates without a full page reload.
- **FR-ENR-02:** Enrolling the same student twice returns `409` "Student is already enrolled in this course".
- **FR-ENR-03:** An inactive student returns `422` "Inactive students cannot be enrolled", and does not appear in the picker.
- **FR-ENR-04:** The confirm dialog states clearly that attendance and marks for this course will be deleted.

### 5.5 Attendance (ATT)

| ID | Requirement | Pri |
|---|---|---|
| FR-ATT-01 | Admin picks a course and a date and marks each enrolled active student Present or Absent, then saves in one action | Should |
| FR-ATT-02 | Future dates are rejected | Should |
| FR-ATT-03 | Saving again for the same course and date updates the existing records (no duplicates) | Should |
| FR-ATT-04 | Attendance summary per student per course: classes held, present, percentage, flag if below 75% | Should |

**Acceptance criteria**
- **FR-ATT-01:** All students default to Present. A "Mark all present / absent" shortcut exists. Reopening the same course and date shows the previously saved values.
- **FR-ATT-02:** The date input's `max` is today, and the API returns `422` for a future date.
- **FR-ATT-04:** Percentage = present / classes held x 100, rounded to 1 decimal. Below 75% is shown with a red "Low" badge. A course with no classes held shows "No classes yet", never `NaN` or division by zero.

### 5.6 Marks and Grades (MRK)

| ID | Requirement | Pri |
|---|---|---|
| FR-MRK-01 | Admin picks a course and enters marks per student per assessment type | Should |
| FR-MRK-02 | Obtained marks must be between 0 and max marks | Should |
| FR-MRK-03 | System computes course percentage and letter grade | Should |
| FR-MRK-04 | Student sees their own marks and grades | Should |

**Assessment types (fixed list):** `internal_1`, `internal_2`, `assignment`, `final`.

**Grade scale:**

| Percentage | Grade | Grade points |
|---|---|---|
| 90-100 | O | 10 |
| 80-89.99 | A+ | 9 |
| 70-79.99 | A | 8 |
| 60-69.99 | B+ | 7 |
| 50-59.99 | B | 6 |
| 40-49.99 | C | 5 |
| below 40 | F | 0 |

**Computation:** `course_percentage = sum(obtained) / sum(max) x 100` over the assessments that have been entered for that student and course. No marks entered means percentage and grade are `null`, displayed as "-".

### 5.7 Student Portal (PRT)

| ID | Requirement | Pri |
|---|---|---|
| FR-PRT-01 | Student sees own profile (read-only) | Must |
| FR-PRT-02 | Student sees own enrolled courses | Must |
| FR-PRT-03 | Student sees own attendance summary | Should |
| FR-PRT-04 | Student sees own marks and grades | Should |
| FR-PRT-05 | A student can never read another student's data | Must |

**AC FR-PRT-05:** Student A requests `/api/v1/students/<B's id>` and gets `403`. The portal uses `/api/v1/me/...` endpoints only, which derive the student from the token, never from a client-supplied id.

### 5.8 Dashboard (DSH), Admin only

| ID | Requirement | Pri |
|---|---|---|
| FR-DSH-01 | Stat cards: active students, courses, enrollments, departments | Must |
| FR-DSH-02 | Students-per-department bars (plain CSS, no chart library) | Could |
| FR-DSH-03 | "Recently added students" (latest 5) | Should |

## 6. Business Rules

| # | Rule |
|---|---|
| BR-1 | Email is unique across all users. Roll number is unique across students. Course code is unique. |
| BR-2 | A student can be enrolled in a given course at most once. |
| BR-3 | Roll number and course code never change after creation. |
| BR-4 | Students are never hard-deleted. Deactivation keeps history. |
| BR-5 | Only active students can log in, be enrolled, or appear in attendance and marks rosters. |
| BR-6 | Attendance is one record per student per course per date. |
| BR-7 | Marks are one record per student per course per assessment type. |
| BR-8 | Attendance below 75% is flagged "Low". |
| BR-9 | Passwords are hashed. Plain-text passwords are never stored or logged. |

## 7. Validation Rules (frontend AND backend must both enforce)

| Field | Rule | Message |
|---|---|---|
| email | Required, valid format, max 120 chars | "Enter a valid email address" |
| password (new) | Min 8 chars, at least 1 letter and 1 number | "Password must be 8+ characters with a letter and a number" |
| roll_number | Required, 6-15 chars, uppercase letters and digits only | "Roll number must be 6-15 characters (A-Z, 0-9)" |
| first_name / last_name | Required, 1-50 chars, letters, spaces, hyphens, apostrophes, dots | "Enter a valid name" |
| dob | Required, valid date, age between 16 and 60 | "Date of birth must give an age between 16 and 60" |
| gender | One of `male`, `female`, `other` | "Select a gender" |
| phone | Optional, exactly 10 digits, first digit 6-9 | "Enter a 10-digit mobile number" |
| address | Optional, max 255 chars | "Address is too long" |
| department_id | Required, must exist | "Select a department" |
| semester | Integer 1-8 | "Semester must be between 1 and 8" |
| admission_year | Integer, from 2000 to current year | "Enter a valid admission year" |
| course code | Required, 2-4 letters + 3 digits (for example `CS301`) | "Code looks like CS301" |
| course title | Required, 3-100 chars | "Title must be 3-100 characters" |
| credits | Integer 1-6 | "Credits must be between 1 and 6" |
| max_marks | Integer, greater than 0, at most 100 | "Max marks must be 1-100" |
| obtained_marks | Number, 0 to max_marks | "Marks must be between 0 and {max}" |

The **backend is the source of truth**: it must reject bad data even if the frontend lets it through. The frontend validates too, for a better user experience.

## 8. Non-Functional Requirements

| Area | Requirement |
|---|---|
| **Security** | Passwords hashed (Werkzeug). JWT for auth. No secrets committed (use `.env`, ship `.env.example`). Use the ORM, never string-built SQL. CORS limited to the frontend origin. No stack traces in API responses. |
| **Usability** | Every list has loading, empty and error states. Every destructive action has a confirmation dialog. Forms show field-level errors. Success and failure toasts. |
| **Responsive** | Usable from 360 px (phone) to 1440 px (desktop). No horizontal page scroll (tables may scroll inside their own container). |
| **Accessibility** | Every input has a visible `<label>`. Keyboard operable. Visible focus outline. Colour is not the only status indicator. Contrast at least 4.5:1 for text. |
| **Performance** | List endpoints respond in under 500 ms with 1000 students. Never load all rows when paginating. |
| **Reliability** | Consistent JSON error format. Unknown routes return JSON 404. Server errors return a generic 500 message and are logged server-side. |
| **Maintainability** | Follow the structure in `frontend-guidelines.md` and `backend-guidelines.md`. No file over about 250 lines. No dead code or commented-out blocks. |
| **Testing** | At least 15 backend tests (pytest) covering auth, authorization, validation and the main flows. Manual test checklist completed (`testing-and-acceptance.md`). |
| **Compatibility** | Latest Chrome, Edge and Firefox. |
| **Data** | Seed script creates 5 departments, 1 admin, 30 students, 10 courses, enrollments, 4 weeks of attendance and sample marks. Re-runnable (resets the DB). |

## 9. Constraints and Assumptions

- Local development only. Free tools only. No paid APIs.
- Stack is fixed: React (Vite, JavaScript), plain CSS, Flask, SQLite via SQLAlchemy.
- Frontend UI libraries (Bootstrap, MUI, Tailwind and similar) are **not** allowed. Hand-written CSS is part of the learning goal.
- One college, one admin account is enough (more can be added via the seed).
- Dates use `YYYY-MM-DD`, timestamps are UTC ISO 8601, JSON keys are `snake_case` on both sides.
- AI tools are encouraged, but you must be able to explain every line you commit (see `ai-workflow-guide.md`).

## 10. Stretch Goals (only after all Must and Should items pass)

1. **Teacher role:** add `teacher_id` to `courses`; teachers see only their courses and can mark attendance and enter marks for them.
2. CSV export of students (FR-STU-09) and a marks report.
3. Printable report card page for a student (`window.print()` with print CSS).
4. Dark mode using CSS variables.
5. Students-per-department bar chart (FR-DSH-02).
6. Sync search, filter and page state to the URL query string.
7. Flask-Migrate for schema migrations.
8. Deploy: backend on Render/PythonAnywhere, frontend on Netlify/Vercel.

## 11. Glossary

| Term | Meaning |
|---|---|
| Enrollment | The link between one student and one course |
| Roster | The list of active students enrolled in a course, shown when marking attendance or marks |
| Soft delete / deactivate | Marking a record inactive instead of removing it |
| JWT | JSON Web Token, a signed token the client sends in the `Authorization: Bearer ...` header |
| Vertical slice | One feature built end to end (database to API to UI) before starting the next |
| Definition of Done | The checklist a feature must pass before you call it finished |

## 12. Deliverables

1. GitHub repository with `frontend/`, `backend/`, `docs/`, `AGENTS.md`, `plan.md`, and a root `README.md`.
2. `plan.md` written **before** coding and updated as you go (tick items, note changes).
3. README with setup steps, demo credentials, feature list and 4+ screenshots.
4. Seeded database so the app is demo-ready in one command.
5. Backend tests passing with `pytest`.
6. A 5-minute live demo following the script in `testing-and-acceptance.md`.

## 13. Related Documents

| Doc | Purpose |
|---|---|
| [api-spec.md](api-spec.md) | Every endpoint, request and response |
| [database-schema.md](database-schema.md) | Tables, columns, constraints, seed data |
| [ui-ux-spec.md](ui-ux-spec.md) | Pages, routes, wireframes, design tokens |
| [frontend-guidelines.md](frontend-guidelines.md) | React and CSS standards |
| [backend-guidelines.md](backend-guidelines.md) | Flask standards |
| [ai-workflow-guide.md](ai-workflow-guide.md) | How to plan and prompt |
| [setup-guide.md](setup-guide.md) | Install and run |
| [testing-and-acceptance.md](testing-and-acceptance.md) | Test checklist, demo script, rubric |
