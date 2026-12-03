{% set keys = ["data6", "data8", "data88c", "data100", "data9"] %}
<div class="course-compare-wrap" markdown="0">
<table class="course-compare">
<thead>
<tr><th scope="col"><span class="course-compare__corner">Course</span></th>{% for key in keys %}{% set k = courses[key] %}<th scope="col"><a href="../{{ k.page | replace('/index.md', '/') | replace('.md', '/') }}">{{ k.short or k.title }}</a></th>{% endfor %}</tr>
</thead>
<tbody>
{% for field, label in [("status", "Status"), ("level", "Level"), ("prerequisites", "Prerequisites"), ("format", "Format"), ("language", "Language"), ("includes", "Includes"), ("license", "License")] %}<tr><th scope="row">{{ label }}</th>{% for key in keys %}{% set k = courses[key] %}<td>{% if field == "status" %}{% if k.status == "ready" %}<span class="card-tag card-tag--ready">Full package</span>{% else %}<span class="card-tag card-tag--progress">In progress</span>{% endif %}{% else %}{{ k[field] }}{% endif %}</td>{% endfor %}</tr>
{% endfor %}</tbody>
</table>
</div>
