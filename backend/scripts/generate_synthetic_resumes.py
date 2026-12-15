"""Generate the SYNTHETIC resume dataset (PDF + DOCX) in data/synthetic/resumes/.

Every person, company, email and phone number here is made up (emails use example.com).
Never put real resumes in this repository.

Run from backend/:   uv run python -m scripts.generate_synthetic_resumes

Headings vary on purpose ("Skills" / "Technical Skills", "Experience" / "Work Experience"...)
so the section parser (Phase 4 Step 2) is tested on realistic differences.
"""

from dataclasses import dataclass, field
from pathlib import Path

import docx
import pymupdf

OUTPUT_DIR = Path(__file__).resolve().parents[2] / "data" / "synthetic" / "resumes"


@dataclass(frozen=True)
class Job:
    title: str
    company: str
    period: str
    bullets: list[str]


@dataclass(frozen=True)
class SyntheticResume:
    file_stem: str
    file_type: str  # "pdf" or "docx"
    name: str
    email: str
    phone: str
    location: str
    summary: str
    skills: list[str]
    jobs: list[Job]
    education: list[str]
    headings: dict[str, str] = field(default_factory=dict)  # override default heading text
    skills_as_table: bool = False  # DOCX only: put skills in a table (tests table extraction)

    def heading(self, key: str) -> str:
        defaults = {
            "summary": "Summary",
            "skills": "Skills",
            "experience": "Experience",
            "education": "Education",
        }
        return self.headings.get(key, defaults[key])


