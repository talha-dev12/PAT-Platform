<<<<<<< HEAD
# PATS Platform (MSc Prototype - Full Implementation Pass)

Phishing Awareness Training and Simulation (PATS) platform built with Flask for SME employee cybersecurity training and evaluation.

## Tech Stack

- Backend: Python + Flask
- Database: SQLite + SQLAlchemy + Flask-SQLAlchemy
- Auth: Flask-Login (session-based)
- Frontend: HTML5, CSS3, Bootstrap 5, vanilla JavaScript, Chart.js

## Project Structure

```text
saqib/
  app/
    __init__.py
    extensions.py
    models.py
    seed.py
    utils.py
    auth/routes.py
    main/routes.py
    employee/routes.py
    admin/routes.py
    templates/
      base.html
      auth/login.html
      employee/*.html
      admin/*.html
    static/
      css/styles.css
      js/charts.js
  scripts/init_db.py
  run.py
  requirements.txt
```

## Setup and Run (Windows / PowerShell)

1. Move to project root:
   ```powershell
   cd D:\Projects\saqib
   ```
2. Create and activate virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Initialize database (choose one):
   ```powershell
   python scripts\init_db.py
   ```
   or
   ```powershell
   python -m flask --app .\run.py init-db
   ```
5. Run app:
   ```powershell
   python run.py
   ```
6. Open [http://127.0.0.1:5000](http://127.0.0.1:5000)

## Demo Credentials

- Admin: `admin` / `admin123`
- Employees: `employee1` to `employee8` / `pass123`

## Features Implemented

### 1) Dual Interface

- Admin Dashboard
- Employee Portal

### 2) Three Core Modules

- **Interactive Educational Module**
  - 10 phishing-awareness quiz questions (pre/post)
  - Immediate per-question explanatory feedback
  - Learning page with 10 phishing signs
  - Score storage for pre/post comparison

- **Simulated Phishing Email Exercise Module**
  - 8 realistic safe simulation scenarios (no real emails sent)
  - Inbox-style scenario cards
  - Suspicious indicators via hover titles
  - User actions: open, click, download, reply, mark safe
  - Immediate feedback and click-risk tracking

- **Feedback & Progress Tracking Dashboard**
  - Employee: personal scores, click behavior, risk score
  - Admin: per-user logs, organizational metrics, before/after chart
  - Chart.js bar chart for pre vs post comparison

### 3) Fictional SME Employee Simulation Support

- Preloaded 8 fictional employee personas with job roles
- Admin "Run Evaluation Mode" auto-generates:
  - pre/post quiz data
  - pre/post simulation actions
  - metrics for Chapter 5 analysis

### 4) User Management and Security

- Session-based login
- Password hashing via Werkzeug
- Route protection with Flask-Login
- Role-based access checks

### 5) UI/UX

- Corporate blue responsive interface
- Sidebar navigation based on role
- Clear training flow:
  - Pre-Quiz -> Learning -> Simulations -> Post-Quiz -> Results
- Explanatory text on each workflow page
- Tooltips for suspicious indicators in simulation email details
- Professional error pages for 403, 404, and 500 states

### 6) Evaluation-Ready Analytics Extensions

- Admin now includes:
  - per-scenario pre/post risky click analytics
  - trend line chart for scenario-level reduction
  - printable report view for export as PDF (`Print -> Save as PDF`)

## Evaluation Evidence Targets

- Evaluation mode is designed to produce:
  - >=25% average quiz improvement
  - reduction in phishing click rate

## Week 13 User Guide (Prototype Operation)

1. Admin runs `init-db`.
2. Employee logs in and completes full training sequence.
3. Employee checks results page for progress/risk.
4. Admin reviews dashboard trends and user details.
5. Admin runs evaluation mode and captures aggregate metrics.

## Screenshots Placeholders

Add screenshots to the dissertation appendix from:

1. Login screen
2. Employee dashboard
3. Pre-quiz page
4. Learning module page
5. Simulation scenario detail page
6. Immediate simulation feedback page
7. Employee results page
8. Admin dashboard with chart
9. Admin user detail logs
10. Evaluation mode results page

## Validation Checklist (for max marks demo)

1. Login as `employee1` and complete:
   - pre-quiz
   - learning module
   - all simulation scenarios
   - post-quiz
2. Open `Results` and verify:
   - pre vs post scores
   - pre/post click rates
   - risk score
3. Login as `admin` and verify:
   - org-level improvement metric
   - click-rate reduction metric
   - per-user table and details
   - per-scenario trend chart and metrics table
4. Run `Run Evaluation Mode` and verify:
   - >=25% average score improvement
   - reduced post-training risky click rate
5. Open printable report and save PDF for appendix evidence.

## Nielsen Heuristic Mapping (for Chapter 5)

- **Visibility of system status:** immediate quiz/simulation feedback and flash alerts.
- **Match with real world:** realistic SME email scenarios and role-based personas.
- **User control and freedom:** clear navigation and repeatable training steps.
- **Consistency and standards:** shared card layouts, action patterns, and labels.
- **Error prevention:** suspicious indicator tooltips and cautious action prompts.
- **Recognition over recall:** guided step-by-step training flow and labeled dashboards.
- **Flexibility and efficiency:** admin summary + detailed logs for different audiences.
- **Aesthetic and minimalist design:** clean Bootstrap layout, focused content blocks.
- **Help users recover from errors:** custom error pages with recovery navigation.
- **Help and documentation:** complete README and operational user guide flow.

## Notes

- This prototype is intentionally safe and local only.
- No real email transmission is performed.
- PDF export is supported through printable report page using browser Print to PDF.
=======
# PAT-Platform
>>>>>>> c380d20100e8ba4cc0b45db83d462cf67d6c8ccf
