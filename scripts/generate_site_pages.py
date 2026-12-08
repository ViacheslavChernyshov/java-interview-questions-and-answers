from __future__ import annotations

import json
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable
from urllib.parse import quote, unquote


REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = REPO_ROOT / "docs"
REPOSITORY_URL = "https://github.com/ViacheslavChernyshov/java-interview-questions-and-answers"

SECTION_ICONS = {
    1: "🗄️",
    2: "🧩",
    3: "🧠",
    4: "📦",
    5: "🍃",
    6: "🌐",
    7: "⚡",
    8: "🌊",
    9: "🧵",
    10: "🔑",
    11: "💳",
    12: "🔤",
    13: "🔒",
    14: "🐳",
    15: "📨",
    16: "💾",
    17: "🏗️",
    18: "📐",
    19: "⏱️",
    20: "📋",
    21: "🟥",
}

LANGUAGES = {
    "eng": {
        "lang_code": "en",
        "site_prefix": "",
        "output_dir": DOCS_DIR / "questions",
        "source_dir": REPO_ROOT / "eng",
        "label": "English",
        "flag": "🇬🇧",
        "library_title": "Java Interview Questions and Answers Library",
        "library_description": "Browse 500+ Java interview answers directly on the site across Spring Boot, SQL, Hibernate, Kafka, Concurrency, and other backend topics.",
        "home_url": "/",
        "search_file": "search-index-en.json",
    },
    "ua": {
        "lang_code": "uk",
        "site_prefix": "uk",
        "output_dir": DOCS_DIR / "uk" / "questions",
        "source_dir": REPO_ROOT / "ua",
        "label": "Українська",
        "flag": "🇺🇦",
        "library_title": "Java Interview Questions та відповіді на сайті",
        "library_description": "Повна бібліотека відповідей для Java interview: Spring Boot, SQL, Hibernate, Kafka, багатопоточність, Docker, Kubernetes та архітектура.",
        "home_url": "/uk/",
        "search_file": "search-index-uk.json",
    },
    "ru": {
        "lang_code": "ru",
        "site_prefix": "ru",
        "output_dir": DOCS_DIR / "ru" / "questions",
        "source_dir": REPO_ROOT / "ru",
        "label": "Русский",
        "flag": "🇷🇺",
        "library_title": "Java Interview Questions и ответы на сайте",
        "library_description": "Полная библиотека из 500+ ответов по Java interview: Spring Boot, SQL, Hibernate, Kafka, многопоточность, Docker, Kubernetes и архитектура.",
        "home_url": "/ru/",
        "search_file": "search-index-ru.json",
    },
}

LOCALIZED_TEXT = {
    "eng": {
        "library_intro": "Browse the full answer library directly on the site in English. Every section and question page is generated from the source Markdown files in the repository, so the site and GitHub content stay in sync.",
        "library_use_heading": "How to use this library",
        "library_steps": [
            "Pick one topic cluster that matches the role you are targeting.",
            "Open the section page to see the full question sequence.",
            "Read the answer page directly on the site, then switch languages or jump to the next question.",
        ],
        "library_sections_heading": "All sections",
        "table_topic": "Topic",
        "table_questions": "Questions",
        "section_questions_heading": "Questions in this section",
        "section_navigator_heading": "Study navigator",
        "section_description": "{count} interview questions and answers in the {label} section.",
    },
    "ru": {
        "library_intro": "Открывайте полную библиотеку ответов прямо на сайте на русском языке. Каждая секция и каждая страница вопроса генерируются из исходных Markdown-файлов репозитория.",
        "library_use_heading": "Как пользоваться этой библиотекой",
        "library_steps": [
            "Выберите тематический блок под роль, на которую готовитесь.",
            "Откройте страницу секции, чтобы пройти все вопросы по порядку.",
            "Читайте ответ прямо на сайте, переключайте язык или переходите к следующему вопросу.",
        ],
        "library_sections_heading": "Все разделы",
        "table_topic": "Тема",
        "table_questions": "Вопросы",
        "section_questions_heading": "Вопросы этого раздела",
        "section_navigator_heading": "Навигатор по разделу",
        "section_description": "{count} вопросов и ответов в разделе {label}.",
    },
    "ua": {
        "library_intro": "Відкривайте повну бібліотеку відповідей прямо на сайті українською. Кожна секція і кожна сторінка питання генеруються з вихідних Markdown-файлів репозиторію.",
        "library_use_heading": "Як користуватися цією бібліотекою",
        "library_steps": [
            "Оберіть тематичний блок під роль, до якої готуєтесь.",
            "Відкрийте сторінку секції, щоб пройти всі питання по порядку.",
            "Читайте відповідь прямо на сайті, перемикайте мову або переходьте до наступного питання.",
        ],
        "library_sections_heading": "Усі розділи",
        "table_topic": "Тема",
        "table_questions": "Питання",
        "section_questions_heading": "Питання цього розділу",
        "section_navigator_heading": "Навігатор по розділу",
        "section_description": "{count} питань і відповідей у розділі {label}.",
    },
}

