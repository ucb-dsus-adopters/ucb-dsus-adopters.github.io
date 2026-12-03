"""mkdocs-macros hook module.

Defines the per-course and per-module variables that drive the shared instruction blocks in
``docs/_shared/``. The shared blocks are pulled into course/guide pages with
Jinja2 ``{% include %}`` (provided by mkdocs-macros), so any ``{{ ... }}``
references inside them are resolved against the context set on the host page.

Pattern on a course page:

    {% set c = courses.data8 %}
    {% include 'canvas-rewriter.md' %}

The included block then refers to ``c.materials_repo``, ``c.solutions_repo``,
etc. Common values that do not vary by course (grader URL, rewriter URL, support
email) are exposed as top-level variables.

Licensing is deliberately NOT modeled here. Each course states its own license
directly on its page, since licenses differ per course (and per content type).
"""

import shutil
from pathlib import Path

# Values shared by every course / guide page.
COMMON = {
    "support_email": "ds-help@berkeley.edu",
    "grader_url": "https://grader.datahub.berkeley.edu/",
    "rewriter_url": "https://ucb-dsus-adopters.github.io/tools/canvas-rewriter/",
    "grader_web_url": "https://ucb-dsus-adopters.github.io/tools/otter-grader/",
    "otter_org_url": "https://github.com/orgs/otter-service-stdalone",
    "default_hub": "datahub.berkeley.edu",
}

