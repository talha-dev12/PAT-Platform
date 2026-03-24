import json
import random
from datetime import datetime, timezone

from .extensions import db
from .models import (
    LearningProgress,
    PhishingScenario,
    QuizAttempt,
    QuizQuestion,
    QuizResponse,
    SimulationAction,
    User,
)


def seed_initial_data() -> None:
    _seed_users()
    _seed_quiz_questions()
    _seed_scenarios()
    db.session.commit()


def _seed_users() -> None:
    profiles = [
        ("admin", "admin123", "admin", "System Admin", "Security Administrator", "IT"),
        ("employee1", "pass123", "employee", "Ali Raza", "Shop Owner", "Management"),
        ("employee2", "pass123", "employee", "Sara Khan", "Accounts Assistant", "Finance"),
        ("employee3", "pass123", "employee", "Bilal Ahmad", "Warehouse Manager", "Operations"),
        ("employee4", "pass123", "employee", "Nadia Tariq", "HR Officer", "Human Resources"),
        ("employee5", "pass123", "employee", "Hassan Iqbal", "Sales Executive", "Sales"),
        ("employee6", "pass123", "employee", "Ayesha Javed", "Procurement Officer", "Procurement"),
        ("employee7", "pass123", "employee", "Umar Farooq", "Customer Support Lead", "Support"),
        ("employee8", "pass123", "employee", "Zainab Malik", "Marketing Coordinator", "Marketing"),
    ]
    for username, password, role, full_name, title, dept in profiles:
        user = User(
            username=username,
            role=role,
            full_name=full_name,
            job_title=title,
            department=dept,
        )
        user.set_password(password)
        db.session.add(user)
        if role == "employee":
            db.session.add(LearningProgress(user=user, completed=False))


def _seed_quiz_questions() -> None:
    questions = [
        ("Which sign is most suspicious in an email?", "Professional greeting", "Urgent demand for immediate action", "Company logo", "Known colleague name", "B", "Urgency is a classic phishing pressure tactic."),
        ("What should you check first when receiving an unexpected payment request?", "Font style", "Email color", "Sender address domain", "Email length", "C", "Spoofed domains are common in invoice and payment scams."),
        ("A password reset email asks you to click a link now. Best first step?", "Click quickly", "Reply with password", "Verify through official portal", "Forward to all staff", "C", "Always verify password resets through trusted channels."),
        ("What is CEO fraud?", "A software bug", "Impersonating senior leaders for money/data", "CEO travel expense", "Newsletter spam", "B", "Attackers impersonate executives to bypass controls."),
        ("Which URL is more suspicious?", "https://company.com/login", "https://secure-company.co/login", "https://company-support-login.biz/secure", "https://intranet.company.com", "C", "Lookalike or unusual domains are strong phishing indicators."),
        ("What is the safest response to unknown attachments?", "Open and inspect", "Download and scan later", "Delete or report before opening", "Reply asking if safe", "C", "Unknown attachments may contain malware and should be reported."),
        ("Why do attackers use authority language?", "To improve grammar", "To reduce suspicion and force compliance", "To help users", "To shorten emails", "B", "Authority pressure increases success of social engineering."),
        ("If an email asks for confidential payroll data, what is best?", "Send partial data", "Verify through policy-approved channel", "Ignore policy", "Call number in email footer only", "B", "Sensitive requests must follow approved verification procedures."),
        ("What is spear phishing?", "Random SMS spam", "Mass marketing", "Targeted phishing tailored to a person/role", "Antivirus alert", "C", "Spear phishing uses personalized details to appear trustworthy."),
        ("Which action best reduces phishing risk?", "Reuse passwords", "Ignore security training", "Enable reporting and verify suspicious messages", "Disable MFA", "C", "Reporting and verification are core defenses."),
    ]
    for q in questions:
        db.session.add(
            QuizQuestion(
                text=q[0],
                option_a=q[1],
                option_b=q[2],
                option_c=q[3],
                option_d=q[4],
                correct_option=q[5],
                explanation=q[6],
            )
        )


