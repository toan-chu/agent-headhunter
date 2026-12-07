"""Render sourced research notes as private HTML or PowerPoint files."""

from html import escape
from urllib.parse import urlsplit

from .workspace import atomic_output


def _facts(facts):
    for fact in facts:
        statement, source = fact["text"].strip(), fact["source"].strip()
        target = urlsplit(source)
        if not statement or target.scheme not in {"https", "http"} or not target.hostname or target.username or target.password:
            raise ValueError("Mỗi phát hiện cần nội dung và một URL nguồn HTTP/HTTPS.")
        yield statement, source


def export_brief(path, title, facts, questions):
    rows = list(_facts(facts))
    if path.suffix == ".html":
        claims = "\n".join(f'<li>{escape(text)} <a href="{escape(url, quote=True)}">Nguồn</a></li>' for text, url in rows)
        open_items = "\n".join(f"<li>{escape(item)}</li>" for item in questions)
        document = (f'<!doctype html><html><head><meta charset="utf-8"><title>{escape(title)}</title></head>'
                    f'<body><main><h1>{escape(title)}</h1><h2>Phát hiện</h2><ul>{claims}</ul>'
                    f'<h2>Điểm cần làm rõ</h2><ul>{open_items}</ul></main></body></html>\n')
        with atomic_output(path) as temp:
            temp.write_text(document, encoding="utf-8")
        return
    try:
        from pptx import Presentation
    except ImportError as error:
        raise ValueError("Chạy python -m pip install python-pptx rồi thử xuất lại. "
                         "https://python-pptx.readthedocs.io/en/latest/user/install.html") from error
    presentation = Presentation()
    first = presentation.slides.add_slide(presentation.slide_layouts[0])
    first.shapes.title.text = title
    for statement, source in rows:
        slide = presentation.slides.add_slide(presentation.slide_layouts[1])
        slide.shapes.title.text = "Phát hiện"
        frame = slide.placeholders[1].text_frame
        frame.text = statement
        link = frame.add_paragraph().add_run()
        link.text = "Nguồn"
        link.hyperlink.address = source
    if questions:
        slide = presentation.slides.add_slide(presentation.slide_layouts[1])
        slide.shapes.title.text = "Điểm cần làm rõ"
        slide.placeholders[1].text_frame.text = "\n".join(questions)
    with atomic_output(path) as temp:
        presentation.save(temp)


