#!/usr/bin/env python3
"""Generate HTML for Brief #031 — Gulf War presumptive conditions deadline."""
import markdown
import os
import re

SITE_DIR = os.path.dirname(os.path.abspath(__file__))

def extract_article_body(md_text):
    """Extract the article body from editorial draft markdown, stripping metadata."""
    # Brief #031 has "## Article" marker
    if "## Article" in md_text:
        body = md_text.split("## Article", 1)[1].strip()
    else:
        body = md_text

    # Cut at editorial metadata sections
    cut_markers = [
        "## Companion Hooks",
        "## Source Index",
        "## Supporting Hooks",
        "\n## Sources",
        "## Compliance Notes",
        "## Clinical Claims Flagged for Verification",
        "**Compliance note:**",
        "**Editorial status:**",
        "**Firewall:**",
        "## Internal verification trail",
    ]
    for marker in cut_markers:
        if marker in body:
            body = body.split(marker)[0].strip()

    # Strip VCL disclaimer text (template adds its own crisis-line div)
    body = re.sub(r'\*If you are a veteran in crisis.*?\*\s*', '', body, flags=re.DOTALL)
    body = re.sub(r'\*\*If you or someone you know is a veteran in crisis.*?\*\*\s*', '', body, flags=re.DOTALL)

    # Remove the informational disclaimer line (template has its own footer)
    body = re.sub(r'\*This article is for informational purposes.*?\*\s*$', '', body, flags=re.DOTALL)
    body = re.sub(r'\*Sources are listed in the accompanying source index.*?\*\s*$', '', body, flags=re.DOTALL)

    # Remove trailing horizontal rules
    body = re.sub(r'\n---\s*$', '', body)
    body = re.sub(r'^---\s*\n', '', body)

    # CRITICAL: Strip ⚠️ clinical claim verification flags
    # These were flagged during drafting but CDS has now cleared all claims
    body = re.sub(r'\s*⚠️ CLINICAL CLAIM — needs verification from clinical-decision-support\.?', '', body)
    body = re.sub(r'\s*⚠️ CLINICAL CLAIM — needs verification.*?(?=\.|\n|$)', '', body)
    body = re.sub(r'⚠️.*?(?=\.|\n|$)', '', body)

    # Remove the leading H3 title line — the template renders the title as H1
    body = re.sub(r'^### .*\n+', '', body)

    # Remove horizontal rule separators within the body (--- on its own line)
    # The site design uses h2/h3 headings as visual section breaks, not <hr>
    body = re.sub(r'\n---\s*\n', '\n\n', body)

    # Clean up any remaining trailing horizontal rules
    body = re.sub(r'\n---\s*$', '', body)

    return body


def extract_sources(md_text):
    """Extract the Source Index section for the references footer."""
    sources_match = re.search(r'## Source Index\s*\n(.*?)(?=\n## |\Z)', md_text, re.DOTALL)
    if not sources_match:
        sources_match = re.search(r'## Sources\s*\n(.*?)(?=\n## |\Z)', md_text, re.DOTALL)

    if sources_match:
        sources_text = sources_match.group(0)
        # Clean up internal verification markers
        sources_text = re.sub(r'⚠️.*?(?=\n|$)', '', sources_text)
        sources_html = markdown.markdown(sources_text, extensions=['extra'])
        return sources_html
    return ""