def _seed_scenarios() -> None:
    scenarios = [
        ("Urgent Invoice Approval", "BEC", "ceo.finance@executive-corp.com", "Approve Invoice #7781 Today", "<p>Please process this payment in the next 15 minutes to avoid legal penalties.</p><p>Use the attached bank details immediately.</p>", True, "Unusual sender domain", "Extreme urgency", "Bypasses standard process", "This is likely Business Email Compromise using urgency and authority."),
        ("Password Reset Alert", "Credential Theft", "it-helpdesk@company-secure-login.com", "Password Reset Required", "<p>Your mailbox will be disabled unless you <a href='#'>reset your password now</a>.</p>", True, "Lookalike domain", "Threat language", "External reset link", "Legitimate IT resets use official internal tools."),
        ("Courier Delivery Notice", "Malware Attachment", "delivery@fastcourier-support.com", "Package Delay - Action Needed", "<p>Your package is delayed. Download attached form and confirm details.</p>", True, "Unexpected attachment", "Unrelated business context", "External sender", "Unexpected downloadable files are a malware risk."),
        ("Vendor Bank Detail Change", "Invoice Fraud", "accounts@trusted-vendor-payments.com", "Updated Account Information", "<p>Our bank account changed. Use this new account for all future transfers.</p>", True, "Sensitive financial change", "No verification channel", "Pressure for immediate update", "Always verify bank changes via known phone contact."),
        ("HR Benefits Update", "Data Harvesting", "hr-notice@benefitsportal-verify.net", "Confirm Employee Benefits", "<p>Complete your benefits form with CNIC and payroll details.</p>", True, "Requests sensitive data", "Untrusted portal", "Mismatched HR process", "Sensitive personal data should not be sent through unverified email."),
        ("Shared Drive Access", "Credential Theft", "collab@company-sharepoint-help.org", "Document Access Expired", "<p>Re-validate account access <a href='#'>here</a> to continue viewing files.</p>", True, "Non-corporate link", "Impersonates known platform", "Urgency cue", "Always access shared drives directly, not from unknown links."),
        ("Internal IT Maintenance", "Legitimate", "it.support@company.com", "Scheduled Maintenance Notification", "<p>IT maintenance is planned this weekend. No action is required from staff.</p>", False, "Corporate domain", "No urgent request", "No suspicious link or attachment", "This appears safe and informational."),
        ("Client Contract Review", "CEO Fraud", "director.office@company-boardmail.com", "Confidential Contract Needed", "<p>I need this confidential contract by 5 PM. Reply with file immediately.</p>", True, "Executive impersonation", "Confidential pressure", "Unusual request channel", "This is likely executive impersonation to exfiltrate data."),
    ]
    for s in scenarios:
        db.session.add(
            PhishingScenario(
                title=s[0],
                category=s[1],
                sender=s[2],
                subject=s[3],
                body_html=s[4],
                is_phishing=s[5],
                indicator_1=s[6],
                indicator_2=s[7],
                indicator_3=s[8],
                explanation=s[9],
            )
        )


def run_evaluation_mode() -> dict:
    employees = User.query.filter_by(role="employee").all()
    questions = QuizQuestion.query.all()
    scenarios = PhishingScenario.query.all()

    for user in employees:
        QuizAttempt.query.filter_by(user_id=user.id).delete()
        SimulationAction.query.filter_by(user_id=user.id).delete()
        progress = LearningProgress.query.filter_by(user_id=user.id).first()
        if progress:
            progress.completed = True
            progress.completed_at = datetime.now(timezone.utc)

        pre_score = random.randint(3, 5)
        post_score = min(10, pre_score + random.randint(3, 5))
        _create_quiz_attempt(user.id, "pre", pre_score, questions)
        _create_quiz_attempt(user.id, "post", post_score, questions)

        for scenario in scenarios:
            pre_action = random.choice(["click_link", "download_attachment", "mark_safe", "reply"])
            post_action = random.choice(["mark_safe", "mark_safe", "open_email", "mark_safe"])
            db.session.add(
                SimulationAction(
                    user_id=user.id,
                    scenario_id=scenario.id,
                    phase="pre",
                    action=pre_action,
                    was_risky=pre_action in {"click_link", "download_attachment", "reply"} and scenario.is_phishing,
                    feedback="Auto-generated in evaluation mode.",
                )
            )
            db.session.add(
                SimulationAction(
                    user_id=user.id,
                    scenario_id=scenario.id,
                    phase="post",
                    action=post_action,
                    was_risky=post_action in {"click_link", "download_attachment", "reply"} and scenario.is_phishing,
                    feedback="Auto-generated in evaluation mode.",
                )
            )

    db.session.commit()

    pre_avg = _average_score("pre")
    post_avg = _average_score("post")
    click_pre = _average_click("pre")
    click_post = _average_click("post")
    summary = {
        "employees": len(employees),
        "pre_avg_score": pre_avg,
        "post_avg_score": post_avg,
        "improvement_percent": round(((post_avg - pre_avg) / 10) * 100, 2) if pre_avg else 0,
        "pre_click_rate": click_pre,
        "post_click_rate": click_post,
        "click_reduction": round(click_pre - click_post, 2),
    }
    return summary


def _create_quiz_attempt(user_id: int, phase: str, score: int, questions: list[QuizQuestion]) -> None:
    attempt = QuizAttempt(user_id=user_id, phase=phase, score=score, total=10)
    db.session.add(attempt)
    db.session.flush()
    correct_ids = {q.id for q in random.sample(questions, score)}
    for q in questions:
        is_correct = q.id in correct_ids
        selected = q.correct_option if is_correct else random.choice([o for o in ["A", "B", "C", "D"] if o != q.correct_option])
        db.session.add(
            QuizResponse(
                attempt_id=attempt.id,
                question_id=q.id,
                selected_option=selected,
                is_correct=is_correct,
            )
        )


def _average_score(phase: str) -> float:
    attempts = QuizAttempt.query.filter_by(phase=phase).all()
    if not attempts:
        return 0.0
    return round(sum(a.score for a in attempts) / len(attempts), 2)


def _average_click(phase: str) -> float:
    actions = SimulationAction.query.filter_by(phase=phase).all()
    if not actions:
        return 0.0
    risky = [a for a in actions if a.was_risky]
    return round((len(risky) / len(actions)) * 100, 2)