SECTION_RE = re.compile(r"^(?P<number>\d+)\.\s+(?P<label>.+)$")
QUESTION_RE = re.compile(r"^(?P<number>\d+)\.\s+(?P<label>.+)\.md$")
FRONT_MATTER_RE = re.compile(r"^---\s*\n.*?\n---\s*\n", re.DOTALL)
MD_LINK_RE = re.compile(r"\]\(([^()\n]+(?:\([^()\n]*\)[^()\n]*)*\.md(?:#[^()\n]*)?)\)")


@dataclass
class Question:
    number: int
    title: str
    file_name: str
    source_path: Path
    source_relative_path: str
    body: str
    summary: str
    position: int = 0
    slug: str = ""
    url: str = ""
    prev_title: str = ""
    prev_url: str = ""
    next_title: str = ""
    next_url: str = ""


@dataclass
class Section:
    number: int
    label: str
    dir_name: str
    source_dir: Path
    navigator_path: Path
    navigator_body: str
    navigator_title: str
    icon: str = "📚"
    slug: str = ""
    url: str = ""
    questions: list[Question] = field(default_factory=list)


def yaml_quote(value: str) -> str:
    escaped = str(value).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def render_front_matter(data: dict) -> str:
    lines: list[str] = ["---"]
    for key, value in data.items():
        if isinstance(value, list):
            lines.append(f"{key}:")
            for item in value:
                if isinstance(item, dict):
                    lines.append("  -")
                    for nested_key, nested_value in item.items():
                        if isinstance(nested_value, list):
                            lines.append(f"    {nested_key}:")
                            for sub in nested_value:
                                if isinstance(sub, dict):
                                    lines.append("      -")
                                    for sk, sv in sub.items():
                                        lines.append(f"        {sk}: {yaml_quote(str(sv))}")
                                else:
                                    lines.append(f"      - {yaml_quote(str(sub))}")
                        elif isinstance(nested_value, (int, bool)):
                            lines.append(f"    {nested_key}: {nested_value}")
                        else:
                            lines.append(f"    {nested_key}: {yaml_quote(str(nested_value))}")
                else:
                    lines.append(f"  - {yaml_quote(str(item))}")
            continue
        if isinstance(value, (int, bool)):
            lines.append(f"{key}: {value}")
            continue
        lines.append(f"{key}: {yaml_quote(str(value))}")
    lines.append("---")
    return "\n".join(lines)


def slugify(text: str) -> str:
    ascii_replacements = {
        "@": " at ",
        "&": " and ",
        "+": " plus ",
        "/": " ",
        "_": " ",
        "'": "",
    }
    normalized = text.lower()
    for source, target in ascii_replacements.items():
        normalized = normalized.replace(source, target)
    normalized = re.sub(r"[^a-z0-9]+", "-", normalized)
    normalized = re.sub(r"-{2,}", "-", normalized).strip("-")
    return normalized or "item"


def parse_numbered_name(name: str, pattern: re.Pattern[str]) -> tuple[int, str]:
    match = pattern.match(name)
    if not match:
        raise ValueError(f"Unsupported numbered name: {name}")
    return int(match.group("number")), match.group("label")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def split_heading(markdown: str, fallback_title: str) -> tuple[str, str]:
    text = FRONT_MATTER_RE.sub("", markdown, count=1)
    lines = text.splitlines()
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()
        body = "\n".join(lines[1:]).lstrip("\n")
        return title, body
    return fallback_title, text.strip()


