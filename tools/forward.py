#!/usr/bin/env python3
"""Write the forwarding pages of the old evidence-briefs site.

Run from the repository root: python3 tools/forward.py
Every page that has moved becomes a small page that sends its visitor to realized.press.
Addresses, PDFs and pictures stay, because printed books and QR codes point here.
The Adaptive System stays as it is until realized.press has a page for it.
"""
from html import escape
from pathlib import Path

NEW = "https://realized.press/non-fiction"
ATLAS = f"{NEW}/parenthood-the-atlas"
MEMORY = f"{NEW}/the-architectures-of-memory"
ROOT = Path(__file__).resolve().parent.parent

WORDS = {
    "en": {
        "moved": "This page has moved",
        "to": "It is now at",
        "ask": "Questions about this book",
        "write": "Write to",
        "book": "The book and its evidence briefs are at",
    },
    "es": {
        "moved": "Esta página se ha trasladado",
        "to": "Ahora está en",
        "ask": "Preguntas sobre este libro",
        "write": "Escribe a",
        "book": "El libro y sus fichas de evidencia están en",
    },
    "fr": {
        "moved": "Cette page a déménagé",
        "to": "Elle se trouve maintenant à l’adresse",
        "ask": "Questions sur ce livre",
        "write": "Écrivez à",
        "book": "Le livre et ses fiches de preuves se trouvent à l’adresse",
    },
}

STYLE = (
    "body{margin:0;min-height:100vh;display:grid;place-items:center;background:#f3eee4;"
    "color:#1d1b18;font:1.125rem/1.6 Georgia,serif}main{max-width:34rem;padding:2rem}"
    "h1{font-weight:400;font-size:2rem;line-height:1.2;margin:0 0 1rem}"
    "a{color:inherit;overflow-wrap:anywhere}"
)


def page(lang: str, target: str, fragments: dict[str, str] | None = None, ask: bool = False) -> str:
    """One forwarding page. `fragments` send a #part elsewhere; `ask` keeps #reader-questions here."""
    say = WORDS[lang]
    link = f'<a href="{target}">{target.removeprefix("https://")}</a>'
    cases = "".join(
        f'if(location.hash==="#{name}")to="{url}";' for name, url in (fragments or {}).items()
    )
    go = f'var to="{target}";{cases}location.replace(to);'
    body = f'<div id="moved"><h1>{say["moved"]}</h1><p>{say["to"]} {link}.</p></div>'
    if ask:
        mail = '<a href="mailto:hello@realized.dev">hello@realized.dev</a>'
        book = fragments.get("editions", target) if fragments else target
        book_link = f'<a href="{book}">{book.removeprefix("https://")}</a>'
        body += (
            f'\n  <div id="reader-questions"><h1>{say["ask"]}</h1><p>{say["write"]} {mail}.</p>'
            f'<p>{say["book"]} {book_link}.</p></div>'
        )
        # Printed books invite readers to this part, so it answers them instead of forwarding.
        go = (
            'function go(){if(location.hash==="#reader-questions"){'
            'document.documentElement.className="ask";return}'
            f'{go}}}go();addEventListener("hashchange",go);'
        )
    style = STYLE + ("#reader-questions{display:none}.ask #reader-questions{display:block}.ask #moved{display:none}" if ask else "")
    noscript_style = "<style>#reader-questions{display:block!important}</style>" if ask else ""
    delay = 15 if ask else 0
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(say["moved"])} | Realized.Press</title>
  <link rel="canonical" href="{target.partition("#")[0]}">
  <style>{style}</style>
  <script>{go}</script>
  <noscript><meta http-equiv="refresh" content="{delay}; url={target}">{noscript_style}</noscript>
</head>
<body>
<main>
  {body}
</main>
</body>
</html>
"""


def atlas_parts(book: str) -> dict[str, str]:
    return {
        "editions": book,
        "method": book,
        "briefs": f"{book}#briefs",
        "imprint-catalog": NEW,
    }


def pages() -> dict[str, str]:
    """Old file to its new contents."""
    # The bare address is printed in the Atlas and in the Architectures of Memory: show both books.
    out = {"index.html": page("en", NEW, atlas_parts(ATLAS), ask=True)}
    for lang in ("en", "es", "fr"):
        book = ATLAS if lang == "en" else f"{ATLAS}/{lang}"
        out[f"{lang}/index.html"] = page(lang, book, atlas_parts(book), ask=True)
        out.update(briefs(f"{lang}/briefs", lang, book))
    memory = "en/architectures-of-memory"
    out[f"{memory}/index.html"] = page("en", MEMORY, {"briefs": f"{MEMORY}#briefs"})
    out.update(briefs(f"{memory}/briefs", "en", MEMORY))
    return out


def briefs(folder: str, lang: str, book: str) -> dict[str, str]:
    out = {}
    for file in sorted((ROOT / folder).glob("*.html")):
        target = f"{book}#briefs" if file.stem == "index" else f"{book}/{file.stem}"
        out[f"{folder}/{file.name}"] = page(lang, target)
    return out


if __name__ == "__main__":
    for name, text in pages().items():
        (ROOT / name).write_text(text, encoding="utf-8")
        print(name)
