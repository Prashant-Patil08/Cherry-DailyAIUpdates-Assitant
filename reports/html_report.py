from jinja2 import Template
import re
from datetime import datetime


def markdown_to_html(text: str) -> str:
    """
    Convert basic markdown to HTML for email rendering.
    """
    # Headers
    text = re.sub(r'^# (.+)$', r'<h1>\1</h1>', text, flags=re.MULTILINE)
    text = re.sub(r'^## (.+)$', r'<h2>\1</h2>', text, flags=re.MULTILINE)
    text = re.sub(r'^### (.+)$', r'<h3>\1</h3>', text, flags=re.MULTILINE)

    # Bold
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)

    # Italic
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)

    # Inline code
    text = re.sub(r'`(.+?)`', r'<code>\1</code>', text)

    # Links [text](url)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2" style="color:#60a5fa">\1</a>', text)

    # Bullet points
    text = re.sub(r'^\*   (.+)$', r'<li>\1</li>', text, flags=re.MULTILINE)
    text = re.sub(r'^-   (.+)$', r'<li>\1</li>', text, flags=re.MULTILINE)
    text = re.sub(r'^\* (.+)$', r'<li>\1</li>', text, flags=re.MULTILINE)
    text = re.sub(r'^- (.+)$', r'<li>\1</li>', text, flags=re.MULTILINE)

    # Numbered lists
    text = re.sub(r'^\d+\. (.+)$', r'<li>\1</li>', text, flags=re.MULTILINE)

    # Wrap consecutive <li> tags in <ul>
    text = re.sub(r'(<li>.*?</li>(\n<li>.*?</li>)*)', r'<ul>\1</ul>', text, flags=re.DOTALL)

    # Paragraphs (double newlines)
    paragraphs = text.split('\n\n')
    result = []
    for p in paragraphs:
        p = p.strip()
        if not p:
            continue
        if p.startswith('<h') or p.startswith('<ul') or p.startswith('<li'):
            result.append(p)
        else:
            result.append(f'<p>{p}</p>')

    return '\n'.join(result)