def extract_summary(body: str) -> str:
    paragraphs: list[str] = []
    inside_code = False
    for raw_line in body.splitlines():
        line = raw_line.strip()
        if line.startswith("```"):
            inside_code = not inside_code
            continue
        if inside_code or not line:
            if paragraphs:
                break
            continue
        if line.startswith(("#", "-", "*", "|", ">", "1.", "2.", "3.")):
            continue
        paragraphs.append(line)
    summary = " ".join(paragraphs) if paragraphs else "Structured Java interview answer with junior, middle, and senior-level explanation."
    summary = re.sub(r"`([^`]*)`", r"\1", summary)
    summary = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1", summary)
    summary = summary.replace("**", "").replace("__", "").replace("*", "")
    summary = re.sub(r"\s+", " ", summary).strip()
    if len(summary) <= 180:
        return summary
    return summary[:177].rstrip() + "..."


def site_url(lang_key: str, *parts: str) -> str:
    prefix = LANGUAGES[lang_key]["site_prefix"]
    clean_parts = [part.strip("/") for part in parts if part]
    if prefix:
        return "/" + "/".join([prefix, *clean_parts]) + "/"
    return "/" + "/".join(clean_parts) + "/" if clean_parts else "/"


def safe_unquote(value: str) -> str:
    return unquote(value)


def resolve_md_link(
    raw_target: str,
    section: Section,
    lang_sections: dict[int, Section] | None,
    from_navigator: bool,
) -> str | None:
    if raw_target.startswith(("http://", "https://", "mailto:", "#")):
        return None

    path_part, sep, fragment = raw_target.partition("#")
    anchor = f"#{fragment}" if sep else ""
    decoded = safe_unquote(path_part).replace("\\", "/").strip()
    while decoded.startswith("./"):
        decoded = decoded[2:]

    if decoded.startswith("../"):
        if not lang_sections:
            return None
        rel = decoded[3:]
        if "/" not in rel:
            return None
        dir_part, file_part = rel.split("/", 1)
        if "/" in file_part:
            return None
        other_sec = next((s for s in lang_sections.values() if s.dir_name == dir_part), None)
        if not other_sec:
            sec_match = SECTION_RE.match(dir_part)
            if sec_match:
                other_sec = lang_sections.get(int(sec_match.group("number")))
        if not other_sec:
            return None
        prefix = ".." if from_navigator else "../.."
        if file_part.startswith("00."):
            return f"{prefix}/{other_sec.slug}/{anchor}"
        target_q = next(
            (q for q in other_sec.questions if q.file_name == file_part or q.file_name.lower() == file_part.lower()),
            None,
        )
        if not target_q:
            return None
        return f"{prefix}/{other_sec.slug}/{target_q.slug}/{anchor}"

    if "/" in decoded:
        return None

    if decoded.startswith("00."):
        return f"./{anchor}" if from_navigator else f"../{anchor}"

    target_q = next(
        (q for q in section.questions if q.file_name == decoded or q.file_name.lower() == decoded.lower()),
        None,
    )
    if not target_q:
        return None
    prefix = "." if from_navigator else ".."
    return f"{prefix}/{target_q.slug}/{anchor}"


def rewrite_markdown_links(
    markdown_body: str,
    section: Section,
    lang_sections: dict[int, Section] | None = None,
    from_navigator: bool = False,
) -> str:
    lines = markdown_body.splitlines(keepends=True)
    out_lines: list[str] = []
    inside_code = False

    def replace_match(match: re.Match[str]) -> str:
        resolved = resolve_md_link(match.group(1), section, lang_sections, from_navigator)
        return f"]({resolved})" if resolved else match.group(0)

    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            inside_code = not inside_code
            out_lines.append(line)
            continue
        if inside_code:
            out_lines.append(line)
            continue
        out_lines.append(MD_LINK_RE.sub(replace_match, line))

    return "".join(out_lines)


