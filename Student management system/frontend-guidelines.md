# Frontend Guidelines (React + HTML/CSS)

These rules apply to everything in `frontend/`. Your AI tool must follow them too (they are referenced from `AGENTS.md`).

## 1. Tech Stack

| Item | Choice |
|---|---|
| Build tool | Vite (React template, **JavaScript**, not TypeScript) |
| UI | React 18 function components + hooks |
| Routing | `react-router-dom` v6 |
| HTTP | `axios` (single configured instance) |
| Styling | **Plain CSS** with CSS variables. No Tailwind, Bootstrap, MUI, styled-components |
| State | `useState`, `useReducer`, Context (auth + toast). No Redux |
| Forms | Controlled inputs, hand-written validation |
| Lint/format | ESLint (Vite default) + Prettier |

**Allowed npm packages:** `react`, `react-dom`, `react-router-dom`, `axios`, `eslint`/`prettier` and Vite tooling. Optional: `vitest` + `@testing-library/react` (stretch). Anything else needs approval from your resource person. Before installing a package, ask: "Can I do this with plain React in under 30 lines?"

## 2. Folder Structure

```
frontend/
├── index.html
├── package.json
├── vite.config.js
├── .env.example                # VITE_API_URL=http://localhost:5000/api/v1
└── src/
    ├── main.jsx                # ReactDOM + providers
    ├── App.jsx                 # <Routes> only
    ├── api/
    │   ├── client.js           # axios instance + interceptors
    │   ├── auth.js             # login(), getMe(), changePassword()
    │   ├── students.js
    │   ├── courses.js
    │   ├── enrollments.js
    │   ├── attendance.js
    │   ├── marks.js
    │   └── dashboard.js
    ├── context/
    │   ├── AuthContext.jsx     # user, token, login, logout
    │   └── ToastContext.jsx
    ├── hooks/
    │   ├── useFetch.js         # { data, loading, error, refetch }
    │   └── useDebounce.js
    ├── routes/
    │   ├── ProtectedRoute.jsx  # requires login (+ optional role)
    │   └── RoleRedirect.jsx
    ├── components/
    │   ├── ui/                 # Button, Input, Select, Modal, ConfirmDialog,
    │   │                       # Table, Pagination, Badge, Spinner, EmptyState,
    │   │                       # ErrorMessage, StatCard, Toast
    │   └── layout/             # AppLayout, Sidebar, Topbar, PageHeader
    ├── pages/
    │   ├── LoginPage.jsx
    │   ├── NotFoundPage.jsx
    │   ├── admin/
    │   │   ├── DashboardPage.jsx
    │   │   ├── StudentsListPage.jsx
    │   │   ├── StudentFormPage.jsx      # create + edit
    │   │   ├── StudentDetailPage.jsx
    │   │   ├── CoursesListPage.jsx
    │   │   ├── CourseFormPage.jsx
    │   │   ├── CourseDetailPage.jsx
    │   │   ├── AttendancePage.jsx
    │   │   └── MarksPage.jsx
    │   └── student/
    │       ├── MyProfilePage.jsx
    │       ├── MyCoursesPage.jsx
    │       ├── MyAttendancePage.jsx
    │       └── MyMarksPage.jsx
    ├── styles/
    │   ├── tokens.css          # CSS variables (colours, spacing, fonts)
    │   ├── base.css            # reset + element defaults
    │   └── utilities.css       # .container, .stack, .row, .sr-only
    └── utils/
        ├── validators.js       # mirrors backend validation rules
        ├── formatters.js       # dates, percentages
        └── constants.js        # roles, exam types, grade colours
```

Component CSS lives **next to the component**: `Button.jsx` and `Button.css`.

## 3. Naming Conventions

| Thing | Convention | Example |
|---|---|---|
| Component file and name | PascalCase | `StudentsListPage.jsx` |
| Hook | `use` + camelCase | `useDebounce.js` |
| Function / variable | camelCase | `handleSubmit`, `isLoading` |
| Constants | UPPER_SNAKE_CASE | `LOW_ATTENDANCE_THRESHOLD` |
| CSS classes | kebab-case, BEM-lite | `.student-card`, `.student-card__name`, `.btn--danger` |
| Event handlers | `handleX` (defined), `onX` (props) | `onSave={handleSave}` |
| Boolean variables | `is/has/can` prefix | `isLoading`, `hasError` |
| API field names | `snake_case` exactly as the backend sends them | `first_name` |

## 4. Component Rules