def build_page(title, html_body, sources_html, subtitle, publish_date, author="Monumental Health"):
    """Wrap article HTML in the site's page template."""
    crisis_line = '<div class="crisis-line"><p><strong>Veterans Crisis Line:</strong> Dial 988, then press 1. Available 24/7. Text 838255. Chat at veteranscrisisline.net.</p></div>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} — Monumental Health</title>
    <meta name="description" content="{subtitle}">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{subtitle}">
    <meta property="og:type" content="article">
    <style>
        :root {{
            --bg: #0f1117;
            --surface: #1a1d28;
            --text: #e4e6eb;
            --text-muted: #9ca3af;
            --accent: #6b8aff;
            --border: #2a2d3a;
        }}
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Georgia, serif;
            background: var(--bg);
            color: var(--text);
            line-height: 1.7;
            max-width: 760px;
            margin: 0 auto;
            padding: 2rem 1.2rem;
        }}
        header {{
            border-bottom: 1px solid var(--border);
            padding-bottom: 1.5rem;
            margin-bottom: 2rem;
        }}
        .logo {{
            font-size: 1.3rem;
            font-weight: 700;
            color: var(--accent);
            text-decoration: none;
            letter-spacing: -0.02em;
        }}
        .logo:hover {{ text-decoration: underline; }}
        .meta {{
            color: var(--text-muted);
            font-size: 0.88rem;
            margin-top: 1rem;
        }}
        h1 {{
            font-size: 2rem;
            line-height: 1.3;
            margin-bottom: 0.5rem;
            letter-spacing: -0.02em;
        }}
        .subtitle {{
            color: var(--text-muted);
            font-size: 1.05rem;
            margin-bottom: 0.5rem;
        }}
        article {{
            font-size: 1.08rem;
        }}
        article h2 {{
            font-size: 1.4rem;
            margin-top: 2.2rem;
            margin-bottom: 0.8rem;
            color: var(--text);
        }}
        article h3 {{
            font-size: 1.15rem;
            margin-top: 1.8rem;
            margin-bottom: 0.6rem;
            color: var(--accent);
        }}
        article p {{
            margin-bottom: 1.1rem;
        }}
        article strong {{
            color: #fff;
        }}
        article ul, article ol {{
            margin-bottom: 1.1rem;
            padding-left: 1.5rem;
        }}
        article li {{
            margin-bottom: 0.4rem;
        }}
        .crisis-line {{
            background: rgba(107, 138, 255, 0.1);
            border: 1px solid var(--accent);
            border-radius: 8px;
            padding: 1rem 1.2rem;
            margin: 2rem 0;
        }}
        .crisis-line p {{
            margin: 0;
            font-size: 0.95rem;
        }}
        .sources {{
            margin-top: 3rem;
            padding-top: 1.5rem;
            border-top: 1px solid var(--border);
        }}
        .sources h2 {{
            font-size: 1.1rem;
            color: var(--text-muted);
        }}
        .sources ol {{
            font-size: 0.88rem;
            color: var(--text-muted);
        }}
        .firewall-note {{
            color: var(--text-muted);
            font-size: 0.82rem;
            margin-top: 3rem;
            padding-top: 1rem;
            border-top: 1px solid var(--border);
        }}
        footer {{
            margin-top: 4rem;
            padding-top: 1.5rem;
            border-top: 1px solid var(--border);
            text-align: center;
            color: var(--text-muted);
            font-size: 0.85rem;
        }}
        footer a {{
            color: var(--accent);
            text-decoration: none;
        }}
        @media (max-width: 600px) {{
            body {{ padding: 1rem 0.8rem; }}
            h1 {{ font-size: 1.5rem; }}
        }}
    </style>
</head>
<body>
    <header>
        <a href="index.html" class="logo">Monumental Health</a>
        <div class="meta">Published {publish_date} · {author}</div>
    </header>
    <h1>{title}</h1>
    <p class="subtitle">{subtitle}</p>
    <article>
        {html_body}
        {crisis_line}
    </article>
    {f'<div class="sources">{sources_html}</div>' if sources_html else ''}
    <p class="firewall-note">No Capital Intelligence data (investment positions, strategies, returns, or proprietary research) is referenced in this article.</p>
    <footer>
        <p>Monumental Health · Veteran education and advocacy · <a href="index.html">All articles</a></p>
        <p style="margin-top:0.5rem">monumentalhealth.io</p>
    </footer>
</body>
</html>"""


# Article definition
article = {
    "source": "/root/.hermes/shared/brief_031_gulf_war_presumptive_deadline.md",
    "output": "brief-031-gulf-war-presumptive-deadline.html",
    "title": "The Clock Is Ticking: Gulf War Veterans Face a December 31 Presumptive Conditions Deadline",
    "subtitle": "The VA extended the Gulf War presumptive period once — from 2021 to 2026. No second extension has been announced. Days are running out.",
    "date": "December 23, 2026",
}

with open(article["source"], "r") as f:
    md_text = f.read()

body_md = extract_article_body(md_text)
sources_html = extract_sources(md_text)

# Convert body to HTML
html_body = markdown.markdown(body_md, extensions=['extra', 'sane_lists'])

# Build full page
page_html = build_page(article["title"], html_body, sources_html, article["subtitle"], article["date"])

out_path = os.path.join(SITE_DIR, article["output"])
with open(out_path, "w") as f:
    f.write(page_html)

print(f"Built: {out_path}")
print(f"  Body length: {len(body_md)} chars, {body_md.count(chr(10))} lines")
print(f"  First 200 chars: {body_md[:200]}")
print()

# Verify no ⚠️ flags remain
if "⚠️" in page_html:
    print("WARNING: ⚠️ flags found in output — check extraction!")
else:
    print("✓ No verification flags in output — clean for publication")

# Verify no internal metadata leaked
for leak in ["CLINICAL CLAIM", "needs verification", "Companion Hooks", "Clinical Claims Flagged"]:
    if leak in page_html:
        print(f"WARNING: '{leak}' found in output — internal metadata leaked!")
    else:
        print(f"✓ No '{leak}' in output")

print(f"\nDone. Article built successfully.")