# Per-course variables. Only the keys that actually differ between courses live
# here; everything genuinely shared stays in the snippet text itself.
COURSES = {
    "data8": {
        "title": "Data 8",
        "page": "data8/adoption.md",
        "level": "Introductory (first-year)",
        "prerequisites": "None: no programming, statistics, or math beyond high school",
        "format": "14 weeks of lectures, labs, homework, and 3 projects",
        "language": "Python",
        "includes": "Notebooks and solutions, lecture videos, Canvas template, Otter autograding",
        "license": "Materials CC BY-NC 4.0; textbook CC BY-NC-ND 4.0",
        "status": "ready",
        "hub_url": "datahub.berkeley.edu",
        "materials_repo": "https://github.com/ucb-dsus-adopters/materials-fds-v2",
        "materials_repo_name": "ucb-dsus-adopters/materials-fds-v2",
        "solutions_repo": "https://github.com/ucb-dsus-adopters/materials-fds-private-v2",
        "solutions_repo_name": "ucb-dsus-adopters/materials-fds-private-v2",
        "interest_form": "https://docs.google.com/forms/d/e/1FAIpQLSdvwtCh3Pog_vWhYOxlvcVLw6mBp6-tetZmLm4vAMGU0hHmkw/viewform",
        "canvas_template": "https://drive.google.com/file/d/1jH1yWJPhiGQC7iueIrdMl9EkKLOB-3Oh/view?usp=sharing",
        "version_changes_pdf": "https://github.com/ucb-dsus-adopters/materials-fds-private-v2/blob/main/data8_sp22_vs_sp26_changes.pdf",
        # Browser-based course calendar (xeus-lite): slides, worksheets, videos.
        "xeus_lite": "http://data8.org/materials-fds-xeus-lite/",
        # Data 8 does not pin an otter-grader version in the adoption package.
        "otter_version": None,
    },
    "data6": {
        "title": "Data 6",
        "page": "data6/index.md",
        "level": "Introductory",
        "prerequisites": "None",
        "format": "14 weeks of lectures, demos, labs, discussions, homework, and 2 projects",
        "language": "Python",
        "includes": "Notebooks and solutions, lecture slides, Canvas template, Otter autograding",
        "license": "Course notes CC BY-NC-SA 4.0",
        "status": "ready",
        "hub_url": "datahub.berkeley.edu",
        "materials_repo": "https://github.com/ucb-dsus-adopters/data-6-materials-student",
        "materials_repo_name": "ucb-dsus-adopters/data-6-materials-student",
        "solutions_repo": "https://github.com/ucb-dsus-adopters/data-6-materials-solutions",
        "solutions_repo_name": "ucb-dsus-adopters/data-6-materials-solutions",
        "interest_form": "https://forms.gle/2nNtbfgBtNsUHypCA",
        "canvas_template": "https://drive.google.com/file/d/1zPnRvNlkeQueDvYWVoOtPxAKlxXqRdeK/view?usp=sharing",
        "xeus_lite": "https://dubois-ctds.github.io/data6-xeus-lite/",
        "otter_version": "6.1.6",
    },
    "data88c": {
        "title": "Data C88C",
        "page": "data88c/index.md",
        "level": "Intermediate",
        "prerequisites": "Builds on Data 8",
        "format": "19 modules of short lecture videos, with quizzes and labs",
        "language": "Python and SQL",
        "includes": "Lecture videos and slides, labs and solutions, Canvas template with quizzes, Otter autograding",
        "license": "Student materials CC BY-NC 4.0",
        "status": "ready",
        "hub_url": "datahub.berkeley.edu",
        "materials_repo": "https://github.com/ucb-dsus-adopters/materials-csds",
        "materials_repo_name": "ucb-dsus-adopters/materials-csds",
        "solutions_repo": "https://github.com/ucb-dsus-adopters/materials-csds-private",
        "solutions_repo_name": "ucb-dsus-adopters/materials-csds-private",
        "interest_form": "https://docs.google.com/forms/d/e/1FAIpQLSfwW-Q_qvF7OAxztiqLS0dTVreW4nAP8iFLcgUyinjPAsZZKQ/viewform",
        "canvas_template": "https://drive.google.com/file/d/1WXTyPlBnTU4UV2D3EJyRigyfHQOjk-in/view?usp=sharing",
        "xeus_lite": "https://ucb-dsus-adopters.github.io/materials-csds/",
        "otter_version": None,
    },
    # Data 9 (Practical Data Science / CS9): public student materials and a private
    # instructor repo; full adoption package still in progress.
    "data9": {
        "title": "El Camino College CSCI 9: Practical Data Science",
        "short": "CSCI 9",
        "page": "csci9/index.md",
        "level": "Intermediate (community college)",
        "prerequisites": "CSCI 8, and CSCI 14 or CSCI 1 (El Camino College)",
        "format": "16 weeks of lectures with demos and labs",
        "language": "Python",
        "includes": "Student materials, instructor repo with solutions, lecture slides",
        "license": "Not yet stated; ask before redistributing",
        "credit": "Transfers to CSU and UC (El Camino College catalog)",
        "status": "progress",
        "catalog_url": "http://catalog.elcamino.edu/preview_course_nopop.php?catoid=12&coid=25255",
        "materials_repo": "https://github.com/eccdatascience/csci9-sp26-student",
        "materials_repo_name": "eccdatascience/csci9-sp26-student",
        "solutions_repo": "https://github.com/ds-modules/cs-9-dev",
        "solutions_repo_name": "ds-modules/cs-9-dev",
        "access_email": "jedwin321@berkeley.edu",
        "interest_form": "https://docs.google.com/forms/d/e/1FAIpQLScla1CwVQoBl17eVJjnf5sWLq4bKYIZeiA6Ra_HNZD-o95_JA/viewform",
        "xeus_lite": "https://ds-modules.github.io/cs9-xeus-lite/",
    },
    # Data 100: public semester materials and a private instructor/solutions repo;
    # full adoption package still in progress.
    "data100": {
        "title": "Data 100",
        "page": "data100.md",
        "level": "Upper-division",
        "prerequisites": "Builds on Data 8",
        "format": "Semester course with lectures, labs, homework, and projects",
        "language": "Python and SQL",
        "includes": "Student materials, instructor repo with solutions",
        "license": "Student materials repo BSD-2-Clause",
        "status": "progress",
        "materials_repo": "https://github.com/DS-100/sp25-student",
        "materials_repo_name": "DS-100/sp25-student",
        "solutions_repo": "https://github.com/DS-100/materials-ptds-private",
        "solutions_repo_name": "DS-100/materials-ptds-private",
        "interest_form": "https://docs.google.com/forms/d/e/1FAIpQLSeG18jZY-SnK7kZc1av2fbSrBc6Y7BgBA1otguuOlyBc7IJyw/viewform",
    },
}


def define_env(env):
    """Register variables for use in Markdown pages and shared includes."""
    env.variables["courses"] = COURSES
    for key, value in COMMON.items():
        env.variables[key] = value


# Browser tools built with Vite. Each entry maps a sub-project's dist/ directory to the
# folder under site/assets/ that its docs page loads scripts from.
BROWSER_TOOLS = {
    "canvas-jupyterhub-rewriter": "canvas-rewriter",
    "otter-grader-web": "otter-grader",
}


def on_post_build(env):
    """Copy the built browser tools (Canvas rewriter, Otter grader) into the site output.

    Silently skips a tool whose dist/ is missing so ``mkdocs serve`` works without npm.
    """
    root = Path(__file__).resolve().parent
    for project, asset_dir in BROWSER_TOOLS.items():
        dist = root / project / "dist"
        if not dist.is_dir():
            continue
        target_dir = Path(env.conf["site_dir"]) / "assets" / asset_dir
        target_dir.mkdir(parents=True, exist_ok=True)
        for bundle in dist.iterdir():
            if bundle.is_file():
                shutil.copy2(bundle, target_dir / bundle.name)