1. **One component per file.** Default export for components.
2. **Keep components small.** Over about 150 lines? Split it. Pages orchestrate; `components/` render.
3. **Pages fetch data. UI components do not.** `components/ui/*` receive everything via props and never call the API.
4. **Props:** destructure in the signature, give defaults for optional props, and document non-obvious ones in a one-line comment.
5. **No logic in JSX that takes more than one line.** Compute it above the `return`.
6. **Keys:** use the record `id` as the `key` in lists, never the array index for data that can change.
7. **Never mutate state.** Use `setItems([...items, newItem])`, not `items.push(...)`.
8. **Effects:** every `useEffect` has a correct dependency array and cleans up (abort requests, clear timers). If you can avoid an effect, do.
9. **No `dangerouslySetInnerHTML`.** React escapes output by default; keep it that way.
10. **No `console.log` in committed code.**

### Example: a good page skeleton

```jsx
// pages/admin/StudentsListPage.jsx
export default function StudentsListPage() {
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);
  const debouncedQuery = useDebounce(query, 300);

  const { data, loading, error, refetch } = useFetch(
    () => getStudents({ q: debouncedQuery, page, per_page: 10 }),
    [debouncedQuery, page]
  );

  if (loading) return <Spinner />;
  if (error) return <ErrorMessage message={error} onRetry={refetch} />;
  if (data.items.length === 0) return <EmptyState title="No students match your search" />;

  return (/* table + pagination */);
}
```

## 5. Data Fetching and the API Layer

- **All HTTP calls live in `src/api/*.js`.** Pages import functions like `getStudents(params)`. No raw `axios`/`fetch` calls inside components.
- `api/client.js` creates the axios instance:
  - `baseURL` from `import.meta.env.VITE_API_URL`
  - request interceptor adds `Authorization: Bearer <token>`
  - response interceptor: on `401` clear the session and redirect to `/login` with the "Session expired" message
- API functions return `response.data` (the backend envelope `{ data, meta }`), and pages unwrap what they need.
- **Every data screen handles 4 states:** loading, error, empty, success. No exceptions.
- Error shape from the backend: `{ error: { code, message, details } }`. Write one helper `getErrorMessage(err)` in `utils/` and use it everywhere.
- Field errors from `422` (`error.details`) are mapped onto the form fields.

## 6. State Management

| Kind of state | Where it lives |
|---|---|
| Server data (lists, details) | In the page via `useFetch`, re-fetched after writes |
| Form values | Local `useState` in the form component |
| Auth user + token | `AuthContext` |
| Toasts | `ToastContext` |
| Search/filter/page | Local `useState` in the list page |

Keep state as local as possible. Lift it up only when two siblings need it. Do not put server data in Context.

## 7. Routing and Route Protection

- Define all routes in `App.jsx`.
- `ProtectedRoute` props: `allowedRoles` (optional array). Not logged in goes to `/login`. Wrong role goes to the user's home (`/dashboard` or `/me`).
- `/` uses `RoleRedirect`.
- Add a catch-all `*` route showing `NotFoundPage`.
- Route list lives in [ui-ux-spec.md](ui-ux-spec.md).

**Auth storage:** store the token in `localStorage` under one key (`sms_token`), load it on startup, and call `GET /auth/me` to restore the user. Be ready to explain the trade-off (localStorage is simple but readable by injected scripts, which is why we never use `dangerouslySetInnerHTML`).

## 8. Forms and Validation

- Controlled inputs: `value` + `onChange`.
- One `values` object and one `errors` object per form.
- Validators live in `utils/validators.js` as small pure functions (`validateEmail(value) -> string | ""`) with the **same rules and messages** as [requirements.md](requirements.md) section 7.
- Validate on submit, then re-validate a field on blur or change once it has an error.
- Show the error directly under the field, linked with `aria-describedby`, and set `aria-invalid="true"`.
- Disable the submit button and show "Saving..." while the request runs, to prevent double submits.
- On success: toast + navigate to the sensible next page. On server `422`/`409`: show the messages on fields.
- Never trust the form alone. The backend validates again.

```jsx
<label htmlFor="email">Email</label>
<input
  id="email" name="email" type="email"
  value={values.email} onChange={handleChange}
  aria-invalid={Boolean(errors.email)}
  aria-describedby={errors.email ? "email-error" : undefined}
/>
{errors.email && <p id="email-error" className="field-error">{errors.email}</p>}
```

## 9. CSS Guidelines