EMAIL_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Cherry AI Digest</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }

    body {
      background: #0a0f1e;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      color: #e2e8f0;
      padding: 0;
    }

    .wrapper {
      max-width: 860px;
      margin: 0 auto;
      padding: 30px 20px;
    }

    /* ── HEADER ── */
    .header {
      background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #1e3a5f 100%);
      border-radius: 16px;
      padding: 36px 40px;
      margin-bottom: 24px;
      border: 1px solid #3730a3;
      position: relative;
      overflow: hidden;
    }
    .header::before {
      content: '';
      position: absolute;
      top: -50%;
      right: -20%;
      width: 300px;
      height: 300px;
      background: radial-gradient(circle, rgba(99,102,241,0.15) 0%, transparent 70%);
      border-radius: 50%;
    }
    .header-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 12px;
    }
    .logo {
      font-size: 28px;
      font-weight: 800;
      letter-spacing: -0.5px;
      color: #fff;
    }
    .logo span { color: #a78bfa; }
    .badge {
      background: rgba(167,139,250,0.2);
      border: 1px solid rgba(167,139,250,0.4);
      color: #a78bfa;
      padding: 4px 12px;
      border-radius: 20px;
      font-size: 12px;
      font-weight: 600;
      letter-spacing: 0.5px;
      text-transform: uppercase;
    }
    .header-sub {
      color: #94a3b8;
      font-size: 14px;
    }
    .header-sub strong { color: #c4b5fd; }

    /* ── META ROW ── */
    .meta-row {
      display: flex;
      gap: 12px;
      margin-bottom: 24px;
    }
    .meta-pill {
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 8px;
      padding: 10px 18px;
      font-size: 13px;
      color: #94a3b8;
      flex: 1;
      text-align: center;
    }
    .meta-pill strong {
      display: block;
      font-size: 20px;
      font-weight: 700;
      color: #e2e8f0;
      margin-bottom: 2px;
    }

    /* ── SECTION CARDS ── */
    .section {
      background: #111827;
      border: 1px solid #1f2937;
      border-radius: 12px;
      margin-bottom: 20px;
      overflow: hidden;
    }
    .section-header {
      padding: 16px 24px;
      border-bottom: 1px solid #1f2937;
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .section-icon {
      font-size: 20px;
    }
    .section-title {
      font-size: 15px;
      font-weight: 700;
      color: #f1f5f9;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }
    .section-body {
      padding: 20px 24px;
      line-height: 1.75;
      font-size: 14.5px;
      color: #cbd5e1;
    }

    /* ── TYPOGRAPHY ── */
    .section-body h1 {
      font-size: 18px;
      font-weight: 700;
      color: #f1f5f9;
      margin: 20px 0 10px;
      padding-bottom: 8px;
      border-bottom: 1px solid #1f2937;
    }
    .section-body h2 {
      font-size: 16px;
      font-weight: 600;
      color: #e2e8f0;
      margin: 18px 0 8px;
    }
    .section-body h3 {
      font-size: 14px;
      font-weight: 600;
      color: #a78bfa;
      margin: 14px 0 6px;
    }
    .section-body p { margin-bottom: 12px; }
    .section-body ul {
      padding-left: 20px;
      margin-bottom: 12px;
    }
    .section-body li {
      margin-bottom: 8px;
      color: #cbd5e1;
    }
    .section-body strong { color: #f1f5f9; }
    .section-body em { color: #94a3b8; }
    .section-body code {
      background: #1e293b;
      color: #7dd3fc;
      padding: 2px 6px;
      border-radius: 4px;
      font-size: 13px;
      font-family: 'Cascadia Code', 'Fira Code', monospace;
    }
    .section-body a {
      color: #60a5fa;
      text-decoration: none;
    }

    /* ── SIGNAL INDICATORS ── */
    .signal-high {
      background: rgba(34,197,94,0.1);
      border-left: 3px solid #22c55e;
      padding: 10px 14px;
      border-radius: 0 6px 6px 0;
      margin: 12px 0;
    }
    .signal-medium {
      background: rgba(234,179,8,0.1);
      border-left: 3px solid #eab308;
      padding: 10px 14px;
      border-radius: 0 6px 6px 0;
      margin: 12px 0;
    }

    /* ── FOOTER ── */
    .footer {
      text-align: center;
      padding: 24px;
      color: #475569;
      font-size: 12px;
      border-top: 1px solid #1e293b;
      margin-top: 12px;
    }
    .footer a { color: #6366f1; text-decoration: none; }

    /* ── CHANGE DETECTION BADGE ── */
    .change-badge {
      display: inline-block;
      background: rgba(34,197,94,0.15);
      border: 1px solid rgba(34,197,94,0.3);
      color: #4ade80;
      padding: 2px 8px;
      border-radius: 4px;
      font-size: 11px;
      font-weight: 600;
      margin-left: 8px;
    }
  </style>
</head>
<body>
<div class="wrapper">

  <!-- HEADER -->
  <div class="header">
    <div class="header-top">
      <div class="logo">🍒 <span>Cherry</span> AI</div>
      <div class="badge">{{ report_type }} Brief</div>
    </div>
    <div class="header-sub">
      Research Intelligence for <strong>Prashant</strong> &nbsp;·&nbsp; {{ date }}
    </div>
  </div>

  <!-- META PILLS -->
  <div class="meta-row">
    <div class="meta-pill">
      <strong>{{ stats.news_count }}</strong>
      News Items
    </div>
    <div class="meta-pill">
      <strong>{{ stats.repo_count }}</strong>
      GitHub Repos
    </div>
    <div class="meta-pill">
      <strong>{{ stats.model_count }}</strong>
      HF Models
    </div>
    <div class="meta-pill">
      <strong>{{ stats.paper_count }}</strong>
      Papers
    </div>
  </div>

  <!-- MAIN DIGEST -->
  <div class="section">
    <div class="section-header">
      <span class="section-icon">📡</span>
      <span class="section-title">AI Research Brief</span>
    </div>
    <div class="section-body">
      {{ content_html }}
    </div>
  </div>

  <!-- FOOTER -->
  <div class="footer">
    Generated by Cherry AI &nbsp;·&nbsp; Powered by Gemini 2.5 Pro &nbsp;·&nbsp;
    Sources: OpenAI, Anthropic, Google, Meta, NVIDIA, Hugging Face, GitHub, arXiv +10 more
    <br><br>
    {{ date }} &nbsp;·&nbsp; Cherry AI Research Intelligence System
  </div>

</div>
</body>
</html>
"""


def build_html(
    content: str,
    report_type: str = "Daily",
    stats: dict = None,
) -> str:
    """
    Build professional HTML email from markdown digest content.
    """
    if stats is None:
        stats = {"news_count": 0, "repo_count": 0, "model_count": 0, "paper_count": 0}

    content_html = markdown_to_html(content)
    today = datetime.now().strftime("%A, %B %d %Y")

    template = Template(EMAIL_TEMPLATE)
    return template.render(
        content_html=content_html,
        report_type=report_type,
        date=today,
        stats=stats,
    )


def save_report_file(content: str, report_type: str = "daily") -> str:
    """
    Save markdown report to reports/ directory.
    """
    from pathlib import Path
    from datetime import datetime

    Path("reports").mkdir(exist_ok=True)
    date_str = datetime.now().strftime("%Y-%m-%d_%H%M")
    filename = f"reports/{date_str}_{report_type}.md"
    Path(filename).write_text(content, encoding="utf-8")
    return filename