RESUMES: list[SyntheticResume] = [
    SyntheticResume(
        file_stem="priya_sharma",
        file_type="pdf",
        name="Priya Sharma",
        email="priya.sharma@example.com",
        phone="+91 90000 00001",
        location="Mumbai",
        summary="Backend engineer with 5 years of experience building Python APIs for fintech.",
        skills=["Python", "FastAPI", "PostgreSQL", "Redis", "Docker", "AWS"],
        jobs=[
            Job(
                "Senior Backend Engineer",
                "Nimbus Payments",
                "Jan 2022 - Present",
                [
                    "Built FastAPI services handling 2 million requests per day.",
                    "Cut p95 latency by 40% with Redis caching.",
                ],
            ),
            Job(
                "Backend Engineer",
                "Orbit Retail Tech",
                "Jul 2019 - Dec 2021",
                ["Designed PostgreSQL schemas and Alembic migrations."],
            ),
        ],
        education=["B.Tech, Computer Science - Example Institute of Technology, 2019"],
    ),
    SyntheticResume(
        file_stem="arjun_mehta",
        file_type="pdf",
        name="Arjun Mehta",
        email="arjun.mehta@example.com",
        phone="+91 90000 00002",
        location="Pune",
        summary="Full stack developer, 3 years, React and Node.js, learning Python.",
        skills=["JavaScript", "TypeScript", "React", "Next.js", "Node.js", "PostgreSQL"],
        jobs=[
            Job(
                "Full Stack Developer",
                "Bluefin Labs",
                "Mar 2022 - Present",
                ["Shipped a Next.js dashboard used by 300 internal users."],
            ),
            Job(
                "Junior Developer",
                "Sample Soft Pvt Ltd",
                "Jun 2021 - Feb 2022",
                ["Maintained Express.js REST APIs."],
            ),
        ],
        education=["B.E., Information Technology - Demo University, 2021"],
        headings={"skills": "Technical Skills", "experience": "Work Experience"},
    ),
    SyntheticResume(
        file_stem="kavya_reddy",
        file_type="pdf",
        name="Kavya Reddy",
        email="kavya.reddy@example.com",
        phone="+91 90000 00003",
        location="Hyderabad",
        summary="Data engineer with 7 years in ETL pipelines and analytics platforms.",
        skills=["Python", "SQL", "Apache Spark", "Airflow", "AWS", "Kafka"],
        # Many jobs and bullets: this one spans TWO pages (tests multi-page extraction).
        jobs=[
            Job(
                f"Data Engineer {level}",
                company,
                period,
                [f"Built pipeline number {n} processing daily batch data." for n in range(1, 11)],
            )
            for level, company, period in [
                ("III", "Lakeside Analytics", "2023 - Present"),
                ("II", "Northwind Data", "2020 - 2023"),
                ("I", "Example Insights", "2018 - 2020"),
                ("Intern", "Demo Corp", "2017 - 2018"),
            ]
        ],
        education=[
            "M.Tech, Data Science - Sample Institute, 2017",
            "B.Sc, Mathematics - Demo College, 2015",
        ],
        headings={"experience": "Professional Experience"},
    ),
    SyntheticResume(
        file_stem="rohan_das",
        file_type="pdf",
        name="Rohan Das",
        email="rohan.das@example.com",
        phone="+91 90000 00004",
        location="Kolkata",
        summary="Fresher with internship experience in Python and machine learning.",
        skills=["Python", "Pandas", "scikit-learn", "Git"],
        jobs=[
            Job(
                "ML Intern",
                "Example AI Labs",
                "Jan 2026 - Jun 2026",
                ["Trained a text classifier on synthetic data."],
            )
        ],
        education=["B.Tech, Computer Science - Demo Institute, 2026"],
        headings={"summary": "Profile"},
    ),
    SyntheticResume(
        file_stem="sneha_kulkarni",
        file_type="docx",
        name="Sneha Kulkarni",
        email="sneha.kulkarni@example.com",
        phone="+91 90000 00005",
        location="Bengaluru",
        summary="Python developer with 4 years of Django and FastAPI experience.",
        skills=["Python", "Django", "FastAPI", "Celery", "PostgreSQL", "Docker"],
        jobs=[
            Job(
                "Python Developer",
                "Greenleaf Software",
                "Apr 2022 - Present",
                ["Moved slow report generation to Celery workers."],
            ),
            Job(
                "Software Engineer",
                "Example Systems",
                "Aug 2020 - Mar 2022",
                ["Built Django admin tools for operations teams."],
            ),
        ],
        education=["B.E., Computer Engineering - Sample University, 2020"],
        skills_as_table=True,
    ),
    SyntheticResume(
        file_stem="vikram_singh",
        file_type="docx",
        name="Vikram Singh",
        email="vikram.singh@example.com",
        phone="+91 90000 00006",
        location="Delhi",
        summary="DevOps engineer, 6 years, Kubernetes and CI/CD.",
        skills=["Kubernetes", "Docker", "Terraform", "GitHub Actions", "AWS", "Linux"],
        jobs=[
            Job(
                "DevOps Engineer",
                "Cloudpeak Infra",
                "2021 - Present",
                ["Ran 40 microservices on Kubernetes.", "Built GitHub Actions pipelines."],
            ),
            Job(
                "System Administrator",
                "Demo Hosting",
                "2018 - 2021",
                ["Managed Linux servers."],
            ),
        ],
        education=["B.Tech, Electronics - Example College, 2018"],
        headings={"skills": "Core Competencies", "experience": "Employment History"},
    ),
    SyntheticResume(
        file_stem="ananya_iyer",
        file_type="docx",
        name="Ananya Iyer",
        email="ananya.iyer@example.com",
        phone="+91 90000 00007",
        location="Chennai",
        summary="GenAI engineer building RAG systems with embeddings and vector search.",
        skills=["Python", "LLMs", "RAG", "Sentence Transformers", "pgvector", "FastAPI"],
        jobs=[
            Job(
                "AI Engineer",
                "Example GenAI Studio",
                "2024 - Present",
                ["Built a RAG assistant over 50,000 synthetic documents."],
            ),
            Job(
                "Python Developer",
                "Sample Analytics",
                "2021 - 2024",
                ["Wrote data APIs in FastAPI."],
            ),
        ],
        education=["M.Sc, Computer Science - Demo University, 2021"],
    ),
    SyntheticResume(
        file_stem="farhan_qureshi",
        file_type="docx",
        name="Farhan Qureshi",
        email="farhan.qureshi@example.com",
        phone="+91 90000 00008",
        location="Ahmedabad",
        summary="QA automation engineer with 3 years in Python test frameworks.",
        skills=["Python", "Pytest", "Selenium", "Playwright", "Jenkins"],
        jobs=[
            Job(
                "QA Automation Engineer",
                "Example Quality Labs",
                "2023 - Present",
                ["Automated 800 regression tests with Pytest and Playwright."],
            )
        ],
        education=["B.Sc, Computer Science - Sample College, 2022"],
        skills_as_table=True,
    ),
]