1. **Design tokens first.** All colours, spacing, radii and font sizes come from CSS variables in `styles/tokens.css`. No hard-coded hex values in component CSS.
2. **Mobile first.** Write base styles for phones, then enhance with `@media (min-width: 768px)` and `(min-width: 1024px)`.
3. **Layout:** Flexbox for rows/columns, CSS Grid for page layouts and card grids. No `float`, no layout tables.
4. **Units:** `rem` for font sizes and spacing, `%`/`fr` for widths, `px` only for borders and shadows.
5. **Selectors:** use classes only. No IDs for styling, no `!important`, no selectors nested deeper than 3 levels.
6. **Naming:** BEM-lite (`.block`, `.block__element`, `.block--modifier`).
7. **No inline styles** except for truly dynamic values (for example a bar width: `style={{ width: pct + "%" }}`).
8. **Focus styles** must be visible: `:focus-visible { outline: 3px solid var(--color-focus); outline-offset: 2px; }`. Never `outline: none` without a replacement.
9. **Respect reduced motion:** wrap animations in `@media (prefers-reduced-motion: no-preference)`.
10. **Semantic HTML before CSS:** `<header> <nav> <main> <section> <table> <button> <label>`. A clickable thing that does an action is a `<button>`, one that navigates is a `<Link>`/`<a>`. Never a `<div onClick>`.

### Starter `tokens.css`

```css
:root {
  /* colour */
  --color-primary: #2563eb;
  --color-primary-dark: #1d4ed8;
  --color-primary-soft: #dbeafe;
  --color-success: #15803d;
  --color-success-soft: #dcfce7;
  --color-warning: #b45309;
  --color-warning-soft: #fef3c7;
  --color-danger: #b91c1c;
  --color-danger-soft: #fee2e2;
  --color-text: #111827;
  --color-text-muted: #4b5563;
  --color-border: #d1d5db;
  --color-bg: #f3f4f6;
  --color-surface: #ffffff;
  --color-focus: #f59e0b;

  /* spacing */
  --space-1: 0.25rem; --space-2: 0.5rem; --space-3: 0.75rem;
  --space-4: 1rem;    --space-6: 1.5rem; --space-8: 2rem;

  /* shape and type */
  --radius: 0.5rem;
  --shadow: 0 1px 3px rgba(0, 0, 0, 0.12);
  --font-sans: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  --text-sm: 0.875rem; --text-base: 1rem; --text-lg: 1.25rem; --text-xl: 1.75rem;
}
```

### Breakpoints

| Name | Min width | Layout |
|---|---|---|
| Mobile | 0 | Sidebar collapses into a top menu button; single column; tables scroll inside `.table-wrap` |
| Tablet | 768 px | Sidebar visible, 2-column card grids |
| Desktop | 1024 px | Sidebar + content, 3-4 column stat grids |

## 10. Accessibility Checklist (applies to every page)

- [ ] Every input has a `<label>` connected with `htmlFor`/`id`
- [ ] Every button has a text label (or `aria-label` for icon-only)
- [ ] Page has one `<h1>`; headings do not skip levels
- [ ] Modals trap focus, close on `Esc`, and return focus to the trigger
- [ ] Toasts live in an element with `role="status"` / `aria-live="polite"` (errors: `role="alert"`)
- [ ] Status badges use text (for example "Low"), not colour alone
- [ ] Tables use `<th scope="col">` and a `<caption>` (can be visually hidden)
- [ ] You can do the main flow with the keyboard only
- [ ] Text contrast is at least 4.5:1 (check with browser DevTools)

## 11. Security Rules

- No secrets in frontend code (everything in the browser is public). Only `VITE_API_URL` goes in `.env`.
- Never render raw HTML from the API.
- Never log tokens or passwords.
- Do not build "hide button = security". The server decides.
- Never put the password or token in the URL.

## 12. Performance Rules

- Debounce search inputs (300 ms).
- Paginate lists; never request all records.
- Do not fetch in a loop (`N+1`). If you need extra data per row, ask the backend to include it.
- Avoid unnecessary re-renders: do not create new objects/arrays inside `useEffect` dependency arrays.

## 13. Git and Commit Rules

- Small commits, one idea each. Format: `feat(students): add search with debounce (FR-STU-03)`.
- Prefixes: `feat`, `fix`, `style`, `refactor`, `docs`, `test`, `chore`.
- Never commit `node_modules/`, `.env`, `dist/`.
- Commit only after the app runs without console errors.

## 14. Definition of Done: a Frontend Page

- [ ] Matches the route and layout in `ui-ux-spec.md`
- [ ] Loading, empty, error and success states all work (try each: stop the backend to test errors)
- [ ] Form validation messages match `requirements.md` section 7
- [ ] Destructive actions have a confirm dialog
- [ ] Works at 360 px, 768 px and 1280 px wide
- [ ] Keyboard and label checks from section 10 pass
- [ ] No console errors or warnings; `npm run lint` is clean
- [ ] Acceptance criteria for its FR-IDs verified manually
- [ ] You can explain every line of the component without the AI open