def rewrite_navigator_links(
    navigator_body: str,
    section: Section,
    lang_sections: dict[int, Section] | None = None,
) -> str:
    return rewrite_markdown_links(navigator_body, section, lang_sections, from_navigator=True)


def rewrite_question_links(
    question_body: str,
    section: Section,
    lang_sections: dict[int, Section] | None = None,
) -> str:
    return rewrite_markdown_links(question_body, section, lang_sections, from_navigator=False)


def parse_language(lang_key: str) -> dict[int, Section]:
    source_dir: Path = LANGUAGES[lang_key]["source_dir"]
    sections: dict[int, Section] = {}

    for entry in sorted(source_dir.iterdir(), key=lambda item: item.name):
        if not entry.is_dir() or entry.name.startswith("."):
            continue
        try:
            number, label = parse_numbered_name(entry.name, SECTION_RE)
        except ValueError:
            continue

        navigator_candidates = sorted(entry.glob("00.*.md"))
        if not navigator_candidates:
            raise FileNotFoundError(f"Navigator file not found in {entry}")
        navigator_path = navigator_candidates[0]
        navigator_title, navigator_body = split_heading(read_text(navigator_path), label)

        questions: list[Question] = []
        for file_path in sorted(entry.glob("*.md"), key=lambda item: item.name):
            if file_path.name.startswith(("00.", "_")):
                continue
            try:
                question_number, fallback_title = parse_numbered_name(file_path.name, QUESTION_RE)
            except ValueError:
                continue
            title, body = split_heading(read_text(file_path), fallback_title)
            source_relative = file_path.relative_to(REPO_ROOT).as_posix()
            questions.append(
                Question(
                    number=question_number,
                    title=title,
                    file_name=file_path.name,
                    source_path=file_path,
                    source_relative_path=source_relative,
                    body=body.strip(),
                    summary=extract_summary(body),
                )
            )

        questions.sort(key=lambda question: question.number)
        for position, question in enumerate(questions, start=1):
            question.position = position
        sections[number] = Section(
            number=number,
            label=label,
            dir_name=entry.name,
            source_dir=entry,
            navigator_path=navigator_path,
            navigator_body=navigator_body.strip(),
            navigator_title=navigator_title,
            icon=SECTION_ICONS.get(number, "📚"),
            questions=questions,
        )

    return sections


def assign_shared_slugs(all_sections: dict[str, dict[int, Section]]) -> None:
    english_sections = all_sections["eng"]
    for section_number in sorted(english_sections):
        section = english_sections[section_number]
        section.slug = f"{section.number:02d}-{slugify(section.label)}"
        section.url = site_url("eng", "questions", section.slug)
        for question in section.questions:
            question.slug = f"{question.position:02d}-{slugify(question.title)}"
            question.url = site_url("eng", "questions", section.slug, question.slug)

    for lang_key, sections in all_sections.items():
        if lang_key == "eng":
            continue
        for section_number in sorted(sections):
            section = sections[section_number]
            english_section = english_sections[section_number]
            section.slug = english_section.slug
            section.url = site_url(lang_key, "questions", section.slug)
            for index, question in enumerate(section.questions):
                if index < len(english_section.questions):
                    english_question = english_section.questions[index]
                    question.position = english_question.position
                    question.slug = english_question.slug
                else:
                    question.position = index + 1
                    question.slug = f"{question.position:02d}-{slugify(question.title)}"
                question.url = site_url(lang_key, "questions", section.slug, question.slug)


def assign_prev_next(section: Section) -> None:
    for index, question in enumerate(section.questions):
        if index > 0:
            previous_question = section.questions[index - 1]
            question.prev_title = previous_question.title
            question.prev_url = previous_question.url
        if index + 1 < len(section.questions):
            next_question = section.questions[index + 1]
            question.next_title = next_question.title
            question.next_url = next_question.url


