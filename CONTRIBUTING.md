# Contributing to Luminous ERP

Thank you for considering a contribution. This document explains how the
project is organised, how to set up a development environment, and the
conventions the codebase follows. Reading it end-to-end will save you
several rounds of review comments.

## Table of Contents

- [Ways to Contribute](#ways-to-contribute)
- [Development Setup](#development-setup)
- [Project Structure](#project-structure)
- [Architectural Principles](#architectural-principles)
- [Coding Standards](#coding-standards)
- [Commit Convention](#commit-convention)
- [Branching and Pull Requests](#branching-and-pull-requests)
- [Testing](#testing)
- [Database and Migrations](#database-and-migrations)
- [Security](#security)
- [Reporting Bugs](#reporting-bugs)
- [Requesting Features](#requesting-features)
- [Code of Conduct](#code-of-conduct)

---

## Ways to Contribute

- **Bug reports** — open an issue with a minimal reproduction (see
  [Reporting Bugs](#reporting-bugs))
- **Feature requests** — open an issue describing the _problem_
  before the _solution_ (see [Requesting Features](#requesting-features))
- **Code contributions** — fork, branch, PR
- **Documentation** — README, module docstrings, admin help texts
- **Translations** — Persian wording, Jalali date formatting edge cases
- **Security issues** — see [`SECURITY.md`](SECURITY.md), **do not**
  open a public issue

## Development Setup

### Requirements

| Tool   | Version |
| ------ | ------- |
| Python | 3.15+   |
| Django | 6.1     |
| SQLite | any     |
| Git    | 2.40+   |

---

### Steps

#### Windows (cmd.exe)

\`\`\`bat
REM 1. Create the project folder and enter it
mkdir C:\TechExpert
cd C:\TechExpert

REM 2. Fork the repository on GitHub, then clone your fork
git clone https://github.com/rezamezerji/luminous-erp.git
cd luminous-erp

REM 3. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate.bat

REM 4. Install dependencies
REM    Use `python -m pip` — the requirements pin pip itself, and plain `pip`
REM    cannot replace itself on Windows.
python -m pip install -r requirements-dev.txt

REM 5. Create your .env from the template and set SECRET_KEY
copy .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
REM   → paste the result into .env as SECRET_KEY=...

REM 6. Apply migrations
python manage.py migrate

REM 7. Load minimal lookup data (required — admin dropdowns stay empty otherwise)
python -X utf8 manage.py loaddata data/sample_data.json --ignorenonexistent

REM 8. Create an admin account
python manage.py createsuperuser

REM 9. Run the development server
python manage.py runserver localhost:81
\`\`\`

#### macOS / Linux

```bash
# 1. Create the project folder and enter it
mkdir -p ~/TechExpert
cd ~/TechExpert

# 2. Fork the repository on GitHub, then clone your fork
git clone https://github.com/rezamezerji/luminous-erp.git
cd luminous-erp

# 3. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# 4. Install dependencies
#    Use `python -m pip` — the requirements pin pip itself.
python -m pip install -r requirements-dev.txt

# 5. Create your .env from the template and set SECRET_KEY
cp .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
#   → paste the result into .env as SECRET_KEY=...

# 6. Apply migrations
python manage.py migrate

# 7. Load minimal lookup data (required — admin dropdowns stay empty otherwise)
python manage.py loaddata data/sample_data.json --ignorenonexistent

# 8. Create an admin account
python manage.py createsuperuser

# 9. Run the development server
python manage.py runserver localhost:81
```

Open <http://localhost:81/> in the browser.

> **Note:** `MEDIA_ROOT` (`/media/`) is served by Django only when `DEBUG=True`. In production (`DEBUG=False`), configure your web server (nginx / caddy / Apache) to serve `/media/`. This is standard Django behavior.

---

### Updating Dependencies

The project uses **pip-tools**. Source-of-truth files:

| File                      | Purpose                        |
| ------------------------- | ------------------------------ |
| `requirements.in`         | direct runtime dependencies    |
| `requirements-dev.in`     | development-only tools         |
| `requirements-deploy.in`  | IIS / Windows deployment only  |
| `requirements.txt`        | compiled lock file for runtime |
| `requirements-dev.txt`    | compiled lock file for dev     |
| `requirements-deploy.txt` | compiled lock file for deploy  |

To change a dependency:

```powershell
# 1. Edit the appropriate .in file (add / remove / pin)
# 2. Recompile the lock files
pip-compile --no-strip-extras requirements.in
pip-compile --no-strip-extras requirements-dev.in

# 3. Sync the venv
pip-sync requirements.txt requirements-dev.txt
```

The project ships a helper `_clean_venv.bat` that runs the whole
`pip-compile` + `pip-sync` cycle with a dry-run confirmation step.

**Do not** `pip install` a package and manually add it to
`requirements.txt` — the next `pip-compile` will overwrite it. Add the
direct dependency to the `.in` file, then recompile.

## Project Structure

```
App_Settings          Core settings, model and admin mixins, widgets, context
                      processors, custom user proxy
St_BasicInformation   Organisation lookups (gender, job, education, insurance,
                      geographic divisions …)
St_Infrastructure     Legal-entity and infrastructure master data
St_Hr                 Personnel records — Personnel, FamilyMember,
                      EducationHistory, EmploymentHistory
admin_override        Custom ordering of apps / models in the admin index
locale/               Persian translations (fa)
proj/                 Project package — settings.py, urls.py, wsgi.py, asgi.py
templates/            Project-level admin overrides
```

**All admin URLs preserve app-label case** — `admin:App_Settings_userproxy_changelist`,
not `admin:app_settings_userproxy_changelist`. The `Meta.app_label` is set
explicitly with capitals; URL names built from it follow the same case.

## Architectural Principles

Luminous ERP is an **Admin-first** Django application. Every design
decision below applies to any code merged into `main`.

1. **Fat Models, Thin Views, Dumb Templates**
   Domain logic lives on models or in a `services.py` module, not in
   views or templates.

2. **DRY across apps**
   Use the shared mixins from `App_Settings/models.py` — `MainEntityMixin`,
   `ForeignKeyEntityMixin`, `BaseEntityMixin` — and from
   `App_Settings/admin.py` — `admin_MainEntityMixin`,
   `admin_ForeignKeyEntityMixin`, `admin_BaseEntityMixin`,
   `admin_MainEntityMixin_MasterDetail`. Do not re-implement their fields
   or behaviour.

3. **Soft-Delete-first**
   Deletion is **always** soft (`IsDeleted = True`). Never call
   `obj.delete()` from admin, views, or business code. Override
   `delete_model` / `delete_queryset` on the admin, or use the mixin
   defaults.

4. **Audit Trail**
   Every model derived from `MainEntityMixin` or `BaseEntityMixin`
   carries `CreationTime`, `LastModifiedTime`, `CreatorUser`,
   `LastModifierUser`. These are populated by the admin mixin's
   `save_model` and must be **aware datetimes** in `Asia/Tehran`.
   Never write naive datetimes into a `jDateTimeField`.

5. **Jalali calendar**
   Date / datetime fields that represent business dates use `DateField`
   or `jmodels.jDateTimeField`. In `list_display`, wrap `DateField`
   columns in an `@admin.display(ordering="<field>")` method that calls
   `_format_date_jalali` (or the project's equivalent). In change forms,
   `ModelAdminJalaliMixin` handles the widget automatically.

6. **Never invent fields or relations**
   If a mixin already provides `IsDeleted`, `CreationTime`, etc., do not
   re-declare them. If a model does not have `Status`, do not filter by
   it. Always verify with `Model._meta.get_fields()` before writing code
   that depends on field names.

7. **Do not create dependencies between apps that should not know
   about each other.** `St_Hr` depends on `St_BasicInformation`; the
   reverse must not happen. Lookup tables in `St_BasicInformation`
   never import from domain apps.

8. **Keep business logic independent of the UI.** A `services.py`
   function called from an admin action should be callable from a
   management command or a view without modification.

## Coding Standards

- **English identifiers, Persian labels.** Field names, class names,
  method names, variable names are English (`NationalCode`,
  `EmploymentStatus`). `verbose_name`, `description=`, form labels, and
  user-facing strings are Persian.
- **PEP 8.** `black`-compatible formatting. Lines ≤ 88 characters where
  possible; longer where a format string or docstring demands it.
- **Type hints** where they add clarity — function signatures, mixin
  methods, service-layer entry points. Internal helpers may omit them.
- **No `allow_tags`** — removed from Django in 2.2. Use `format_html`
  (returns `SafeString`, escapes arguments) instead of `mark_safe` +
  manual `escape`.
- **`on_delete` policy:** `PROTECT` for lookups (`Gender`, `Job`,
  `Workplace` …), `CASCADE` for parent-child relations within one app
  (`Personnel` → `FamilyMember`), `SET_NULL` for optional user links.
  Never `DO_NOTHING` on a new FK — it hides integrity errors.
- **`Meta.ordering`** on every model whose changelist has a natural
  order. Explicit ordering avoids default "unordered" warnings.
- **Do not add `null=True` to a `CharField` or `TextField`.** Django's
  own documentation discourages this — use `blank=True` with the
  default `""`. (Existing models in `St_Hr` predate this rule and are
  not being changed.)
- **`db_index=True`** only where a query plans to filter or order by the
  column. Do not add indexes speculatively — every index is a cost on
  write.

## Commit Convention

Use [Conventional Commits](https://www.conventionalcommits.org/). The
subject line is:

```
<type>(optional-scope): <short imperative description>
```

Common types:

| Type       | When                                    |
| ---------- | --------------------------------------- |
| `feat`     | new feature                             |
| `fix`      | bug fix                                 |
| `docs`     | README, CONTRIBUTING, docstrings        |
| `refactor` | internal cleanup, no behavioural change |
| `perf`     | performance improvement                 |
| `ci`       | CI config, workflow files               |
| `test`     | test additions and fixes                |
| `build`    | dependency changes, packaging           |
| `chore`    | misc — `.gitignore`, tooling            |
| `style`    | formatting, no code change              |

Optional scope names the area touched — `St_Hr`, `App_Settings`,
`admin`, `models`, `migrations`, `README`, etc.

Good examples:

```
feat(St_Hr): soft-delete children when a Personnel record is deleted
fix(App_Settings): avoid RuntimeWarning when writing audit datetime
docs: add Persian version of README
perf(St_Hr): use single UPDATE for bulk delete_queryset
```

Avoid:

```
update  (no type, no scope)
fixed bug  (not imperative, no context)
WIP  (never push WIP to main; squash before opening the PR)
```

## Branching and Pull Requests

- **`main` is protected.** Nobody — including maintainers — pushes
  directly. All changes go through a pull request.
- **Branch names:** `<type>/<short-description>` —
  `feat/payroll-export`, `fix/jalali-list-display`,
  `docs/contributing`.
- **One logical change per PR.** A bug fix + a refactor + a docs update
  should be three PRs. This keeps the review focused and the history
  bisectable.
- **PR description** — include:
  - _What_ changed and _why_
  - _How_ it was tested (commands you ran, results)
  - Screenshots for UI changes
  - Migration impact if any
  - Reference to the related issue (`Fixes #123`)
- **CI must be green.** The workflow runs `python manage.py check` and
  `python manage.py test` on every push and PR. Do not ask for review
  while checks are red.

## Testing

- Every new feature and every bug fix **must** include tests.
- Test runner:
  ```powershell
  python manage.py test
  ```
- Django's own test framework is used — `TestCase`,
  `django.test.Client`, `override_settings`.
- For admin-level tests, use `django.contrib.admin.tests` helpers, e.g.
  `AdminSiteTest` from the admin test utilities. Do not test rendered
  HTML strings; test behaviour (query counts, permissions, redirects,
  database state).
- **Query count regressions** — if a change touches admin
  `list_display` or `get_queryset`, add a test asserting the number of
  queries with `CaptureQueriesContext`. An N+1 regression from a
  `list_display` method is the single most common performance bug in
  Django admin projects.

## Database and Migrations

- **Never edit an already-applied migration.** Add a new migration to
  change schema.
- **Never delete migration history** without an explicit plan discussed
  in an issue. `migrate zero` on a production database is data loss.
- **Back up** `db.sqlite3` (or run `pg_dump` on PostgreSQL) before
  running any migration that includes `RemoveField`, `AlterField` with a
  type change, or `RunPython` without a reverse.
- **Data migrations** must be reversible. Use
  `migrations.RunPython(forward, backward)` — never omit the reverse
  function.
- **Explain impact** in the PR description. Specifically:
  - Does it touch existing data?
  - Estimated duration on the largest table?
  - Does it require downtime?
  - SQLite-specific concerns? (SQLite supports limited `ALTER TABLE`;
    avoid migrations that force a table rebuild on large data.)
- **Do not create a migration without a model change.** If you see
  pending migrations after pulling `main`, do not
  `makemigrations --fake` — investigate why the migration is missing.

## Security

- **Never commit secrets.** `.env` is ignored; `.env.example` is
  committed for reference only. If you need a new environment variable,
  add it to `.env.example` with an empty or placeholder value, then
  document it in `README.md`.
- **Rotate any secret** you suspect may have been exposed — even if the
  commit is later reverted. A secret in Git history is permanently
  exposed once the repo is public or the remote is cloned.
- **Run `gitleaks`** before opening a PR that touches configuration:
  ```powershell
  gitleaks detect --source . --no-banner
  ```
- **Never commit real personnel data.** Sample data must be synthetic
  (fake names, fake national codes). Screenshots in issues or PRs must
  use anonymised records.
- **CSRF / XSS / SQL injection** — Django's defaults protect against all
  three. If you override them (`@csrf_exempt`, `mark_safe`,
  `raw()` queries, `extra()`), explain _why_ in the PR description.
- **Permission checks** — every admin action must either use
  `@admin.action(permissions=[...])` or call
  `self.has_*_permission(...)` explicitly. Never add a custom action
  that skips permission validation.
- **Vulnerability reports** — do not open a public issue. Follow
  [`SECURITY.md`](SECURITY.md).

## Reporting Bugs

Open an issue on GitHub and include:

- **Python and Django versions** (`python --version`,
  `python -m django --version`)
- **Operating system**
- **Steps to reproduce** — the exact admin URL, the record IDs (or a
  synthetic example), the action performed
- **Expected behaviour** vs **actual behaviour**
- **Full traceback** if a 500 error occurred
- **Console output** — if the bug touches audit or datetime handling,
  include the `runserver` console output; warnings are often the
  earliest signal
- **Screenshots** if the bug is visual

A minimal reproduction is worth ten paragraphs of description. If you
can build a small Django project or a single test case that reproduces
the bug, attach it — that is the fastest path to a fix.

## Requesting Features

Open an issue and answer:

1. **What problem are you trying to solve?** (Not "I want feature X" —
   what _task_ is blocked today?)
2. **How are you working around it now?**
3. **Which apps / models are involved?**
4. **Does it need to be reusable across apps, or is it specific to
   one?**

Sketches of UI or model changes are welcome but not required.

## Code of Conduct

This project follows the
[Contributor Covenant, version 2.1](https://www.contributor-covenant.org/version/2/1/code_of_conduct/).
In short: be respectful, assume good faith, focus on the work. Report
unacceptable behaviour to the maintainer email in
[`SECURITY.md`](SECURITY.md) — reports are handled privately.

---

By contributing, you agree that your contributions will be licensed
under the same license that applies to the repository (see
[`LICENSE`](LICENSE)).
