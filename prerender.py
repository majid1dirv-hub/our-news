import subprocess, json, html, os, re
from datetime import datetime, timezone, timedelta
REF="gtaqnajuueosfgqpanoh"; BASE="https://ournews.pages.dev"
q="select title,slug,excerpt,body,hero_image_url,published_at,seo_title,seo_description from articles where status='published' order by published_at desc;"
r=subprocess.run(["python3","/home/hatch/workspace/custom-connectors/custom.supabase/bin/supabase_api.py","POST",f"/v1/projects/{REF}/database/query",json.dumps({"query":q})],capture_output=True,text=True)
arts=json.loads(r.stdout[r.stdout.index('['):])
repo=os.path.expanduser("~/workspace/our-news-repo")
shell=open(os.path.join(repo,"index.html")).read()
paths=["index.html","sw.js","sitemap.xml","robots.txt","feed.xml","news-sitemap.xml","_redirects","_headers","llms.txt"]
# SPA routes get real folders: Cloudflare Pages rewrites to /index.html
# 308-redirect to / (clean-URL handling), so _redirects cannot serve them.
SPA_ROUTES={"latest":"Latest News","explore":"Explore — All Sections","categories":"Explore — All Sections","about":"About Us","contact":"Contact Us","editorial":"Editorial Policy","corrections":"Corrections Policy","privacy":"Privacy Policy","terms":"Terms & Conditions","sitemap":"Sitemap","search":"Search","section/latest":"Latest News"}
for route,title in SPA_ROUTES.items():
    page=re.sub(r"<title>.*?</title>",f"<title>{title} | Our News</title>",shell,count=1,flags=re.S)
    page=re.sub(r'(<link rel="canonical"[^>]*href=")[^"]*(")',lambda m:m.group(1)+f"{BASE}/{route}"+m.group(2),page,count=1)
    d=os.path.join(repo,route); os.makedirs(d,exist_ok=True)
    open(os.path.join(d,"index.html"),"w").write(page)
    paths.append(f"{route}/index.html")
def esc(s): return html.escape(s or "",quote=True)
for a in arts:
    page=shell
    title=esc(a.get("seo_title") or a["title"]); desc=esc(a.get("seo_description") or a.get("excerpt") or "")
    url=f"{BASE}/news/{a['slug']}"
    page=re.sub(r"<title>.*?</title>",f"<title>{title} | Our News</title>",page,count=1,flags=re.S)
    page=re.sub(r'(<link rel="canonical"[^>]*href=")[^"]*(")',r"\g<1>"+url+r"\g<2>",page,count=1)
    page=re.sub(r'(<meta name="description"[^>]*content=")[^"]*(")',lambda m:m.group(1)+desc+m.group(2),page,count=1)
    img=esc(a.get("hero_image_url") or "")
    page=re.sub(r'(<meta property="og:type"[^>]*content=")[^"]*(")',r"\g<1>article\g<2>",page,count=1)
    page=re.sub(r'(<meta property="og:url"[^>]*content=")[^"]*(")',lambda m:m.group(1)+url+m.group(2),page,count=1)
    page=re.sub(r'(<meta property="og:title"[^>]*content=")[^"]*(")',lambda m:m.group(1)+title+m.group(2),page,count=1)
    page=re.sub(r'(<meta property="og:description"[^>]*content=")[^"]*(")',lambda m:m.group(1)+desc+m.group(2),page,count=1)
    if img:
        page=re.sub(r'(<meta property="og:image"[^>]*content=")[^"]*(")',lambda m:m.group(1)+img+m.group(2),page,count=1)
        page=re.sub(r'(<meta name="twitter:image"[^>]*content=")[^"]*(")',lambda m:m.group(1)+img+m.group(2),page,count=1)
    page=re.sub(r'(<meta property="og:image:alt"[^>]*content=")[^"]*(")',lambda m:m.group(1)+title+m.group(2),page,count=1)
    page=re.sub(r'(<meta name="twitter:title"[^>]*content=")[^"]*(")',lambda m:m.group(1)+title+m.group(2),page,count=1)
    page=re.sub(r'(<meta name="twitter:description"[^>]*content=")[^"]*(")',lambda m:m.group(1)+desc+m.group(2),page,count=1)
    page=page.replace("</head>",f'<meta property="article:published_time" content="{esc(a.get("published_at") or "")}" /><meta property="article:author" content="Our News Desk" /></head>',1)
    schema={"@context":"https://schema.org","@type":"NewsArticle","headline":a["title"],"description":a.get("excerpt") or "","image":[a["hero_image_url"]] if a.get("hero_image_url") else [],"datePublished":a.get("published_at"),"author":{"@type":"Organization","name":"Our News Desk"},"publisher":{"@type":"NewsMediaOrganization","name":"Our News","logo":{"@type":"ImageObject","url":"https://gtaqnajuueosfgqpanoh.supabase.co/storage/v1/object/public/brand/our-news-logo.png"}},"mainEntityOfPage":url,"url":url}
    body_html="".join((f"<h2>{esc(p.lstrip(chr(35)).strip())}</h2>" if p.strip().startswith("##") else f"<p>{esc(p)}</p>") for p in (a.get("body") or "").split("\n\n") if p.strip())
    page=page.replace("</body>",f'<noscript><article><h1>{esc(a["title"])}</h1>{body_html}</article></noscript><script type="application/ld+json">{json.dumps(schema)}</script></body>',1)
    d=os.path.join(repo,"news",a["slug"]); os.makedirs(d,exist_ok=True)
    open(os.path.join(d,"index.html"),"w").write(page)
    paths.append(f"news/{a['slug']}/index.html")
