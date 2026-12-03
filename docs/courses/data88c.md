---
description: "Adopt UC Berkeley Data C88C: programming, recursion, data structures, OOP, and SQL for data science, taught in 19 video modules with Jupyter labs."
course:
  name: "Data C88C: Computational Structures in Data Science"
  provider: berkeley
---
{% set c = courses.data88c %}
<div class="course-hero course-hero--data88c" markdown>
![Data C88C](../assets/data88c_logo.png){ .hero-logo }
# Data C88C: Computational Structures in Data Science
</div>

Data C88C, "Computational Structures in Data Science," is UC Berkeley's follow-on to
Data 8 for students who want a deeper grounding in programming. It covers functions and
higher-order functions, recursion and tree recursion, abstract data types, object-oriented
programming, linked lists and trees, iterators and generators, efficiency, and SQL. The
course is organized as 19 modules of short lecture videos, each with slides, a quiz, and
(for most modules) a Jupyter lab notebook. The full set of materials is available to adopt.

- Optional textbook: [Composing Programs](https://composingprograms.com/3ed/)
- Labs as a Jupyter Book: [edx-berkeley.github.io/88C-student](https://edx-berkeley.github.io/88C-student/)
- Browse notebooks in your browser: [{{ c.title }} xeus-lite]({{ c.xeus_lite }})
- Public student materials: [{{ c.materials_repo_name }}]({{ c.materials_repo }})

!!! tip "Quick start"

    - Complete the [Data C88C Instructor Interest Form]({{ c.interest_form }})
    - Fork the [student materials]({{ c.materials_repo }})
    - Download the [Canvas shell template]({{ c.canvas_template }})
    - Run the [Canvas JupyterHub rewriter]({{ rewriter_url }})
    - Upload to Canvas
    - Grade with Otter

## 1. Get access

Create a [GitHub account](https://github.com/signup) if needed, then complete the
[Instructor Interest Form]({{ c.interest_form }}). Fork the student materials at
[{{ c.materials_repo_name }}]({{ c.materials_repo }}), and accept the invitations to the
private solutions repository ([{{ c.solutions_repo_name }}]({{ c.solutions_repo }})) and
the [Otter Service Standalone org]({{ otter_org_url }}).

**Screen recording: forking the student materials**

{% include 'forking-video.md' %}

## 2. Set up Canvas

{% if c.canvas_template %}
Download the [Data C88C Canvas template]({{ c.canvas_template }}).
{% else %}
Email [{{ support_email }}](mailto:{{ support_email }}) to request the Data C88C Canvas
template.
{% endif %}

The template includes a home page, one overview page per module, a page for every lecture
video with its slides and transcript, a quiz for each module, and a link to each lab that
opens in JupyterHub.

### Point labs at your JupyterHub

{% include 'canvas-rewriter.md' %}

### Import into Canvas

{% include 'canvas-import.md' %}

!!! tip "Other LMS platforms"

    If you're not using Canvas, the lab notebooks are platform-independent and can be
    linked from any LMS.

## 3. Student workflow

{% include 'student-workflow.md' %}

## 4. Grade with Otter

{% include 'otter-service.md' %}

### Instructor grading checklist

{% include 'github-access.md' %}

## Explore the materials in your browser

{% include 'in-browser-notebooks.md' %}

## License

The Data C88C student materials are licensed under
[Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/).
See [Understanding Licenses](../how-to-adopt/licenses.md) for how to read these terms.

## Need help?

Email [{{ support_email }}](mailto:{{ support_email }}) or see [Support](../how-to-adopt/support.md).
