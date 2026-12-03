import html
import json
import os
import posixpath
import re

from mkdocs.utils import get_relative_url

_IMG = re.compile(r"<img\b(?![^>]*\bloading=)(?![^>]*\bhero-logo\b)", re.I)
_PARA = re.compile(r"<p\b[^>]*>(.*?)</p>", re.I | re.S)
_TAG = re.compile(r"<[^>]+>")
_HEADERLINK = re.compile(r'<a class="headerlink"[^>]*>.*?</a>', re.S)
_ADMONITION = re.compile(r'<(div|details) class="admonition\b.*?</\1>', re.S)
_HERO = re.compile(r'<div class="(?:hero--section|course-hero[^"]*)">(.*?)</div>', re.S)
_LEAD_H1 = re.compile(r"^\s*(<h1\b.*?</h1>)", re.S)
_THEME_SRC = re.compile(r'<div class="(course-hero course-hero--[\w-]+)" markdown>\s*!\[([^\]]*)\]\(([^)]+)\)\{ \.hero-logo \}')
_HERO_BUTTONS = re.compile(r'(<p>(?:(?!</p>).)*md-button(?:(?!</p>).)*)</p>', re.S)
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
_themes = {}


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


def _first_page(item):
    while not item.is_page:
        item = item.children[0]
    return item


def _top_level():
    return [(item.title, _first_page(item)) for item in _nav.items]


def _pager_link(title, target, page, direction, primary):
    href = html.escape(get_relative_url(target.url, page.url))
    style = "md-button md-button--primary" if primary else "md-button"
    if direction == "prev":
        label = f'<span aria-hidden="true">← </span><span class="sr-only">Previous page: </span>{html.escape(title)}'
    else:
        label = f'<span class="sr-only">Next page: </span>{html.escape(title)}<span aria-hidden="true"> →</span>'
    return f'<a class="{style} hero-pager__{direction}" href="{href}">{label}</a>'


def _section_link(page):
    child = page.next_page
    if page.meta.get("section_button") is False:
        return ""
    if not (page.parent and child and child.parent) or _first_page(page.ancestors[-1]) is not page:
        return ""
    if child.ancestors[-1] is not page.ancestors[-1]:
        return ""
    href = html.escape(get_relative_url(child.url, page.url))
    label = f'<span class="sr-only">First page in this section: </span>{html.escape(child.title)}'
    return f'<a class="md-button hero-action hero-pager__section" href="{href}">{label}</a>'


def _labelled(target, page):
    if not target:
        return None
    parent = target.parent
    if parent and _first_page(parent) is target:
        return parent.title, target
    return target.title, target


def _neighbours(page):
    entries = _top_level() if _nav else []
    index = next((i for i, (_, p) in enumerate(entries) if p is page), None)
    if index is None:
        prev, nxt = page.previous_page, page.next_page
        course = _course(page)
        if prev and _course(prev) not in (None, course):
            prev = _first_page(page.ancestors[-1])
        if nxt and course and _course(nxt) != course:
            nxt = None
        return _labelled(prev, page), _labelled(nxt, page)
    prev = entries[index - 1] if index > 0 else None
    nxt = entries[index + 1] if index + 1 < len(entries) else None
    return prev, nxt


def _add_hero_pager(content, page):
    match = _HERO.search(content)
    if not match:
        return content
    hero = match.group(1)
    has_button = "md-button" in hero
    prev, nxt = _neighbours(page)
    before = _pager_link(*prev, page, "prev", False) + " " if prev else ""
    after = " " + _pager_link(*nxt, page, "next", True) if nxt else ""
    if not (before or after):
        return content
    middle = "" if has_button else _section_link(page)
    if middle:
        before += middle
    if has_button:
        hero = _HERO_BUTTONS.sub(lambda m: "<p>" + before + m.group(1)[3:] + after + "</p>", hero, count=1)
    else:
        hero = hero.rstrip() + f'\n<p class="hero-pager">{(before + after).strip()}</p>\n'
    return content[: match.start(1)] + hero + content[match.end(1):]


def _collect_themes(items):
    for item in items:
        if not (item.is_section or item.is_page):
            continue
        first = _first_page(item)
        with open(first.file.abs_src_path, encoding="utf-8") as f:
            match = _THEME_SRC.search(f.read())
        if match:
            folder = posixpath.dirname(first.file.src_uri)
            logo = posixpath.normpath(posixpath.join(folder, match.group(3)))
            _themes[id(item)] = (match.group(1), match.group(2), logo)
        if item.is_section:
            _collect_themes(item.children)


def _course(page):
    return next((id(a) for a in [*reversed(page.ancestors), page] if id(a) in _themes), None)


def _add_header(content, page):
    if page.is_homepage or _HERO.search(content):
        return content
    match = _LEAD_H1.match(content)
    if not match:
        return content
    theme = next((_themes[id(a)] for a in page.ancestors if id(a) in _themes), None)
    if theme:
        cls, alt, logo = theme
        src = html.escape(get_relative_url(logo, page.url))
        hero = f'<div class="{cls}"><p><img alt="{html.escape(alt)}" class="hero-logo" src="{src}" /></p>\n{match.group(1)}\n</div>'
    else:
        hero = f'<div class="hero--section">\n{match.group(1)}\n</div>'
    return hero + content[match.end():]


def on_nav(nav, config, files):
    global _nav
    _nav = nav
    _themes.clear()
    _collect_themes(nav.items)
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
    content = _add_hero_pager(_add_header(content, page), page)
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