def build_alternates(all_sections: dict[str, dict[int, Section]], section_number: int, question_position: int | None = None) -> list[dict[str, str]]:
    alternates: list[dict[str, str]] = []
    default_url = all_sections["eng"][section_number].url
    for lang_key, lang_config in LANGUAGES.items():
        section = all_sections[lang_key][section_number]
        if question_position is None:
            url = section.url
        else:
            question_map = {question.position: question for question in section.questions}
            if question_position not in question_map:
                continue
            url = question_map[question_position].url
            if lang_key == "eng":
                default_url = url
        if question_position is None and lang_key == "eng":
            default_url = url
        alternates.append({"lang": lang_config["lang_code"], "label": lang_config["label"], "flag": lang_config["flag"], "url": url})
    alternates.append({"lang": "x-default", "label": "Default", "flag": "🌐", "url": default_url})
    return alternates


def build_sidebar_data(sections: list[Section], current_section_number: int | None = None, current_question_position: int | None = None) -> list[dict]:
    return [
        {
            "number": s.number,
            "label": s.label,
            "icon": s.icon,
            "slug": s.slug,
            "url": s.url,
            "count": len(s.questions),
            "is_current": s.number == current_section_number,
            "questions": [
                {
                    "position": q.position,
                    "title": q.title,
                    "slug": q.slug,
                    "url": q.url,
                    "is_current": s.number == current_section_number and q.position == current_question_position,
                }
                for q in s.questions
            ],
        }
        for s in sections
    ]


def build_library_content(lang_key: str, sections: Iterable[Section]) -> str:
    lang = LANGUAGES[lang_key]
    text = LOCALIZED_TEXT[lang_key]
    lines = [
        f"# {lang['library_title']}",
        "",
        text["library_intro"],
        "",
        f"## {text['library_use_heading']}",
        "",
    ]
    for step in text["library_steps"]:
        lines.append(f"- {step}")
    lines.extend([
        "",
        f"## {text['library_sections_heading']}",
        "",
        f"| # | | {text['table_topic']} | {text['table_questions']} |",
        "| --- |:---:| --- |:---:|",
    ])
    for section in sections:
        lines.append(f"| {section.number} | {section.icon} | [{section.label}](./{section.slug}/) | {len(section.questions)} |")
    return "\n".join(lines) + "\n"


def build_section_content(lang_key: str, section: Section, lang_sections: dict[int, Section]) -> str:
    text = LOCALIZED_TEXT[lang_key]
    rewritten_navigator = rewrite_navigator_links(section.navigator_body, section, lang_sections)
    lines = [
        f"## {text['section_questions_heading']}",
        "",
    ]
    for question in section.questions:
        lines.append(f"{question.position}. [{question.title}](./{question.slug}/)")
    lines.extend([
        "",
        f"## {text['section_navigator_heading']}",
        "",
        rewritten_navigator,
        "",
    ])
    return "\n".join(lines)


def build_question_content(question: Question, section: Section, lang_sections: dict[int, Section]) -> str:
    return rewrite_question_links(question.body.strip(), section, lang_sections).strip() + "\n"


def ensure_clean_output() -> None:
    targets = [
        DOCS_DIR / "questions",
        DOCS_DIR / "ru" / "questions",
        DOCS_DIR / "uk" / "questions",
    ]
    for target in targets:
        if target.exists():
            shutil.rmtree(target)
        target.mkdir(parents=True, exist_ok=True)


