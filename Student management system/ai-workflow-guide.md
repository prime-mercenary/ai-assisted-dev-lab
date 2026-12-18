# AI-Assisted Development Workflow

AI tools write code fast. They do not know your requirements, they confidently make mistakes, and they will happily build the wrong thing. Your job is to be the engineer: **decide, direct, review, and verify.**

> Rule of the lab: **you must be able to explain every line you commit.** If you cannot, ask the AI to explain it, or simplify it, before you commit.

## 1. The Loop

```
 SPEC  →  PLAN  →  SLICE  →  PROMPT  →  REVIEW  →  RUN/TEST  →  COMMIT
  ▲                                                                │
  └────────────────────── next slice ◄─────────────────────────────┘
```

| Step | What you do |
|---|---|
| **Spec** | Read the docs. The docs are your source of truth, not the AI's imagination |
| **Plan** | Write `plan.md` (section 2) before any code |
| **Slice** | Pick the next small, end-to-end piece (section 3) |
| **Prompt** | Give the AI context, task and constraints (section 4) |
| **Review** | Read the diff. Check it against the checklist (section 6) |
| **Run/Test** | Run it. Try the happy path, a bad input and an unauthorized user |
| **Commit** | Small commit with the requirement ID in the message |

## 2. Write `plan.md` First (30 minutes)

Create `plan.md` in the repo root **before writing code**. You may ask the AI to help draft it, but you must edit it and own it. Give the AI the docs and ask it to *interview you* and propose a plan, rather than accepting a first draft blindly.

`plan.md` must contain:

1. **Overview**: what you are building in 3-4 lines, in your own words.
2. **Scope**: Must / Should / Could list, copied from `requirements.md` with FR-IDs. Mark what you will drop if time runs out.
3. **Tech decisions**: stack, folder structure, and anything you decided that the docs left open.
4. **Milestones**: ordered, each a **vertical slice** (database + API + UI). Each milestone lists:
   - Goal (one sentence)
   - Tasks as checkboxes (`- [ ]`), each small enough to finish in 15-30 minutes
   - Files you expect to touch
   - Acceptance check: how you will prove it works (copy the AC from `requirements.md`)
   - Estimated time
5. **Risks and unknowns**: for example "JWT in React, never done it", with how you will handle each.
6. **Progress log**: at the end of each session, 2-3 lines: done, stuck, next.

Plan quality check, a good plan:
- [ ] Can be followed by someone who has not read your mind
- [ ] Has a working, demoable app after **every** milestone
- [ ] Starts with a "walking skeleton" (health check + React page calling it)
- [ ] Puts Must items first and risky items (auth) early
- [ ] Every task is checkable (you know what "done" looks like)

### Suggested milestone order (adapt it, do not copy it blindly)

| # | Milestone | Approx. time |
|---|---|---|
| M0 | Setup + walking skeleton: repo, venv, Vite, `/health` endpoint, React page shows "API OK" | 45 min |
| M1 | Database models + seed script + departments endpoint | 45 min |
| M2 | Auth: login/me API, JWT, role decorator, React login, AuthContext, protected routes, app shell | 90 min |
| M3 | Students: list + search + pagination (API + UI) | 75 min |
| M4 | Students: create / edit / deactivate + validation (API + UI) | 90 min |
| M5 | Courses CRUD + enrollment | 90 min |
| M6 | Student portal (`/me/*`) + dashboard stats | 60 min |
| M7 | Attendance (Should) | 60 min |
| M8 | Marks and grades (Should) | 60 min |
| M9 | Tests, polish, responsive/a11y pass, README, demo rehearsal | 60 min |

Total about 11 hours. That is more than the lab time, **on purpose**: you must cut scope. Decide in `plan.md` which Should items you will drop.

## 3. Build in Vertical Slices

**Bad:** "First all models, then all endpoints, then all pages." Nothing works until the end.
**Good:** "Students list: model → endpoint → test with curl → React page → check in browser → commit." Something works every 30 minutes.

For each slice follow **backend first, then frontend**:
1. Write/ask for the model + service + route.
2. Test it with a REST client or `curl` **before** touching React.
3. Write/ask for the API function + page.
4. Test in the browser, including error and empty states.

## 4. Prompting That Works

Give the AI **context + task + constraints + output format.**

### Template

