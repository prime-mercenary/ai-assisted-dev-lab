# API Specification

Base URL (dev): `http://localhost:5000/api/v1`
Format: JSON in, JSON out. `Content-Type: application/json`.
Auth: `Authorization: Bearer <access_token>` on every endpoint except `POST /auth/login`.

Legend for **Access**: `public`, `any` (any logged-in user), `admin`, `student` (student only).

## 1. Conventions

**Success**
```json
{ "data": { ... } }
```
Paginated lists:
```json
{
  "data": [ { ... }, { ... } ],
  "meta": { "page": 1, "per_page": 10, "total": 25, "pages": 3 }
}
```

**Error**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Please fix the highlighted fields",
    "details": { "email": "Enter a valid email address" }
  }
}
```
`details` is only present for `VALIDATION_ERROR` (field name to message). Other codes: `BAD_REQUEST` 400, `UNAUTHENTICATED` 401, `FORBIDDEN` 403, `NOT_FOUND` 404, `CONFLICT` 409, `SERVER_ERROR` 500.

For `409` conflicts that map to a field (duplicate email or roll number), also include `details`, for example `{ "roll_number": "Roll number already exists" }`, so the form can show it next to the field.

**Query params for lists:** `page` (default 1), `per_page` (default 10, max 50).

## 2. Auth

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/auth/login` | public | Log in |
| GET | `/auth/me` | any | Current user (used to restore session on reload) |
| POST | `/auth/change-password` | any | Change own password (Should) |

### POST `/auth/login`
Request: `{ "email": "admin@sms.test", "password": "Admin@123" }`
200:
```json
{ "data": {
    "access_token": "<jwt>",
    "user": { "id": 1, "email": "admin@sms.test", "role": "admin", "name": "Admin" }
} }
```
401: `UNAUTHENTICATED`, message "Invalid email or password" (for wrong email, wrong password and inactive account).
422: missing or malformed fields.

### GET `/auth/me`
200: `{ "data": { "id": 1, "email": "...", "role": "admin", "name": "Admin", "student_id": null } }`
For students `student_id` is their student record id.

### POST `/auth/change-password`
Request: `{ "current_password": "...", "new_password": "..." }`
200: `{ "data": { "message": "Password updated" } }`
422: `{ "current_password": "Current password is incorrect" }` or new password policy message.

## 3. Departments

| Method | Path | Access | Purpose |
|---|---|---|---|
| GET | `/departments` | any | All departments (for dropdowns, no pagination) |

200: `{ "data": [ { "id": 1, "code": "CSE", "name": "Computer Science and Engineering" } ] }`

## 4. Students (admin only)

| Method | Path | Purpose |
|---|---|---|
| GET | `/students` | List with search, filter, sort, pagination |
| POST | `/students` | Create student + login account |
| GET | `/students/<id>` | Student detail |
| PUT | `/students/<id>` | Update student |
| DELETE | `/students/<id>` | **Deactivate** (soft delete) |
| POST | `/students/<id>/reactivate` | Reactivate |
| GET | `/students/<id>/courses` | Enrolled courses of this student |
| GET | `/students/<id>/attendance-summary` | Per-course attendance summary |
| GET | `/students/<id>/marks` | Marks + grade per course |

Students calling any of these get `403`. They use `/me/*` instead (section 9).

### GET `/students`
Query: `q` (name / roll / email), `department_id`, `semester` (1-8), `status` (`active`|`inactive`), `sort` (`name`|`roll_number`|`semester`, prefix `-` for descending, default `name`), `page`, `per_page`.

Student object (list and detail):
```json
{
  "id": 12,
  "roll_number": "CS2401",
  "first_name": "Asha",
  "last_name": "Rao",
  "email": "asha.rao@sms.test",
  "dob": "2005-03-14",
  "gender": "female",
  "phone": "9876543210",
  "address": "12 MG Road, Bengaluru",
  "department": { "id": 1, "code": "CSE", "name": "Computer Science and Engineering" },
  "semester": 3,
  "admission_year": 2024,
  "status": "active",
  "created_at": "2026-12-18T08:30:00Z"
}
```

### POST `/students`
Request:
```json
{
  "roll_number": "CS2401", "first_name": "Asha", "last_name": "Rao",
  "email": "asha.rao@sms.test", "dob": "2005-03-14", "gender": "female",
  "phone": "9876543210", "address": "12 MG Road, Bengaluru",
  "department_id": 1, "semester": 3, "admission_year": 2024
}
```
201: `{ "data": { ...student object..., "temp_password": "k3Jd9xQ2a" } }`  (**only in this response**)
409: duplicate email or roll number. 422: validation.

### PUT `/students/<id>`
Same fields as create except `roll_number` (ignored/rejected). 200 returns the updated student. `409` on duplicate email.

### DELETE `/students/<id>`
200: `{ "data": { "id": 12, "status": "inactive" } }`. Also sets the linked user `is_active = false`.

### POST `/students/<id>/reactivate`
200: `{ "data": { "id": 12, "status": "active" } }`

## 5. Courses

| Method | Path | Access | Purpose |
|---|---|---|---|
| GET | `/courses` | admin | List (`q` on code/title, `department_id`, `semester`, `page`, `per_page`) |
| POST | `/courses` | admin | Create |
| GET | `/courses/<id>` | admin | Detail incl. `enrollment_count` |
| PUT | `/courses/<id>` | admin | Update (code ignored) |
| DELETE | `/courses/<id>` | admin | Delete if no enrollments, else 409 |
| GET | `/courses/<id>/students` | admin | Enrolled students (with `enrollment_id`) |