def resume_lines(resume: SyntheticResume) -> list[str]:
    """The resume as plain lines: the same content for PDF and DOCX."""
    lines = [
        resume.name,
        f"Email: {resume.email} | Phone: {resume.phone} | Location: {resume.location}",
        "",
        resume.heading("summary").upper(),
        resume.summary,
        "",
        resume.heading("skills").upper(),
        ", ".join(resume.skills),
        "",
        resume.heading("experience").upper(),
    ]
    for job in resume.jobs:
        lines.append(f"{job.title} - {job.company} ({job.period})")
        lines.extend(f"- {bullet}" for bullet in job.bullets)
        lines.append("")
    lines.append(resume.heading("education").upper())
    lines.extend(resume.education)
    return lines


def write_pdf(resume: SyntheticResume, path: Path) -> None:
    """Write text lines onto A4 pages, starting a new page when the current one is full."""
    page_width, page_height = pymupdf.paper_size("a4")
    margin, line_height = 56, 16
    with pymupdf.open() as document:  # a new, empty PDF
        page = document.new_page(width=page_width, height=page_height)
        y = margin
        for line in resume_lines(resume):
            if y > page_height - margin:
                page = document.new_page(width=page_width, height=page_height)
                y = margin
            is_name = line == resume.name
            page.insert_text((margin, y), line, fontsize=16 if is_name else 10.5)
            y += line_height * (1.6 if is_name else 1)
        document.save(path, garbage=4, deflate=True)


def write_docx(resume: SyntheticResume, path: Path) -> None:
    document = docx.Document()
    document.add_heading(resume.name, level=0)  # level 0 = title style
    document.add_paragraph(
        f"Email: {resume.email} | Phone: {resume.phone} | Location: {resume.location}"
    )

    document.add_heading(resume.heading("summary").upper(), level=1)
    document.add_paragraph(resume.summary)

    document.add_heading(resume.heading("skills").upper(), level=1)
    if resume.skills_as_table:
        table = document.add_table(rows=0, cols=3)
        for start in range(0, len(resume.skills), 3):
            cells = table.add_row().cells
            for cell, skill in zip(cells, resume.skills[start : start + 3], strict=False):
                cell.text = skill
    else:
        document.add_paragraph(", ".join(resume.skills))

    document.add_heading(resume.heading("experience").upper(), level=1)
    for job in resume.jobs:
        document.add_paragraph(f"{job.title} - {job.company} ({job.period})")
        for bullet in job.bullets:
            document.add_paragraph(bullet, style="List Bullet")

    document.add_heading(resume.heading("education").upper(), level=1)
    for line in resume.education:
        document.add_paragraph(line)
    document.save(str(path))


def generate(output_dir: Path = OUTPUT_DIR) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for resume in RESUMES:
        path = output_dir / f"{resume.file_stem}.{resume.file_type}"
        (write_pdf if resume.file_type == "pdf" else write_docx)(resume, path)
        paths.append(path)
    return paths


if __name__ == "__main__":
    for written in generate():
        print(f"wrote {written.relative_to(OUTPUT_DIR.parents[2])}")
