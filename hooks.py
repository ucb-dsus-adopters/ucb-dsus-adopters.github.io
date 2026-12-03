import html
import json
import os
import re

_IMG = re.compile(r"<img\b(?![^>]*\bloading=)(?![^>]*\bhero-logo\b)", re.I)
_PARA = re.compile(r"<p\b[^>]*>(.*?)</p>", re.I | re.S)
_TAG = re.compile(r"<[^>]+>")
_HEADERLINK = re.compile(r'<a class="headerlink"[^>]*>.*?</a>', re.S)
_ADMONITION = re.compile(r'<(div|details) class="admonition\b.*?</\1>', re.S)
_MAX = 160

_PROVIDERS = {
    "berkeley": {
        "@type": "CollegeOrUniversity",
        "name": "University of California, Berkeley",
        "sameAs": "https://www.berkeley.edu",
    },
    "el-camino": {
        "@type": "CollegeOrUniversity",
        "name": "El Camino College",
        "sameAs": "https://www.elcamino.edu",
    },
}

_nav = None


def _text(fragment):
    return " ".join(html.unescape(_TAG.sub("", _HEADERLINK.sub("", fragment))).split())


def _description(content):
    for match in _PARA.finditer(_ADMONITION.sub("", content)):
        text = _text(match.group(1))
        if len(text) >= 40:
            if len(text) <= _MAX:
                return text
            cut = text[: _MAX - 1].rsplit(" ", 1)[0].rstrip(",;:-")
            return cut + "…"
    return None


def _course_jsonld(course, page, description):
    data = {
        "@context": "https://schema.org",
        "@type": "Course",
        "name": course["name"],
        "description": description or course["name"],
        "url": page.canonical_url,
        "provider": _PROVIDERS[course["provider"]],
        "isAccessibleForFree": True,
    }
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def on_nav(nav, config, files):
    global _nav
    _nav = nav
    return nav


def on_page_content(content, page, config, files):
    description = page.meta.get("description") or _description(content)
    if description:
        description = " ".join(description.split())
        page.meta["description"] = html.escape(description)
    page.meta["plain_description"] = description
    course = page.meta.get("course")
    if course:
        page.meta["course_jsonld"] = _course_jsonld(course, page, description)
    return _IMG.sub('<img loading="lazy" decoding="async"', content)


def _section(page):
    ancestors = [a for a in page.ancestors if a.title]
    return ancestors[-1].title if ancestors else "Overview"


def _label(page):
    trail = [a.title for a in reversed(page.ancestors) if a.title][1:]
    return " › ".join(trail + [page.title])


def on_post_build(config):
    if _nav is None:
        return
    site_url = config["site_url"] or ""
    lines = [f"# {config['site_name']}", "", f"> {config['site_description'].strip()}", ""]
    full = list(lines)
    current = None
    for page in _nav.pages:
        section = _section(page)
        if section != current:
            lines += ["", f"## {section}", ""]
            current = section
        url = site_url + page.url
        summary = page.meta.get("plain_description")
        lines.append(f"- [{_label(page)}]({url})" + (f": {summary}" if summary else ""))
        if page.markdown:
            full += ["", "---", "", f"Page: {_label(page)}", f"Source: {url}", "", page.markdown.strip()]
    site_dir = config["site_dir"]
    with open(os.path.join(site_dir, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines).strip() + "\n")
    with open(os.path.join(site_dir, "llms-full.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(full).strip() + "\n")
