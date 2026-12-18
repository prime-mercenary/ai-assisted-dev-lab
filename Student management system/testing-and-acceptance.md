# Testing, Demo and Grading

## 1. Testing Strategy

| Layer | How | When |
|---|---|---|
| Backend automated | `pytest` (see `backend-guidelines.md` section 13) | Every feature, before every commit |
| API manual | Thunder Client / Postman / curl | Right after writing an endpoint |
| Frontend manual | Checklist below, in the browser | Every page, then a full pass at the end |
| Responsive / a11y | Browser DevTools device mode + keyboard-only pass | Milestone 9 |

Rule: **a feature without a passing check is not done.**

## 2. Manual Test Checklist

Use the seeded data (`python seed.py`) and tick each line in the app.

### Authentication
- [ ] Admin login works and lands on `/dashboard`
- [ ] Student login works and lands on `/me`
- [ ] Wrong password shows "Invalid email or password"
- [ ] Refresh keeps me logged in; logout clears it and Back doesn't reveal pages
- [ ] Student typing `/students` in the URL is redirected to `/me`
- [ ] Deactivated student cannot log in
- [ ] Expired or deleted token (clear localStorage manually and act) sends me to `/login`

### Students
- [ ] List shows 10 per page, correct page count, Previous/Next disabled at the ends
- [ ] Search "ana" matches names/roll/email case-insensitively and resets to page 1
- [ ] Filters (department, semester, status) work alone and combined with search
- [ ] Search with no result shows an empty state
- [ ] Create valid student works and shows the temp password once
- [ ] Create with duplicate email and with duplicate roll number shows field errors
- [ ] Each invalid field shows its message (empty, wrong phone, future DOB, semester 9)
- [ ] Edit works; roll number is read-only
- [ ] Deactivate asks for confirmation; Reactivate works

### Courses and Enrollment
- [ ] Create, edit and list courses; duplicate code is rejected
- [ ] Enroll a student; table updates without a reload
- [ ] Enrolling the same student again shows a clear error
- [ ] Inactive students are not offered in the picker
- [ ] Deleting a course with enrollments is blocked with a message; deleting an empty course works
- [ ] Unenroll warns about attendance and marks being deleted

### Attendance (Should)
- [ ] Loading a course + date shows the roster; defaults to Present
- [ ] Save, reload, values persist; saving again does not create duplicates
- [ ] Future date is blocked
- [ ] Student with less than 75% shows the "Low" badge; a course with no classes shows "No classes yet"

### Marks (Should)
- [ ] Enter marks for one assessment; values persist after reload
- [ ] Obtained greater than max, negative numbers and empty values are handled
- [ ] Percentage and grade match the grade table (verify one by hand)
- [ ] A student with no marks shows "-" and not `NaN`

### Student Portal
- [ ] Profile, courses, attendance and marks show **only my** data
- [ ] Calling another student's `/students/<id>` with my token returns 403 (check in Network tab or with a REST client)

### Quality
- [ ] Every page has loading, empty and error states (stop the backend to see errors)
- [ ] No console errors or warnings
- [ ] Layout works at 360, 768 and 1280 px wide with no page-level horizontal scroll
- [ ] Keyboard-only: log in, add a student and save, with visible focus
- [ ] `pytest -q` is green; `npm run lint` is clean; `npm run build` succeeds

## 3. Required Backend Tests

See the list in `backend-guidelines.md` section 13. Minimum 15 tests and all green.

## 4. Demo Script (5 minutes)

Rehearse it once. Seeded data must be loaded (`python seed.py`).

| Time | Show |
|---|---|
| 0:00 | One-sentence pitch, the stack and the architecture (React to Flask API to SQLite) |
| 0:30 | Log in as admin; dashboard stats |
| 1:00 | Students: search, filter, paginate; create a student (show the temp password); trigger a validation error and a duplicate error |
| 2:00 | Course: enroll the new student; try a duplicate enrollment |
| 2:30 | Mark attendance, enter marks |
| 3:15 | Log in as the new student: see own courses/attendance/marks; type an admin URL and get redirected |
| 3:45 | Show the code: one route, its service and its test; point out validation and authorization |
| 4:30 | Show `plan.md` and the commit history; mention one AI mistake you caught and how |
| 5:00 | Questions |

## 5. Grading Rubric (100 points)

| Area | Points | What earns full marks |
|---|---|---|
| **Planning** (`plan.md`) | 10 | Written before coding; vertical slices; tasks ticked; honest log |
| **Must features** | 25 | Auth, students, courses, enrollment, portal and dashboard work per the AC |
| **Should features** | 10 | Attendance, marks, change password, filters |
| **Code quality** | 15 | Layering followed, clear naming, small files, no dead code, matches the guidelines |
| **Validation and security** | 10 | Server-side validation, role and ownership checks, hashed passwords, no secrets committed |
| **UX and accessibility** | 10 | 4 states per page, labels, keyboard, responsive, clear messages |
| **Testing** | 10 | 15+ meaningful pytest tests passing, manual checklist completed |
| **Git and docs** | 5 | 20+ meaningful commits, README with screenshots and setup |
| **Understanding** | 5 | Can explain any file or design choice in the demo Q&A |

**Bonus (up to 5):** stretch goals from `requirements.md` section 10.

## 6. Questions to Ask in the Demo Q&A

1. Why does the backend validate when the frontend already does?
2. What stops a student from reading another student's marks? Show me.
3. Why is the password hashed and not encrypted?
4. What does your service layer do that your route doesn't?
5. Where did the AI get something wrong and how did you notice?
6. What happens if two admins save attendance for the same course and date at once?
7. What would you change to add a Teacher role?
