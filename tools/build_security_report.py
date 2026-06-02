from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "Data_Security_Classwork_3_Report.docx"
PDF_OUT = ROOT / "Data_Security_Classwork_3_Report.pdf"


CONTENT = [
    ("h1", "Project Summary"),
    (
        "p",
        "This Flask and SQLite website includes login, registration, user/admin roles, "
        "credit card records, password reset, and an educational SQL Injection demo. "
        "For Classwork 3, the active SQL Injection risk was removed while keeping a safe "
        "explanation page for the defense.",
    ),
    ("h1", "What Was Vulnerable Before"),
    (
        "p",
        "The dangerous pattern is building SQL by joining user text directly into the command. "
        "If a username field accepts SQL syntax, an attacker can change the WHERE clause and "
        "bypass the password check.",
    ),
    ("code", "Example payload: ' OR 1=1 --"),
    ("code", "Old pattern: WHERE username = '&lt;user input&gt;' AND password_hash = '&lt;password hash&gt;'"),
    ("h1", "Mitigation Performed"),
    ("li", "Parameterized queries: all user-controlled values are passed through SQLite placeholders such as ? instead of being concatenated into SQL strings."),
    ("li", "Input validation: suspicious SQL characters and keywords are rejected in username, password, and registration fields as a second defense layer."),
    ("li", "Safe demo route: /vulnerable-login now explains the old attack but does not execute vulnerable SQL, log in an attacker, or expose private tables."),
    ("li", "Safe error handling: login failures use the generic message Invalid input or login failed. Raw database errors are not shown to users."),
    ("li", "Password protection: new and upgraded passwords use Werkzeug password hashing, with temporary support for old SHA-256 hashes so existing users are not broken."),
    ("h1", "Main Code Change"),
    ("p", "The database layer now searches users with a parameterized query:"),
    ("code", 'cursor.execute("SELECT id, username, password_hash, role, status FROM users WHERE username = ?", (username,))'),
    (
        "p",
        "The SQL command and the submitted value are sent separately. The database treats input "
        "like ' OR 1=1 -- as a username value, not as executable SQL code. Because the attacker "
        "cannot change the query structure, the login bypass does not work.",
    ),
    ("h1", "Characters And Patterns Checked"),
    ("p", "The validation layer blocks common SQL Injection signs, including:"),
    ("li", "single quote '"),
    ("li", 'double quote "'),
    ("li", "semicolon ;"),
    ("li", "SQL comments --, /*, and */"),
    ("li", "OR 1=1"),
    ("li", "UNION SELECT"),
    ("li", "SELECT"),
    ("li", "DROP"),
    ("li", "INSERT"),
    ("li", "DELETE"),
    ("li", "UPDATE"),
    ("li", "xp_"),
    ("li", "information_schema"),
    (
        "p",
        "This blacklist is not the main defense because attackers can sometimes bypass filters. "
        "It helps reject obvious attacks early, while parameterized queries provide the real protection.",
    ),
    ("h1", "Three Additional Theoretical Defenses"),
    ("h2", "1. Use an ORM"),
    (
        "p",
        "An ORM such as SQLAlchemy lets the programmer build database operations with objects and "
        "structured API calls. This reduces the chance of accidentally writing raw SQL with user input.",
    ),
    ("h2", "2. Least Privilege Database Access"),
    (
        "p",
        "The application should connect to the database using an account with only the permissions "
        "it needs. If an injection bug exists, least privilege limits the damage because the account "
        "cannot drop tables or access unrelated data.",
    ),
    ("h2", "3. Web Application Firewall"),
    (
        "p",
        "A WAF can inspect HTTP requests and block common SQL Injection payloads before they reach "
        "the Flask application. It is useful as an extra external layer, but it must not replace "
        "secure coding with prepared statements.",
    ),
    ("h1", "Testing"),
    ("p", "The security test suite verifies:"),
    ("li", "Valid admin login still works."),
    ("li", "Wrong passwords do not authenticate and show the generic login failure message."),
    ("li", "SQL Injection payloads are blocked on login, including admin' OR '1'='1, ' OR 1=1 --, and admin'; DROP TABLE users; --."),
    ("li", "The database user table remains intact after attack attempts."),
    ("li", "The demo route does not log in attackers or leak credit card tables."),
    ("li", "Malicious registration usernames are rejected."),
    ("p", "Latest local result: 5 tests ran successfully with unittest."),
]


