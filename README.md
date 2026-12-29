[![CI](https://github.com/rezamezerji/luminous-erp/actions/workflows/ci.yml/badge.svg)](https://github.com/rezamezerji/luminous-erp/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.15-blue)
![Django](https://img.shields.io/badge/django-6.1-darkgreen)
[![License: Proprietary](https://img.shields.io/badge/license-Proprietary-red)](LICENSE)

**English** · [فارسی](README.fa.md)

# Luminous ERP

## Integrated Enterprise Resource Planning & Information Management System

**Luminous ERP** is an integrated Enterprise Resource Planning (ERP) and Information Management System designed to provide organizations with a centralized platform for managing organizational information, corporate structures, human resources, and administrative operations.

The system is developed with the requirements of Iranian organizations in mind, including Persian language support, right-to-left (RTL) layouts, and Jalali calendar integration.

This documentation is divided into two independent sections:

1. Software overview and user-facing capabilities for managers, employees, and general users.
2. Technical architecture, implementation details, and development capabilities for software engineers and technical teams.

---

## Screenshots

### Getting Started

| Login | Dashboard |
| :---: | :---: |
| <img src="assets/screenshots/01-login-page.jpg" alt="Login Page" width="400" /> | <img src="assets/screenshots/02-homepage.png" alt="Main Dashboard" width="400" /> |
| Persian RTL login screen | Main dashboard with quick links to each app |

### HR Management

| HR Modules | Personnel List |
| :---: | :---: |
| <img src="assets/screenshots/03-hr-modules.png" alt="HR Modules" width="400" /> | <img src="assets/screenshots/04-personnel-list.png" alt="Personnel List" width="400" /> |
| HR module overview | Personnel changelist with Jalali dates and status badges |

### Personnel Form

| Identification | Bank & Insurance |
| :---: | :---: |
| <img src="assets/screenshots/05-personnel-form.png" alt="Personnel Form — Identification" width="400" /> | <img src="assets/screenshots/06-personnel-form.png" alt="Personnel Form — Bank & Insurance" width="400" /> |
| Identification and contact information | Banking and insurance fields |

| Extras & Audit | Family Members |
| :---: | :---: |
| <img src="assets/screenshots/07-personnel-form.png" alt="Personnel Form — Extras & Audit" width="400" /> | <img src="assets/screenshots/08-family-members.png" alt="Family Members Inline" width="400" /> |
| Images and audit fields | Family members inline |

| Education History | Employment History |
| :---: | :---: |
| <img src="assets/screenshots/09-education-history.png" alt="Education History Inline" width="400" /> | <img src="assets/screenshots/10-employment-history.png" alt="Employment History Inline" width="400" /> |
| Education history inline | Employment history inline |

### Configuration

| Basic Information | Settings |
| :---: | :---: |
| <img src="assets/screenshots/11-basic-informations.png" alt="Basic Information" width="400" /> | <img src="assets/screenshots/12-settings.png" alt="Settings" width="400" /> |
| Lookup tables — jobs, positions, education, insurance | Static strings and system configuration |

---

## Online Demo

Explore the live Luminous ERP application:

**Demo URL:** https://luminouserp.up.railway.app

**Demo Credentials:**

- **Username:** `user`
- **Password:** `User@123`

> Note: This is a demonstration environment. The available features and data may differ from a production deployment.

> This is a public demo with fake data. The demo account is a limited staff user (not superuser). Do not enter real personal data.

---

## Installation

### Prerequisites

- Python 3.15+
- pip (bundled with Python)
- Git

### Quick Start — Windows (cmd.exe)

```bat
REM 1. Create the project folder and enter it
mkdir C:\TechExpert
cd C:\TechExpert

REM 2. Clone the repository
git clone https://github.com/rezamezerji/luminous-erp.git
cd luminous-erp

REM 3. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate.bat

REM 4. Install dependencies
REM    Use `python -m pip` — the requirements pin pip itself, and plain `pip`
REM    cannot replace itself on Windows.
python -m pip install -r requirements-dev.txt

REM 5. Create .env and set SECRET_KEY
copy .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
REM    → paste the output into .env as the value of SECRET_KEY

REM 6. Apply migrations
python manage.py migrate

REM 7. Create an admin account
python manage.py createsuperuser

REM 8. (Optional) Load sample data
python -X utf8 manage.py loaddata data/sample_data.json --ignorenonexistent

REM 9. Run the development server
python manage.py runserver localhost:81
```

### Quick Start — macOS / Linux

```bash
# 1. Create the project folder and enter it
mkdir -p ~/TechExpert
cd ~/TechExpert

# 2. Clone the repository
git clone https://github.com/rezamezerji/luminous-erp.git
cd luminous-erp

# 3. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# 4. Install dependencies
#    Use `python -m pip` — the requirements pin pip itself.
python -m pip install -r requirements-dev.txt

# 5. Create .env and set SECRET_KEY
cp .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
#    → paste the output into .env as the value of SECRET_KEY

# 6. Apply migrations
python manage.py migrate

# 7. Create an admin account
python manage.py createsuperuser

# 8. (Optional) Load sample data
python manage.py loaddata data/sample_data.json --ignorenonexistent

# 9. Run the development server
python manage.py runserver localhost:81
```

Open <http://localhost:81/> in your browser.

> **Note:** `MEDIA_ROOT` (`/media/`) is served by Django only when `DEBUG=True`. In production (`DEBUG=False`), configure your web server (nginx / caddy / Apache) to serve `/media/`. This is standard Django behavior.

**See also:** [CONTRIBUTING.md](CONTRIBUTING.md) for the full development setup, dependency-update workflow, and coding conventions.

---

# Part 1: Software Overview & User-Facing Features

This section introduces the system from the perspective of its users and organizations. No programming or technical knowledge is required to understand these features.

## 1. Introduction & Objectives

Luminous ERP is designed to centralize organizational information and simplify the management of business and administrative activities.

In many organizations, employee records, company information, organizational structures, employment histories, and other administrative data are scattered across spreadsheets, documents, and separate information systems.

This fragmentation makes information management, record retrieval, historical tracking, and management reporting more difficult.

Luminous aims to provide a unified and structured environment where authorized users can maintain and access organizational information.

### Main Objectives

- Centralize organizational information.
- Establish a unified information repository.
- Reduce duplicated data entry.
- Improve accuracy and consistency of records.
- Simplify access to authorized information.
- Improve personnel information management.
- Provide a foundation for organizational process management.
- Increase transparency in record creation and modification.

## 2. General System Features

### 2.1. Organization Information Management

- Maintain company and organizational information.
- Manage corporate identity and general details.
- Manage company logos and branding information.
- Maintain information used in organizational documents.
- Manage login-page messages and announcements.
- Maintain general system information and displayed content.

### 2.2. User Management

- Manage system user accounts.
- Maintain user profile information.
- Manage user groups and access permissions.
- Associate user accounts with organizational information.
- Control access according to assigned permissions.

### 2.3. Basic & Reference Information

- Maintain common reference data.
- Manage organizational classifications.
- Manage geographical information.
- Maintain jobs and organizational positions.
- Manage employment types and statuses.
- Maintain educational classifications.
- Manage insurance categories.
- Manage work shifts.
- Maintain family relationship classifications.

### 2.4. Organizational Structure Management

- Register and manage legal entities.
- Define relationships between companies and organizational units.
- Create hierarchical structures.
- Define parent and subsidiary relationships.
- Manage workplaces.
- Reuse organizational information across other system modules.

## 3. Human Resources Management

The HR application is one of the main business modules of Luminous ERP. It provides structured personnel records and related employment information.

### 3.1. Personnel Records

Each personnel record can contain the following information.

**Personal Information:**

- First and last name.
- Father's name.
- National identification number.
- Identity document number.
- Gender.
- Birth date and birth location.

**Employment Information:**

- Employment type.
- Employment status.
- Recruitment date.
- Termination date.
- Workplace.
- Job and organizational position.
- Personnel category.
- Work shift.

**Contact Information:**

- Residential address.
- Telephone number.
- Mobile number.
- Emergency contact information.
- Email address.

**Financial & Insurance Information:**

- Bank account number.
- Bank card number.
- IBAN.
- Basic insurance information.
- Supplementary insurance information.
- Life and accident insurance information.

**Additional Information:**

- Personnel photograph.
- Personnel signature.
- Association with a system user account.

### 3.2. Family Member Management

- Register personnel family members.
- Maintain personal identification information.
- Define family relationships.
- Record birth dates and gender.
- Maintain supplementary insurance information.
- Associate family records with personnel records.

### 3.3. Education History

- Record education levels.
- Maintain fields of study and specializations.
- Specify educational institutions.
- Record GPA.
- Maintain study start and completion dates.
- Record thesis or project titles.
- Specify graduation status.

### 3.4. Employment History

- Record previous employment history.
- Maintain job titles.
- Specify workplaces.
- Record employment types and statuses.
- Maintain insurance information.
- Record employment start and end dates.

## 4. Management & User Experience

### 4.1. Persian User Interface

The user interface is customized for Persian-speaking users, with right-to-left layouts and localized administrative presentation.

### 4.2. Jalali Calendar

Jalali calendar support is provided for date entry and presentation in supported system components.

### 4.3. Light and Dark Themes

Users can work with either a light or dark interface.

### 4.4. Search & Filtering

Administrative pages provide search, filtering, and sorting capabilities to help users locate information efficiently.

### 4.5. Record Deletion Management

Supported sections use logical deletion instead of immediately removing records from the database. This helps preserve historical information and maintain organizational records.

### 4.6. Record Activity Tracking

Creation and modification information is maintained for supported records, including the responsible user and operation timestamps.

### 4.7. Management Dashboard

The custom dashboard provides an overview of administrative information:

- Record counts for supported models.
- Today's activity statistics.
- Recent activity statistics.
- Last recorded activity.
- Seven-day activity charts.
- Most active contributors.
- Quick access to administrative sections.

## 5. Main Applications & Their Responsibilities

| Application           | Business Purpose                                         |
| --------------------- | -------------------------------------------------------- |
| `App_Settings`        | General settings, users, and shared system functionality |
| `St_BasicInformation` | Reference data and organizational classifications        |
| `St_Infrastructure`   | Legal entities and organizational structures             |
| `St_Hr`               | Human resources and personnel records                    |
| `admin_override`      | Customized administrative navigation structure           |

## 6. Future Business Capabilities

The architecture is intended to support further ERP development.

Potential development areas include:

- Accounting and financial management.
- Accounts receivable and payable.
- Purchasing and procurement.
- Invoices and financial documents.
- Treasury management.
- Warehouse and inventory management.
- Attendance and time tracking.
- Organizational requests and approvals.
- Food and meal management.
- Administrative and organizational workflows.
- Management and operational reporting.

These capabilities are part of the development roadmap and should not be considered fully implemented features of the current version.

---

# Part 2: Technical Documentation & Developer Information

This section is intended for software engineers, Django developers, system architects, and technical teams.

## 7. Technology Stack

| Component            | Technology                             |
| -------------------- | -------------------------------------- |
| Programming Language | Python                                 |
| Backend Framework    | Django 6.1                             |
| Current Database     | SQLite                                 |
| Data Access Layer    | Django ORM                             |
| Administration       | Customized Django Admin                |
| Frontend             | HTML5, CSS3, JavaScript                |
| JavaScript Library   | jQuery                                 |
| Workflow Foundation  | Django Viewflow                        |
| Data Import/Export   | Django Import-Export                   |
| Filtering            | django-filter                          |
| Change History       | django-old-new-history                 |
| Image Processing     | Pillow                                 |
| Static File Serving  | WhiteNoise                             |
| Jalali Calendar      | jdatetime, persiantools, django-jalali |

## 8. Software Architecture

The project follows a modular Django architecture.

### Design Principles

- Modular Architecture
- Reusable Components
- DRY
- Fat Models, Thin Views, Dumb Templates
- ORM Query Optimization
- Separation of Business Domains
- Security by Design
- Incremental Development

### Shared Core Infrastructure

`App_Settings` provides common model structures and reusable application components.

Core mixins include:

- `MainEntityMixin`
- `ForeignKeyEntityMixin`
- `BaseEntityMixin`

These components provide standardized fields and behavior for entity identification, status management, logical deletion, and audit metadata.

## 9. Django Admin Customizations

One of the most significant development areas of Luminous is its extensive customization of Django Admin.

The following capabilities extend the standard Django administration framework.

### 9.1. Reusable Admin Base Classes

- `admin_MainEntityMixin`
- `admin_MainEntityMixin_MasterDetail`
- `admin_ForeignKeyEntityMixin`
- `admin_BaseEntityMixin`

These classes standardize administrative behavior across different models.

### 9.2. Soft Delete System

- Logical record deletion.
- Filtering of deleted records.
- Bulk soft-delete operations.
- Active/inactive status management.
- Soft deletion of inline records.
- Preservation of related records.

### 9.3. Audit Metadata

Automatic management of:

- Creator
- LastModifier
- Creation Date
- Modification Date

### 9.4. Custom Administrative Actions

- Bulk Soft Delete
- Bulk Enable
- Bulk Disable

### 9.5. Custom Master-Detail & Inline Management

- Customized inline forms.
- Parent-child save handling.
- Logical deletion of child records.
- Automatic audit metadata for related records.
- Configurable related-record limits.
- Customized inline querysets.

### 9.6. Changelist Enhancements

- Custom Pagination
- Custom Ordering
- Multi-field Search
- Status Filters
- Custom List Display
- Read-only Audit Fields
- Autocomplete
- Relationship Loading Optimization

### 9.7. Custom Form Widgets

- `BooleanRadioSelect`
- `BooleanSelect`
- `BooleanSelect_IsDeleted`

### 9.8. Admin Override

Custom application and model ordering within the Django Admin sidebar, while preserving Django's permission-based visibility rules.

### 9.9. Change History

Integration of Django Admin logging and `django-old-new-history` for record change-history support.

## 10. Custom Administrative Dashboard

The default Django Admin index page has been extended with custom dashboard functionality.

**Dashboard components:**

- Model information cards.
- Record counters.
- Daily activity statistics.
- Recent activity statistics.
- Last activity information.
- Seven-day activity charts.
- Contributor statistics.
- Quick navigation.

**Custom Template Utilities:**

- `model_count`
- `model_recent_changes`
- `model_today_changes`
- `model_last_activity`
- `model_daily_activity_persian_week`
- `top_contributors`
- `chart_polyline_points`
- `persian_last_activity`

Activity charts are generated using custom SVG components.

## 11. Frontend & Template Customization

Multiple Django Admin templates have been customized or overridden:

- Base Template
- Index / Dashboard
- Change Form
- Change List
- Results
- Sidebar
- Inline
- Pagination
- Search
- Filters
- Fieldsets
- Delete Confirmation
- Authentication Pages
- Password Management
- Widgets
- Error Pages

### UI Architecture

- RTL Layout
- Persian Typography
- Light / Dark Themes
- Responsive CSS
- Custom Administrative Navigation
- Custom Modal and Toast Components

**Bundled Fonts:**

- B Yekan
- Vazir
- IRANSans

## 12. Custom JavaScript Components

| File                       | Responsibility                                                        |
| -------------------------- | --------------------------------------------------------------------- |
| `ModalToast.js`            | Modal dialogs, confirmation dialogs, and toast notifications          |
| `collapse.js`              | Expandable and collapsible administrative sections                    |
| `collapse-inline.js`       | Inline section collapse functionality                                 |
| `HoverFocusDoubleClick.js` | Table row interaction, keyboard focus, and double-click navigation    |
| `ImproveSecurity.js`       | Client-side restrictions on selected browser shortcuts                |
| `jDateTimeToday.js`        | Retrieves the current date from the backend and populates date fields |

**Additional frontend capabilities:**

- jQuery event handling.
- AJAX communication.
- Dynamic form interactions.
- Custom administrative UI behavior.

Some scripts are loaded globally, while others are intended for specific pages or applications.

The restrictions implemented in `ImproveSecurity.js` are client-side deterrents and do not replace server-side security mechanisms.

## 13. APIs & Integration

Application-specific endpoints are available for:

- Retrieving daily quotes.
- Retrieving system and company information.
- Retrieving company logos and login-page messages.
- Retrieving the current date.
- Retrieving the current date and time.

Django Viewflow is included as the foundation for future workflow-oriented functionality.

## 14. Data Management & Validation

### Common Entity Fields

Depending on the entity type:

- Title
- Code
- Order
- Status
- IsDeleted
- Creator
- LastModifier
- Creation Date
- Modification Date

### Validation Capabilities

- Numeric validation.
- Fixed-length numeric validation.
- Iranian National Code validation.
- Active-record uniqueness constraints.
- Related-object selection restrictions.
- File-size validation.
- Model-level business validation.

### File Management

Supported organizational and personnel files include:

- Company logos.
- Letterheads.
- Manager signatures.
- Personnel photographs.
- Personnel signatures.

Custom file-management signals are also used for supported file-replacement and deletion operations.

## 15. Performance & Optimization

The project follows performance-conscious development principles:

- Minimizing unnecessary database queries.
- Using `select_related` and `prefetch_related` where appropriate.
- Optimizing ORM filtering.
- Indexing frequently queried fields.
- Avoiding N+1 query patterns.
- Reusing shared application components.
- Applying server-side validation and access control.

The actual optimization level of each application should be evaluated through testing and profiling rather than assumed from the architectural principles alone.

## 16. Security

The project uses Django's built-in security mechanisms and additional application-level validation.

Security considerations include:

- Django authentication and authorization.
- Input validation.
- Permission management.
- Secure form handling.
- CSRF protection.
- ORM-based query construction to prevent SQL injection.
- Safe HTML output and XSS prevention.
- Treating client-side restrictions as supplementary controls only.

## 17. Development Status & Roadmap

The current project source includes the core settings, basic information, organizational infrastructure, and human resources applications.

Further development areas include financial management, accounting, procurement, inventory, attendance, organizational requests, and workflow-driven business operations.

**Important:** The presence of a library or infrastructure component in the project does not imply that every related business feature has already been implemented.

## License

Proprietary — Copyright (c) 2026 Reza Mezerji. All rights reserved.

See [LICENSE](LICENSE) for the full text.