def write_page(path: Path, front_matter: dict, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    page = render_front_matter(front_matter) + "\n\n" + content.strip() + "\n"
    path.write_text(page, encoding="utf-8")


def generate_search_indexes(all_sections: dict[str, dict[int, Section]]) -> None:
    data_dir = DOCS_DIR / "assets" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    for lang_key, lang_config in LANGUAGES.items():
        items = []
        sections = all_sections[lang_key]
        for sec in sections.values():
            for q in sec.questions:
                items.append({
                    "id": f"{sec.number}-{q.position}",
                    "title": q.title,
                    "secNumber": sec.number,
                    "secTitle": sec.label,
                    "icon": sec.icon,
                    "pos": q.position,
                    "url": q.url,
                    "summary": q.summary,
                })
        target = data_dir / lang_config["search_file"]
        target.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def generate_pages(all_sections: dict[str, dict[int, Section]]) -> None:
    ensure_clean_output()

    for lang_key, lang_config in LANGUAGES.items():
        sections = all_sections[lang_key]
        ordered_sections = [sections[number] for number in sorted(sections)]

        for section in ordered_sections:
            assign_prev_next(section)

        output_dir: Path = lang_config["output_dir"]
        all_sections_meta = build_sidebar_data(ordered_sections)

        write_page(
            output_dir / "index.md",
            {
                "layout": "content-page",
                "kind": "library",
                "title": lang_config["library_title"],
                "description": lang_config["library_description"],
                "lang": lang_config["lang_code"],
                "language_label": lang_config["label"],
                "language_flag": lang_config["flag"],
                "home_url": lang_config["home_url"],
                "library_url": site_url(lang_key, "questions"),
                "alternates": [
                    {
                        "lang": l["lang_code"],
                        "label": l["label"],
                        "flag": l["flag"],
                        "url": site_url(k, "questions"),
                    }
                    for k, l in LANGUAGES.items()
                ] + [{"lang": "x-default", "label": "Default", "flag": "🌐", "url": site_url("eng", "questions")}],
                "sidebar_sections": all_sections_meta,
            },
            build_library_content(lang_key, ordered_sections),
        )

        for section in ordered_sections:
            sec_sidebar = build_sidebar_data(ordered_sections, section.number)
            source_relative = section.navigator_path.relative_to(REPO_ROOT).as_posix()
            text = LOCALIZED_TEXT[lang_key]

            write_page(
                output_dir / section.slug / "index.md",
                {
                    "layout": "content-page",
                    "kind": "section",
                    "title": section.label,
                    "icon": section.icon,
                    "description": text["section_description"].format(count=len(section.questions), label=section.label),
                    "lang": lang_config["lang_code"],
                    "language_label": lang_config["label"],
                    "language_flag": lang_config["flag"],
                    "home_url": lang_config["home_url"],
                    "library_url": site_url(lang_key, "questions"),
                    "section_title": section.label,
                    "section_url": section.url,
                    "section_number": section.number,
                    "question_count": len(section.questions),
                    "source_url": f"{REPOSITORY_URL}/blob/master/{source_relative}",
                    "alternates": build_alternates(all_sections, section.number),
                    "sidebar_sections": sec_sidebar,
                },
                build_section_content(lang_key, section, sections),
            )
            for question in section.questions:
                q_sidebar = build_sidebar_data(ordered_sections, section.number, question.position)
                write_page(
                    output_dir / section.slug / question.slug / "index.md",
                    {
                        "layout": "content-page",
                        "kind": "question",
                        "title": question.title,
                        "icon": section.icon,
                        "description": question.summary,
                        "lang": lang_config["lang_code"],
                        "language_label": lang_config["label"],
                        "language_flag": lang_config["flag"],
                        "home_url": lang_config["home_url"],
                        "library_url": site_url(lang_key, "questions"),
                        "section_title": section.label,
                        "section_url": section.url,
                        "section_number": section.number,
                        "question_number": question.position,
                        "source_url": f"{REPOSITORY_URL}/blob/master/{question.source_relative_path}",
                        "prev_title": question.prev_title,
                        "prev_url": question.prev_url,
                        "next_title": question.next_title,
                        "next_url": question.next_url,
                        "alternates": build_alternates(all_sections, section.number, question.position),
                        "sidebar_sections": q_sidebar,
                    },
                    build_question_content(question, section, sections),
                )

    generate_search_indexes(all_sections)
    generate_sitemap(all_sections)


def generate_sitemap(all_sections: dict[str, dict[int, Section]]) -> None:
    site_url_base = "https://viacheslavchernyshov.github.io/java-interview-questions-and-answers"
    urls = []

    home_alternates = [
        {"lang": "en", "url": f"{site_url_base}/"},
        {"lang": "uk", "url": f"{site_url_base}/uk/"},
        {"lang": "ru", "url": f"{site_url_base}/ru/"},
        {"lang": "x-default", "url": f"{site_url_base}/"},
    ]
    urls.append({"loc": f"{site_url_base}/", "priority": "1.0", "alternates": home_alternates})
    urls.append({"loc": f"{site_url_base}/uk/", "priority": "1.0", "alternates": home_alternates})
    urls.append({"loc": f"{site_url_base}/ru/", "priority": "1.0", "alternates": home_alternates})

    lib_alternates = [
        {"lang": "en", "url": f"{site_url_base}/questions/"},
        {"lang": "uk", "url": f"{site_url_base}/uk/questions/"},
        {"lang": "ru", "url": f"{site_url_base}/ru/questions/"},
        {"lang": "x-default", "url": f"{site_url_base}/questions/"},
    ]
    urls.append({"loc": f"{site_url_base}/questions/", "priority": "0.9", "alternates": lib_alternates})
    urls.append({"loc": f"{site_url_base}/uk/questions/", "priority": "0.9", "alternates": lib_alternates})
    urls.append({"loc": f"{site_url_base}/ru/questions/", "priority": "0.9", "alternates": lib_alternates})

    topics_dir = DOCS_DIR / "topics"
    if topics_dir.exists():
        for topic_file in sorted(topics_dir.glob("*.md"), key=lambda item: item.name):
            urls.append({
                "loc": f"{site_url_base}/topics/{topic_file.stem}/",
                "priority": "0.8",
                "alternates": [],
            })

    eng_sections = all_sections["eng"]
    for sec_num, sec in eng_sections.items():
        sec_alternates = [
            {"lang": "en", "url": f"{site_url_base}{sec.url}"},
            {"lang": "uk", "url": f"{site_url_base}{all_sections['ua'][sec_num].url}"},
            {"lang": "ru", "url": f"{site_url_base}{all_sections['ru'][sec_num].url}"},
            {"lang": "x-default", "url": f"{site_url_base}{sec.url}"},
        ]
        urls.append({"loc": f"{site_url_base}{sec.url}", "priority": "0.8", "alternates": sec_alternates})
        urls.append({"loc": f"{site_url_base}{all_sections['ua'][sec_num].url}", "priority": "0.8", "alternates": sec_alternates})
        urls.append({"loc": f"{site_url_base}{all_sections['ru'][sec_num].url}", "priority": "0.8", "alternates": sec_alternates})

        for q in sec.questions:
            ru_q = next((x for x in all_sections["ru"][sec_num].questions if x.position == q.position), None)
            uk_q = next((x for x in all_sections["ua"][sec_num].questions if x.position == q.position), None)

            q_alternates = [
                {"lang": "en", "url": f"{site_url_base}{q.url}"},
                *( [{"lang": "uk", "url": f"{site_url_base}{uk_q.url}"}] if uk_q else [] ),
                *( [{"lang": "ru", "url": f"{site_url_base}{ru_q.url}"}] if ru_q else [] ),
                {"lang": "x-default", "url": f"{site_url_base}{q.url}"},
            ]
            urls.append({"loc": f"{site_url_base}{q.url}", "priority": "0.7", "alternates": q_alternates})
            if uk_q:
                urls.append({"loc": f"{site_url_base}{uk_q.url}", "priority": "0.7", "alternates": q_alternates})
            if ru_q:
                urls.append({"loc": f"{site_url_base}{ru_q.url}", "priority": "0.7", "alternates": q_alternates})

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for item in urls:
        lines.append("  <url>")
        lines.append(f"    <loc>{item['loc']}</loc>")
        for alt in item["alternates"]:
            lines.append(f"    <xhtml:link rel=\"alternate\" hreflang=\"{alt['lang']}\" href=\"{alt['url']}\" />")
        lines.append("    <changefreq>weekly</changefreq>")
        lines.append(f"    <priority>{item['priority']}</priority>")
        lines.append("  </url>")
    lines.append("</urlset>")

    sitemap_path = DOCS_DIR / "sitemap.xml"
    sitemap_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated sitemap with {len(urls)} URLs at {sitemap_path}")


def main() -> None:
    all_sections = {lang_key: parse_language(lang_key) for lang_key in LANGUAGES}
    assign_shared_slugs(all_sections)
    generate_pages(all_sections)

    total_questions = sum(len(section.questions) for section in all_sections["eng"].values())
    print(
        f"Generated {total_questions} question pages per language across "
        f"{len(all_sections['eng'])} sections."
    )


if __name__ == "__main__":
    main()