def set_run(run, bold=False, size=11, color="000000", font="Calibri"):
    run.bold = bold
    run.font.name = font
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)


def add_heading(doc, text, level=1):
    paragraph = doc.add_paragraph()
    paragraph.style = f"Heading {level}"
    run = paragraph.add_run(text)
    set_run(run, bold=True, size=16 if level == 1 else 13, color="2E74B5")
    return paragraph


def add_body(doc, text):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(6)
    paragraph.paragraph_format.line_spacing = 1.1
    run = paragraph.add_run(text)
    set_run(run)
    return paragraph


def add_bullet(doc, text):
    paragraph = doc.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.space_after = Pt(4)
    run = paragraph.add_run(text)
    set_run(run)
    return paragraph


def add_code(doc, text):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Inches(0.25)
    paragraph.paragraph_format.space_after = Pt(6)
    run = paragraph.add_run(text)
    set_run(run, size=10, font="Consolas", color="1F4D78")
    return paragraph


def build():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    styles = doc.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(11)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(3)
    run = title.add_run("Data Security - Classwork 3")
    set_run(run, bold=True, size=20, color="0B2545")

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(12)
    run = subtitle.add_run("SQL Injection Mitigation Report")
    set_run(run, size=12, color="555555")

    add_body(doc, "Website link: http://127.0.0.1:5000")
    add_body(doc, "Team members and IDs: Add partner names and IDs here before submission.")

    for kind, text in CONTENT:
        if kind == "h1":
            add_heading(doc, text)
        elif kind == "h2":
            add_heading(doc, text, 2)
        elif kind == "li":
            add_bullet(doc, text)
        elif kind == "code":
            add_code(doc, text.replace("&lt;", "<").replace("&gt;", ">"))
        else:
            add_body(doc, text)

    build_pdf()
    try:
        doc.save(OUT)
        print(OUT)
    except PermissionError:
        print(f"Skipped locked DOCX: {OUT}")
    print(PDF_OUT)


def build_pdf():
    styles = getSampleStyleSheet()
    normal = ParagraphStyle("NormalReport", parent=styles["Normal"], fontName="Helvetica", fontSize=10.5, leading=13, spaceAfter=6)
    heading = ParagraphStyle("HeadingReport", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=15, leading=18, textColor=colors.HexColor("#2E74B5"), spaceBefore=12, spaceAfter=6)
    subheading = ParagraphStyle("SubHeadingReport", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12.5, leading=15, textColor=colors.HexColor("#1F4D78"), spaceBefore=8, spaceAfter=4)
    code = ParagraphStyle("CodeReport", parent=normal, fontName="Courier", fontSize=8.5, leading=11, leftIndent=0.25 * inch, textColor=colors.HexColor("#1F4D78"), spaceAfter=6)
    bullet = ParagraphStyle("BulletReport", parent=normal, leftIndent=0.25 * inch, firstLineIndent=-0.12 * inch, spaceAfter=4)
    title_style = ParagraphStyle("TitleReport", parent=normal, fontName="Helvetica-Bold", fontSize=20, leading=24, alignment=TA_CENTER, textColor=colors.HexColor("#0B2545"), spaceAfter=3)
    subtitle_style = ParagraphStyle("SubtitleReport", parent=normal, fontName="Helvetica", fontSize=12, leading=14, alignment=TA_CENTER, textColor=colors.HexColor("#555555"), spaceAfter=12)

    story = [
        Paragraph("Data Security - Classwork 3", title_style),
        Paragraph("SQL Injection Mitigation Report", subtitle_style),
        Paragraph("Website link: http://127.0.0.1:5000", normal),
        Paragraph("Team members and IDs: Add partner names and IDs here before submission.", normal),
        Spacer(1, 0.05 * inch),
    ]

    for kind, text in CONTENT:
        text = text.replace("&lt;", "&amp;lt;").replace("&gt;", "&amp;gt;")
        if kind == "h1":
            story.append(Paragraph(text, heading))
        elif kind == "h2":
            story.append(Paragraph(text, subheading))
        elif kind == "li":
            story.append(Paragraph(f"- {text}", bullet))
        elif kind == "code":
            story.append(Paragraph(text, code))
        else:
            story.append(Paragraph(text, normal))

    pdf = SimpleDocTemplate(
        str(PDF_OUT),
        pagesize=letter,
        rightMargin=inch,
        leftMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
        title="Data Security - Classwork 3",
    )
    pdf.build(story)


if __name__ == "__main__":
    build()
