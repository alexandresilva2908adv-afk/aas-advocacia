#!/usr/bin/env python3
import json, shutil, html
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "_agendados" / "manifest.json"
BASE = "https://alexandresilva2908adv-afk.github.io/aas-advocacia/"
now = datetime.now(ZoneInfo("America/Sao_Paulo"))
items = json.loads(MANIFEST.read_text(encoding="utf-8"))
published = []

for item in items:
    when = datetime.fromisoformat(item["publicar_em"])
    source = ROOT / "_agendados" / item["arquivo"]
    target = ROOT / item["arquivo"]
    if now >= when and source.exists() and not target.exists():
        shutil.copyfile(source, target)
        published.append(item)

# Rebuild the public content index from every scheduled article already due.
due = [i for i in items if now >= datetime.fromisoformat(i["publicar_em"]) and (ROOT / i["arquivo"]).exists()]
cards = "\n".join(
    f'<article class="card"><h2>{html.escape(i["titulo"])}</h2><p>{html.escape(i["descricao"])}</p>'
    f'<p><a href="{i["arquivo"]}">Ler conteúdo informativo</a></p></article>'
    for i in reversed(due)
)
if not cards:
    cards = '<section class="card"><h2>Novos conteúdos</h2><p>Novos conteúdos informativos serão publicados nesta página conforme o calendário editorial da AAS.</p></section>'

conteudos = f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Conteúdos jurídicos | AAS - Advocacia e Assessoria Jurídica</title>
<meta name="description" content="Conteúdos informativos da AAS - Advocacia e Assessoria Jurídica sobre Direito Criminal, Família e Consumidor.">
<meta name="robots" content="index,follow"><meta name="theme-color" content="#081a36">
<link rel="canonical" href="{BASE}conteudos.html">
<style>*{{margin:0;padding:0;box-sizing:border-box}}body{{font-family:"Segoe UI",Arial,sans-serif;background:#efefef;color:#333;line-height:1.8}}.navbar{{background:#081a36;padding:18px;text-align:center}}.navbar a{{color:#fff;text-decoration:none;font-weight:600;margin:0 14px}}.hero{{background:#081a36;color:#fff;text-align:center;padding:48px 20px}}.hero h1{{color:#d4af37}}.container{{max-width:1000px;margin:auto;padding:40px 20px}}.card{{background:#fff;padding:32px;margin-bottom:24px;border-radius:20px;box-shadow:0 10px 30px rgba(0,0,0,.08)}}.card h2{{color:#081a36;margin-bottom:12px}}.card a{{color:#081a36;font-weight:700}}footer{{background:#081a36;color:#fff;text-align:center;padding:42px 20px}}footer h2{{color:#d4af37}}.navbar a:hover{{color:#d4af37}}.brand-header{{background:#081a36;text-align:center;padding:16px 16px 6px}}.brand-header img{{display:block;width:auto;max-width:min(94vw,620px);height:min(58vh,580px);object-fit:contain;object-position:center;margin:0 auto}}.hero{{padding:18px 20px 28px}}.hero p{{margin:10px 0 18px}}.btn{{display:inline-block;background:#128C7E;padding:14px 28px;border-radius:9px;color:#fff!important;text-decoration:none;font-weight:700}}.whatsapp{{position:fixed;right:18px;bottom:18px;width:64px;height:64px;border-radius:50%;background:#128C7E;display:flex;align-items:center;justify-content:center;font-size:29px;text-decoration:none;color:#fff;z-index:9999;box-shadow:0 6px 18px rgba(0,0,0,.25)}}footer a{{color:#f0c84b}}@media(max-width:768px){{.navbar a{{margin:0 8px;font-size:14px}}.brand-header{{padding:10px 12px 2px}}.brand-header img{{max-width:92vw;height:min(46vh,400px)}}.hero{{padding:16px 16px 24px}}.container{{padding:24px 15px}}.card{{padding:25px 20px}}.whatsapp{{right:12px;bottom:12px;width:58px;height:58px}}}}</style></head>
<body><nav class="navbar"><a href="index.html">Início</a><a href="direito-criminal.html">Direito Criminal</a><a href="conteudos.html">Conteúdos</a><a href="index.html#contato">Contato</a></nav>
<header class="brand-header"><a href="index.html" aria-label="Voltar à página inicial da AAS - Advocacia e Assessoria Jurídica"><img src="banner-principal.png.png" alt="AAS - Advocacia e Assessoria Jurídica — Alexandre Augusto da Silva" loading="eager" fetchpriority="high"></a></header>
<header class="hero"><h1>Conteúdos jurídicos</h1><p>AAS - Advocacia e Assessoria Jurídica — informação clara, técnica e responsável.</p><p><a class="btn" href="https://wa.me/5531990035982" target="_blank" rel="noopener noreferrer">Falar com o advogado no WhatsApp</a></p></header>
<main class="container">{cards}</main>
<footer><h2>AAS - Advocacia e Assessoria Jurídica</h2><p>Técnica. Estratégia. Excelência.</p><p>Alexandre Augusto da Silva | OAB/MG 254.961</p></footer><a class="whatsapp" href="https://wa.me/5531990035982" target="_blank" rel="noopener noreferrer" aria-label="Falar com a AAS - Advocacia e Assessoria Jurídica pelo WhatsApp">✆</a></body></html>
'''
(ROOT / "conteudos.html").write_text(conteudos, encoding="utf-8")

# Add the content index and due articles to the sitemap once.
sitemap_path = ROOT / "sitemap.xml"
sitemap = sitemap_path.read_text(encoding="utf-8") if sitemap_path.exists() else '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n</urlset>\n'
for path in ["conteudos.html"] + [i["arquivo"] for i in due]:
    url = BASE + path
    if url not in sitemap:
        sitemap = sitemap.replace("</urlset>", f"  <url><loc>{url}</loc></url>\n</urlset>")
sitemap_path.write_text(sitemap, encoding="utf-8")

print(f"Agora: {now.isoformat()}")
print("Publicados nesta execução:", ", ".join(i["arquivo"] for i in published) or "nenhum")