Course object:
```json
{
  "id": 4, "code": "CS301", "title": "Data Structures", "credits": 4,
  "semester": 3, "description": "Arrays, lists, trees, graphs.",
  "department": { "id": 1, "code": "CSE", "name": "..." },
  "enrollment_count": 28
}
```
Create body: `code, title, credits, department_id, semester, description?`.
`DELETE` with enrollments: `409` "Cannot delete a course that has enrolled students".

`GET /courses/<id>/students` returns a plain (non-paginated) list:
```json
{ "data": [ { "enrollment_id": 55, "student": { "id": 12, "roll_number": "CS2401", "first_name": "Asha", "last_name": "Rao" } } ] }
```

## 6. Enrollments (admin only)

| Method | Path | Purpose |
|---|---|---|
| POST | `/enrollments` | Enroll a student in a course |
| DELETE | `/enrollments/<id>` | Unenroll (also deletes attendance + marks) |

POST body: `{ "student_id": 12, "course_id": 4 }`
201: `{ "data": { "id": 55, "student_id": 12, "course_id": 4, "enrolled_on": "2026-12-18" } }`
409 "Student is already enrolled in this course". 422 "Inactive students cannot be enrolled". 404 if the student or course does not exist.

## 7. Attendance (admin only)

| Method | Path | Purpose |
|---|---|---|
| GET | `/attendance?course_id=4&date=2026-12-18` | Roster with saved status (if any) |
| PUT | `/attendance` | Save the whole roster for a course and date (upsert) |

GET 200:
```json
{ "data": [
  { "student_id": 12, "roll_number": "CS2401", "name": "Asha Rao", "status": "present" },
  { "student_id": 13, "roll_number": "CS2402", "name": "Ravi K", "status": null }
] }
```
`status` is `null` when nothing is saved yet (UI defaults it to Present).

PUT body:
```json
{ "course_id": 4, "date": "2026-12-18",
  "records": [ { "student_id": 12, "status": "present" }, { "student_id": 13, "status": "absent" } ] }
```
200: `{ "data": { "saved": 2 } }`
422: future date, invalid status (`present`|`absent`), or a `student_id` not actively enrolled in the course (nothing is saved, all-or-nothing).

## 8. Marks (admin only)

| Method | Path | Purpose |
|---|---|---|
| GET | `/marks?course_id=4` | All students of the course with their entries per assessment, plus percentage and grade |
| PUT | `/marks` | Save marks for one assessment of one course (bulk, upsert) |

GET 200:
```json
{ "data": [ {
  "student_id": 12, "roll_number": "CS2401", "name": "Asha Rao",
  "marks": { "internal_1": { "obtained": 21, "max": 25 }, "internal_2": null, "assignment": null, "final": null },
  "percentage": 84.0, "grade": "A+"
} ] }
```
`percentage` and `grade` are `null` if no marks are entered.

PUT body:
```json
{ "course_id": 4, "exam_type": "internal_1", "max_marks": 25,
  "records": [ { "student_id": 12, "obtained_marks": 21 }, { "student_id": 13, "obtained_marks": 18.5 } ] }
```
200: `{ "data": { "saved": 2 } }`. 422 if `exam_type` is not in the list, `max_marks` is outside 1-100, or any `obtained_marks` is outside 0..max (all-or-nothing, with `details` keyed `records.<index>.obtained_marks`).

## 9. Student Self-Service (`/me/*`, student only)

The student is derived from the token. No ids are accepted from the client.

| Method | Path | Purpose |
|---|---|---|
| GET | `/me/profile` | Same shape as student object |
| GET | `/me/courses` | `[ { "enrollment_id", "course": {course object} } ]` |
| GET | `/me/attendance` | Attendance summary per course |
| GET | `/me/marks` | Marks and grade per course |

**Attendance summary item** (also used by `/students/<id>/attendance-summary`):
```json
{ "course": { "id": 4, "code": "CS301", "title": "Data Structures" },
  "classes_held": 20, "present": 17, "percentage": 85.0, "is_low": false }
```
If `classes_held` is 0: `percentage` is `null`, `is_low` is `false`.

**Marks item** (also used by `/students/<id>/marks`):
```json
{ "course": { "id": 4, "code": "CS301", "title": "Data Structures" },
  "marks": { "internal_1": { "obtained": 21, "max": 25 }, "internal_2": null, "assignment": null, "final": null },
  "percentage": 84.0, "grade": "A+", "grade_points": 9 }
```

## 10. Dashboard (admin only)

### GET `/dashboard/stats`
```json
{ "data": {
  "total_students": 30, "total_courses": 10, "total_enrollments": 120, "total_departments": 5,
  "students_by_department": [ { "code": "CSE", "count": 12 } ],
  "recent_students": [ { "id": 30, "roll_number": "CS2430", "name": "Meera N", "department_code": "CSE", "created_at": "..." } ]
} }
```
`total_students` counts active students only.

## 11. Authorization Matrix

| Endpoint group | No token | Student | Admin |
|---|---|---|---|
| `/auth/login` | allowed | allowed | allowed |
| `/auth/me`, `/auth/change-password`, `/departments` | 401 | allowed | allowed |
| `/students*`, `/courses*`, `/enrollments*`, `/attendance`, `/marks`, `/dashboard/*` | 401 | **403** | allowed |
| `/me/*` | 401 | allowed | **403** (no student record) |

## 12. Health Check

`GET /api/v1/health` (public) returns `{ "data": { "status": "ok" } }`. Build this first: it proves Flask, CORS and the frontend connection all work.

## 13. Try It (curl)

```bash
# login
curl -s -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@sms.test","password":"Admin@123"}'

# use the token
curl -s http://localhost:5000/api/v1/students?q=asha \
  -H "Authorization: Bearer <paste_token>"
```