SECTIONS={
 "ai":("AI News","Latest artificial intelligence news: AI models, safety, regulation and the companies building them, covered for readers in the USA, Canada and the UK."),
 "usa":("USA","Latest news from the United States: politics, policy, business and the stories shaping America, reported for an international audience."),
 "canada":("Canada","Latest news from Canada: politics, trade, business and national stories, reported for readers in Canada, the USA and the UK."),
 "uk":("UK","Latest news from the United Kingdom: politics, policy, business and sport, reported for readers in the UK, USA and Canada."),
 "world":("World","Major world news and international developments, reported clearly with the context readers in the USA, Canada and the UK need."),
 "business":("Business & Finance","Business and finance news: markets, companies, trade and the economy, explained without hype."),
 "sport":("Sport","Sports news and results from the UK, USA, Canada and around the world."),
 "pakistan":("Pakistan","News from Pakistan with international relevance: politics, business, technology and major national stories."),
 "china":("China","News from China covering artificial intelligence, technology, trade and its impact on the USA, Canada and the UK."),
 "trending":("Trending","Recent stories from every Our News desk, newest first, ordered by publication time."),
}
for slug,(name,desc) in SECTIONS.items():
    page=shell; url=f"{BASE}/section/{slug}"; title=f"{name} | Our News"
    page=re.sub(r"<title>.*?</title>",f"<title>{esc(title)}</title>",page,count=1,flags=re.S)
    page=re.sub(r'(<link rel="canonical"[^>]*href=")[^"]*(")',r"\g<1>"+url+r"\g<2>",page,count=1)
    page=re.sub(r'(<meta name="description"[^>]*content=")[^"]*(")',lambda m:m.group(1)+esc(desc)+m.group(2),page,count=1)
    page=re.sub(r'(<meta property="og:url"[^>]*content=")[^"]*(")',r"\g<1>"+url+r"\g<2>",page,count=1)
    page=re.sub(r'(<meta property="og:title"[^>]*content=")[^"]*(")',lambda m:m.group(1)+esc(title)+m.group(2),page,count=1)
    page=re.sub(r'(<meta property="og:description"[^>]*content=")[^"]*(")',lambda m:m.group(1)+esc(desc)+m.group(2),page,count=1)
    page=re.sub(r'(<meta name="twitter:title"[^>]*content=")[^"]*(")',lambda m:m.group(1)+esc(title)+m.group(2),page,count=1)
    page=re.sub(r'(<meta name="twitter:description"[^>]*content=")[^"]*(")',lambda m:m.group(1)+esc(desc)+m.group(2),page,count=1)
    d=os.path.join(repo,"section",slug); os.makedirs(d,exist_ok=True)
    open(os.path.join(d,"index.html"),"w").write(page)
    paths.append(f"section/{slug}/index.html")
urls=[f"  <url><loc>{BASE}/{r}</loc><changefreq>weekly</changefreq><priority>0.5</priority></url>" for r in ["about","contact","editorial","privacy","terms","corrections","explore","latest"]]+[f"  <url><loc>{BASE}/section/latest</loc><changefreq>hourly</changefreq><priority>0.8</priority></url>",f"  <url><loc>{BASE}/categories</loc><changefreq>daily</changefreq><priority>0.6</priority></url>"]+[f"  <url><loc>{BASE}/</loc><changefreq>hourly</changefreq><priority>1.0</priority></url>"]
for slug in SECTIONS:
    urls.append(f"  <url><loc>{BASE}/section/{slug}</loc><changefreq>daily</changefreq><priority>0.7</priority></url>")
for a in arts:
    urls.append(f"  <url><loc>{BASE}/news/{a['slug']}</loc><lastmod>{(a.get('published_at') or '')[:10]}</lastmod><changefreq>daily</changefreq><priority>0.8</priority></url>")
open(os.path.join(repo,"sitemap.xml"),"w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"\n".join(urls)+"\n</urlset>\n")
items=""
for a in arts:
    d=datetime.fromisoformat(a["published_at"].replace("Z","+00:00"))
    items+=f"<item><title>{esc(a['title'])}</title><link>{BASE}/news/{a['slug']}</link><guid>{BASE}/news/{a['slug']}</guid><description>{esc(a.get('excerpt'))}</description><pubDate>{d.strftime('%a, %d %b %Y %H:%M:%S GMT')}</pubDate><author>Our News Desk</author></item>\n"
open(os.path.join(repo,"feed.xml"),"w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Our News</title><link>{BASE}/</link><description>Trusted News, Always</description><language>en</language>\n{items}</channel></rss>\n')
cut=datetime.now(timezone.utc)-timedelta(hours=48)
ns=[a for a in arts if datetime.fromisoformat(a["published_at"].replace("Z","+00:00"))>cut]
nurls="\n".join(f"<url><loc>{BASE}/news/{a['slug']}</loc><news:news><news:publication><news:name>Our News</news:name><news:language>en</news:language></news:publication><news:publication_date>{a['published_at'][:19].replace(' ','T')}Z</news:publication_date><news:title>{esc(a['title'])}</news:title></news:news></url>" for a in ns)
open(os.path.join(repo,"news-sitemap.xml"),"w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n'+nurls+"\n</urlset>\n")
open("/tmp/ournews-paths","wb").write(b"\0".join(p.encode() for p in paths)+b"\0")
print(len(arts),"articles prerendered,",len(ns),"in news sitemap")
