"""Render presentation.md to presentation.html (16:9 slides). PDF: node render_pdf.js."""
import pathlib, re
import markdown

here = pathlib.Path(__file__).parent
slides = (here / "presentation.md").read_text().split("\n---\n")
css = """
:root{--ink:#191919;--muted:#666;--accent:#257de0;--bg:#ffffff;--rule:#e6e6e6}
@page{size:1280px 720px;margin:0}
body{margin:0;background:#888;font-family:'Segoe UI',Helvetica,Arial,sans-serif;color:var(--ink)}
section{width:1280px;height:720px;box-sizing:border-box;padding:56px 72px;background:var(--bg);margin:0 auto 24px;
 page-break-after:always;display:flex;flex-direction:column;overflow:hidden;position:relative}
section:first-child{justify-content:center;background:linear-gradient(135deg,#0e3d7e,#257de0);color:#fff}
section:first-child h1{font-size:54px;color:#fff;border:0}
section:first-child h2{color:#cce3fd;font-size:32px}
h1{font-size:38px;margin:0 0 20px;padding-bottom:12px;border-bottom:3px solid var(--accent)}
h2{margin:0 0 12px}
li,p,td,th{font-size:22px;line-height:1.45}
ul{margin:4px 0}
table{border-collapse:collapse;margin:8px 0;width:100%}
th,td{border-bottom:1px solid var(--rule);padding:8px 12px;text-align:left}
th{color:var(--muted);font-weight:600}
img{max-height:470px;max-width:100%;object-fit:contain;align-self:center}
section p:last-child{color:var(--muted);font-size:20px}
.num{position:absolute;bottom:18px;right:32px;font-size:14px;color:var(--muted)}
@media print{body{background:none}section{margin:0}}
"""
html = [f"<!doctype html><html><head><meta charset='utf-8'><title>Nassau Candy Profitability</title><style>{css}</style></head><body>"]
for i, s in enumerate(slides, 1):
    body = markdown.markdown(s.strip(), extensions=["tables"])
    html.append(f"<section>{body}<div class='num'>{i} / {len(slides)}</div></section>")
html.append("</body></html>")
(here / "presentation.html").write_text("\n".join(html))
print(len(slides), "slides")