```
Context: We are building a Student Management System (Flask API + React).
Read docs/requirements.md (FR-STU-02, FR-STU-03), docs/api-spec.md section 4 and
docs/backend-guidelines.md.

Task: Implement GET /api/v1/students with search (q), filters, sort and pagination.

Constraints:
- Follow the route -> service -> model layering.
- Admin only (role_required).
- Use marshmallow for query param validation. Use the ORM only.
- Do not change any other files.

Output: List the files you will change first, then show the code.
Also write 3 pytest tests: success, search, student gets 403.
```

### Prompt habits

| Do | Don't |
|---|---|
| Point at the doc sections and FR-IDs | "Make a student management system" |
| Ask for **one slice** at a time | Ask for the entire app at once |
| Ask it to list files it will change **before** coding | Let it rewrite files you did not mention |
| Ask "what could go wrong with this?" after generating | Assume it is right |
| Paste the **exact error message** and the relevant code when debugging | Say "it doesn't work" |
| Ask "explain this line / why this approach" | Commit code you don't understand |
| Ask for tests together with the feature | Add tests at the very end |
| Start a fresh chat or re-state context when it drifts | Argue for 20 messages in a confused chat |

### Useful prompt patterns

- **Interview me:** "Before writing the plan, ask me 5 questions about anything unclear in these docs."
- **Plan, then code:** "Propose the steps and files for this slice. Wait for my approval before writing code."
- **Explain to me:** "Explain this function line by line as if I'm a second-year student. What would break if I removed line 12?"
- **Review my code:** "Review this against docs/backend-guidelines.md section 16. List violations. Do not rewrite."
- **Find the bug:** "Here is the error and the code. Give 3 likely causes ranked by probability and how to check each."
- **Edge-case hunt:** "List 10 bad inputs for this endpoint, then write tests for them."
- **Refactor safely:** "Refactor for readability. Behaviour must not change. Tests must still pass."

## 5. Never Paste or Commit

- Passwords, tokens, `.env` contents, real student data.
- The whole repository. Share only the files relevant to the current task.

## 6. Review Checklist for AI-Generated Code

Read the diff **before** you run it.

**Correctness**
- [ ] Does it do what the FR / AC says, and nothing extra?
- [ ] Does it match `api-spec.md` exactly (paths, field names, status codes)?
- [ ] Are edge cases handled (empty list, page beyond the last, zero classes, null marks)?

**Security**
- [ ] Is there an auth check and a role/ownership check?
- [ ] Is input validated server-side? Any string-built SQL? Any secrets hard-coded?
- [ ] Could a client set `role`, `id` or `is_active` through the request body?

**Quality**
- [ ] Follows layering (no DB queries in routes, no `request` in services)?
- [ ] No unused imports, dead code, `print`/`console.log`, or commented-out blocks?
- [ ] Names are clear. Functions are short.
- [ ] Did it add a package we did not approve?

**Hallucination check** (AI invents things!)
- [ ] Do imported functions actually exist in the library version you installed?
- [ ] Is the endpoint it calls actually defined in `api-spec.md`?
- [ ] Is a library function used the way its docs describe? (Open the official docs when unsure.)

## 7. When the AI Gets Stuck or Wrong

1. **Read the error yourself first.** The last 3 lines of a stack trace usually say what is wrong.
2. Reproduce with the smallest case. Check the network tab (browser) or the Flask terminal.
3. Give the AI the error, the code and what you expected. One problem per message.
4. If two attempts fail, **stop and think**: revert with `git checkout .`, re-read the docs, and re-prompt with a simpler slice.
5. Ask a classmate or the resource person. Explaining the bug aloud solves half of them.

## 8. Git Habits

- `git init` at the start. Commit after every working slice.
- Message format: `feat(students): list with pagination (FR-STU-02)`.
- Create a branch per milestone if comfortable (`git switch -c m3-students-list`), merge when it works.
- Commit **before** asking the AI for a big change, so you can undo it with `git restore`.

## 9. Pair Rules for Teams (if working in pairs)

- One **driver** (types/prompts) and one **navigator** (reads the diff, checks the docs). Switch every milestone.
- Backend and frontend can be split **only after** the API contract (`api-spec.md`) is agreed. The contract is the handshake.

## 10. What Good Looks Like at the End

- A `plan.md` with ticked tasks and an honest progress log.
- 20+ small commits that tell the story of the build.
- Tests passing, README complete, and a student who can answer "why did you build it this way?" for any file.
