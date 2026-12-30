import subprocess, json, html, os, re
from datetime import datetime, timezone, timedelta
REF="gtaqnajuueosfgqpanoh"; BASE="https://ournews.pages.dev"
q="select title,slug,excerpt,body,hero_image_url,published_at,updated_at,seo_title,seo_description,category_id from articles where status='published' order by published_at desc;"
r=subprocess.run(["python3","/home/hatch/workspace/custom-connectors/custom.supabase/bin/supabase_api.py","POST",f"/v1/projects/{REF}/database/query",json.dumps({"query":q})],capture_output=True,text=True)
arts=json.loads(r.stdout[r.stdout.index('['):])
repo=os.path.expanduser("~/workspace/our-news-repo")
shell=open(os.path.join(repo,"index.html")).read()
paths=["index.html","admin.js","fallback.js","og-image.jpg","sw.js","sitemap.xml","robots.txt","feed.xml","news-sitemap.xml","_redirects","_headers","llms.txt"]
# SPA routes get real folders: Cloudflare Pages rewrites to /index.html
# 308-redirect to / (clean-URL handling), so _redirects cannot serve them.
def esc(s): return html.escape(s or "",quote=True)

# --- Static homepage/section text (26 Dec 2026, Rankify audit) ---
# The homepage shell used to ship an empty #app: H1 and headlines only
# existed after JavaScript ran, so simple crawlers saw word count 0 and
# no H1. Prerender now fills a marked static block in index.html with
# the real H1, intro and latest headlines (title + excerpt + link).
# The live JS replaces #app on load, so readers see the normal hero
# homepage; crawlers/no-JS readers get genuine readable news text.
# Every other prerendered page gets the block stripped (or its own
# section list) so homepage text never leaks onto article pages.
CAT_ID={1:"ai",2:"usa",3:"canada",4:"uk",5:"world",6:"business",7:"sport",8:"pakistan",9:"china",10:"trending"}
def _static_items(items):
    lis="".join(f'<li><a href="/news/{a["slug"]}/">{esc(a["title"])}</a> — {esc(a.get("excerpt") or "")}</li>' for a in items)
    return f"<ul>{lis}</ul>"
def _inject_static(page,block):
    return re.sub(r"<!--HOME-STATIC-START-->.*?<!--HOME-STATIC-END-->",
                  lambda m:"<!--HOME-STATIC-START-->"+block+"<!--HOME-STATIC-END-->",
                  page,count=1,flags=re.S)
def _home_block():
    intro=("World news today from Our News: the latest headlines for readers in the USA, Canada and the "
           "United Kingdom, covering artificial intelligence, politics, business, technology, sport and "
           "the trending global stories people are searching for now. Every story is researched from "
           "named, reputable sources, checked before publication and updated as verified facts change. "
           "Start with the newest headlines below, or browse a section: AI news, USA news, Canada news, "
           "UK news, world news, business and finance, sport, Pakistan, China and trending stories.")
    links=('<p>Browse: <a href="/section/ai/">AI News</a> · <a href="/section/usa/">USA</a> · '
           '<a href="/section/canada/">Canada</a> · <a href="/section/uk/">UK</a> · '
           '<a href="/section/world/">World</a> · <a href="/section/business/">Business</a> · '
           '<a href="/section/sport/">Sport</a> · <a href="/section/latest/">Latest News</a></p>')
    return (f'<div class="page"><h1>Latest USA, Canada, UK &amp; World News</h1><p>{intro}</p>'
            f'<h2>Latest headlines</h2>{_static_items(arts[:12])}{links}</div>')
def _section_block(slug,title,desc):
    name=title.split(":")[0].strip()
    if slug in ("latest","explore","categories"):
        items=arts[:12]
    else:
        items=[a for a in arts if CAT_ID.get(a.get("category_id"))==slug][:12]
    if not items:
        items=arts[:6]
    return f'<div class="page"><h1>{esc(name)}</h1><p>{esc(desc)}</p><h2>Latest stories</h2>{_static_items(items)}</div>'
open(os.path.join(repo,"index.html"),"w").write(_inject_static(shell,_home_block()))
shell=_inject_static(shell,"")
SPA_ROUTES={'latest': ('Latest News: USA, Canada, UK, World & AI Updates', 'The latest Our News stories from the USA, Canada, the UK and around the world, newest first, with AI, politics, business and trending coverage.'), 'explore': ('Explore All Sections: USA, Canada, UK & AI News', 'Explore every Our News section in one place: AI, USA, Canada, UK, China, world, business, sport, trending and latest stories, updated daily.'), 'categories': ('News Categories: AI, USA, Canada, UK & World News', 'Browse Our News by category: AI, USA, Canada, UK, China, world, business and finance, sport, Pakistan, trending and the latest stories daily.'), 'about': ('About Our News: Trusted USA, Canada & UK Coverage', 'About Our News: who we are, how stories are researched from named reputable sources, and our standards for accuracy, corrections and transparency.'), 'contact': ('Contact Our News: Tips, Corrections & Advertising', 'Contact Our News by email with news tips, corrections, feedback or advertising enquiries. We read every message and reply where a response is needed.'), 'editorial': ('Editorial Policy: Accuracy, Sources, Independence', 'Our News editorial policy: how we verify facts, attribute sources, separate news from opinion, handle allegations and keep coverage independent.'), 'corrections': ('Corrections Policy: How Our News Fixes Errors', 'How Our News corrects errors: report a mistake, what we check, how updates are labelled and how readers can see exactly what changed in a story.'), 'privacy': ('Privacy Policy: Data, Cookies and Analytics', 'Our News privacy policy: what data the site collects, how analytics and cookies are used, the current advertising status and how to contact us.'), 'terms': ('Terms & Conditions for Using the Our News Website', 'Terms for using Our News: acceptable use, copyright in our articles and images, external links, advertising enquiries and changes to these terms.'), 'faq': ('FAQ: About Our News, Sources & Corrections', 'Answers about Our News: what we cover, how stories are verified and sourced, how corrections work, advertising status and how to contact the newsroom.'), 'sitemap': ('Sitemap: All Our News Sections & Latest Articles', 'The Our News sitemap: every section and published article in one place, from AI, USA, Canada and UK news to world, business and sport coverage.'), 'search': ('Search Our News: Find USA, Canada, UK & AI News', 'Search Our News for stories on AI, the USA, Canada, the UK, China, world events, business, sport and trending topics, with newest results first.'), 'section/latest': ('Latest News: USA, Canada, UK, World & AI Updates', 'The latest Our News stories from the USA, Canada, the UK and around the world, newest first, with AI, politics, business and trending coverage.')}
def set_meta(page,title,desc,url):
    page=re.sub(r"<title>.*?</title>",f"<title>{esc(title)} | Our News</title>",page,count=1,flags=re.S)
    page=re.sub(r'(<link rel="canonical"[^>]*href=")[^"]*(")',lambda m:m.group(1)+url+m.group(2),page,count=1)
    page=re.sub(r'(<meta name="description"[^>]*content=")[^"]*(")',lambda m:m.group(1)+esc(desc)+m.group(2),page,count=1)
    page=re.sub(r'(<meta property="og:url"[^>]*content=")[^"]*(")',lambda m:m.group(1)+url+m.group(2),page,count=1)
    page=re.sub(r'(<meta property="og:title"[^>]*content=")[^"]*(")',lambda m:m.group(1)+esc(title)+" | Our News"+m.group(2),page,count=1)
    page=re.sub(r'(<meta property="og:description"[^>]*content=")[^"]*(")',lambda m:m.group(1)+esc(desc)+m.group(2),page,count=1)
    page=re.sub(r'(<meta name="twitter:title"[^>]*content=")[^"]*(")',lambda m:m.group(1)+esc(title)+" | Our News"+m.group(2),page,count=1)
    page=re.sub(r'(<meta name="twitter:description"[^>]*content=")[^"]*(")',lambda m:m.group(1)+esc(desc)+m.group(2),page,count=1)
    return page
# Admin views split out (27 Dec 2026): public pages no longer carry the
# ~23 KB admin templates; /admin/ loads /admin.js before the main script.
_admin=set_meta(shell,"Newsroom Admin","Our News newsroom admin.",BASE+"/admin/")
_admin=_admin.replace('content="index, follow, max-image-preview:large"','content="noindex, nofollow"',1)
_admin=_admin.replace('<script>\n"use strict";','<script src="/admin.js"></script>\n<script>\n"use strict";',1)
os.makedirs(os.path.join(repo,"admin"),exist_ok=True)
open(os.path.join(repo,"admin","index.html"),"w").write(_admin)
paths.append("admin/index.html")
for route,(title,desc) in SPA_ROUTES.items():
    page=set_meta(shell,title,desc,f"{BASE}/section/latest/" if route=="latest" else f"{BASE}/{route}/")
    if route in ("latest","explore","categories","section/latest"):
        page=_inject_static(page,_section_block("latest" if route in ("latest","section/latest") else route,title,desc))
    if route=="search":
        page=page.replace('content="index, follow, max-image-preview:large"','content="noindex, follow"',1)
    d=os.path.join(repo,route); os.makedirs(d,exist_ok=True)
    open(os.path.join(d,"index.html"),"w").write(page)
    paths.append(f"{route}/index.html")
for a in arts:
    page=shell
    title=esc(a.get("seo_title") or a["title"]); desc=esc(a.get("seo_description") or a.get("excerpt") or "")
    url=f"{BASE}/news/{a['slug']}/"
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
    iso=(a.get("published_at") or "")[:19].replace(" ","T")+"Z"
    iso_mod=((a.get("updated_at") or a.get("published_at") or "")[:19].replace(" ","T")+"Z")
    page=page.replace("</head>",f'<meta property="article:published_time" content="{iso}" /><meta property="article:modified_time" content="{iso_mod}" /><meta property="article:author" content="Our News Desk" /><meta name="twitter:image:alt" content="{title}" />'+(f'<link rel="preload" as="image" fetchpriority="high" href="{img}" />' if img else "")+'</head>',1)
    _inline_urls=re.findall(r"^!\[[^\]]*\]\((https?://[^\s)]+)(?:\s+\"[^\"]*\")?\)\s*$",a.get("body") or "",re.M)[:3]
    _schema_imgs=([a["hero_image_url"]] if a.get("hero_image_url") else [])+[u for u in _inline_urls if u!=a.get("hero_image_url")]
    schema={"@context":"https://schema.org","@type":"NewsArticle","headline":a["title"],"description":a.get("excerpt") or "","image":_schema_imgs,"datePublished":iso,"dateModified":iso_mod,"author":{"@type":"Organization","name":"Our News Desk"},"publisher":{"@type":"NewsMediaOrganization","name":"Our News","logo":{"@type":"ImageObject","url":"https://gtaqnajuueosfgqpanoh.supabase.co/storage/v1/object/public/brand/our-news-logo.png"}},"mainEntityOfPage":url,"url":url}
    # Note box + inline images (25 Dec 2026, compacted same day): a body
    # paragraph "Note on figures: ..." / "Editor's note: ..." /
    # "Note: Own title | ..." / "Note [Own title]: ..." renders as a
    # small styled aside under its own title in the noscript copy too,
    # markdown links become source links. A paragraph that is only
    # ![alt](https://url "Caption") renders as a captioned inline
    # figure (URL only, lazy, relevant pictures only, max 3/article).
    def _note(p):
        m=re.match(r"\s*(note on figures|editor'?s note|note)(?:\s*\[([^\]]{1,80})\])?\s*:\s*",p,re.I)
        if not m: return None
        text=p[m.end():].strip()
        head=(m.group(2) or "").strip() or ("Note on disputed figures" if "figures" in m.group(1).lower() else "Editor\u2019s note")
        if not m.group(2) and m.group(1).lower()=="note":
            pipe=re.match(r"^([^|]{3,80})\|\s*(.+)$",text,re.S)
            if pipe: head,text=pipe.group(1).strip(),pipe.group(2).strip()
        head=re.sub(r"[<>\"']","",head)[:80].strip() or "Editor\u2019s note"
        text=esc(text)
        text=re.sub(r"\[([^\]]+)\]\(((?:https?://|/)[^\s)]+)\)",lambda m:'<a href="'+m.group(2)+'"'+(' target="_blank" rel="noopener"' if m.group(2).startswith("http") else "")+'>'+m.group(1)+'</a>',text)
        return f'<aside class="note-box" role="note" aria-label="{esc(head)}"><h2>{esc(head)}</h2><p>{text}</p></aside>'
    _img_count=[0]
    def _inline_img(p):
        m=re.match(r'^!\[([^\]]*)\]\((https?://[^\s)]+)(?:\s+"([^"]*)")?\)$',p.strip())
        if not m: return None
        if _img_count[0]>=3: return ""
        _img_count[0]+=1
        cap=f"<figcaption>{esc(m.group(3).strip())}</figcaption>" if (m.group(3) or "").strip() else ""
        return f'<figure class="inline-img"><img loading="lazy" decoding="async" width="800" height="450" src="{esc(m.group(2))}" alt="{esc(m.group(1).strip())}">{cap}</figure>'
    def _md(s):
        s=esc(s)
        s=re.sub(r"\[([^\]]+)\]\(((?:https?://|/)[^\s)]+)\)",lambda m:'<a href="'+m.group(2).replace(chr(34),"%22")+'"'+(' target="_blank" rel="noopener"' if m.group(2).startswith("http") and not m.group(2).startswith(BASE+"/") else "")+'>'+m.group(1)+'</a>',s)
        s=re.sub(r"\*\*([^*]+)\*\*",r"<strong>\1</strong>",s)
        return re.sub(r"\*([^*\n]+)\*",r"<em>\1</em>",s)
    def _para(p):
        n=_note(p)
        if n is not None: return n
        im=_inline_img(p)
        if im is not None: return im
        raw=p.strip()
        lines=[x.strip() for x in raw.splitlines() if x.strip()]
        if len(lines)>1 and all(x.startswith("- ") for x in lines):
            return "<ul>"+"".join(f"<li>{_md(x[2:].strip())}</li>" for x in lines)+"</ul>"
        hm=re.match(r"^#{1,6}\s+(.+)$",raw)
        if hm: return f"<h2>{_md(hm.group(1).strip())}</h2>"
        if len(raw)<140 and raw.endswith("?"): return f"<h2>{_md(raw)}</h2>"
        return f"<p>{_md(' '.join(lines))}</p>"
    body_html="".join(_para(p) for p in (a.get("body") or "").split("\n\n") if p.strip())
    crumbs={"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":BASE+"/"},{"@type":"ListItem","position":2,"name":a["title"],"item":url}]}
    page=page.replace("</head>",f'<script type="application/ld+json">{json.dumps(schema)}</script><script type="application/ld+json">{json.dumps(crumbs)}</script></head>',1)
    _rel=[x for x in arts if x["slug"]!=a["slug"] and x.get("category_id")==a.get("category_id")][:4]
    if len(_rel)<4: _rel+= [x for x in arts if x["slug"]!=a["slug"] and x not in _rel][:4-len(_rel)]
    _rel_html='<nav aria-label="Related stories"><h2>Related stories</h2><ul>'+"".join(f'<li><a href="/news/{x["slug"]}/">{esc(x["title"])}</a></li>' for x in _rel)+"</ul></nav>"
    page=_inject_static(page,f'<article class="page"><h1>{esc(a["title"])}</h1><p>{esc(a.get("excerpt") or "")}</p>{body_html}{_rel_html}</article>')
    d=os.path.join(repo,"news",a["slug"]); os.makedirs(d,exist_ok=True)
    open(os.path.join(d,"index.html"),"w").write(page)
    paths.append(f"news/{a['slug']}/index.html")
SECTIONS={'ai': ('AI News: Models, Safety, Regulation & Companies', 'Latest artificial intelligence news: AI models, safety, regulation and the companies building them, covered for readers in the USA, Canada and UK.'), 'usa': ('USA News: Politics, Policy, Business & America', 'Latest news from the United States: politics, policy, business and the stories shaping America, reported clearly for an international audience.'), 'canada': ('Canada News: Politics, Trade, Business & National', 'Latest news from Canada: politics, trade, business and national stories, reported for readers in Canada, the United States and the United Kingdom.'), 'uk': ('UK News: Politics, Policy, Business, Sport & More', 'Latest news from the United Kingdom: politics, policy, business and sport, reported for readers in the UK, the United States and Canada daily.'), 'world': ('World News: Major International Stories & Context', 'Major world news and international developments, reported clearly with the context readers in the USA, Canada and the United Kingdom need most.'), 'business': ('Business & Finance News: Markets, Trade & Economy', 'Business and finance news: markets, companies, trade and the economy, explained without hype for readers in the USA, Canada and the United Kingdom.'), 'sport': ('Sport News: Results & Stories From UK, USA & More', 'Sports news and results from the UK, USA, Canada and around the world, with the key facts, context and what happens next in every story told.'), 'pakistan': ('Pakistan News: Politics, Business & Major Stories', 'News from Pakistan with international relevance: politics, business, technology and major national stories, reported with clear context for readers.'), 'china': ('China News: AI, Technology, Trade & Global Impact', 'News from China covering artificial intelligence, technology, trade and its impact on the USA, Canada and the United Kingdom, updated as it develops.'), 'trending': ('Trending News: Recent Stories, Newest First Daily', 'Recent stories from every Our News desk, newest first and ordered by publication time, covering AI, the USA, Canada, the UK and world events.')}
for slug,(title,desc) in SECTIONS.items():
    page=set_meta(shell,title,desc,f"{BASE}/section/{slug}/")
    page=_inject_static(page,_section_block(slug,title,desc))
    d=os.path.join(repo,"section",slug); os.makedirs(d,exist_ok=True)
    open(os.path.join(d,"index.html"),"w").write(page)
    paths.append(f"section/{slug}/index.html")
urls=[f"  <url><loc>{BASE}/{r}/</loc><changefreq>weekly</changefreq><priority>0.5</priority></url>" for r in ["about","contact","editorial","privacy","terms","corrections","faq","explore"]]+[f"  <url><loc>{BASE}/section/latest/</loc><changefreq>hourly</changefreq><priority>0.8</priority></url>",f"  <url><loc>{BASE}/categories/</loc><changefreq>daily</changefreq><priority>0.6</priority></url>"]+[f"  <url><loc>{BASE}/</loc><changefreq>hourly</changefreq><priority>1.0</priority></url>"]
for slug in SECTIONS:
    urls.append(f"  <url><loc>{BASE}/section/{slug}/</loc><changefreq>daily</changefreq><priority>0.7</priority></url>")
for a in arts:
    urls.append(f"  <url><loc>{BASE}/news/{a['slug']}/</loc><lastmod>{(a.get('updated_at') or a.get('published_at') or '')[:10]}</lastmod><changefreq>daily</changefreq><priority>0.8</priority></url>")
open(os.path.join(repo,"sitemap.xml"),"w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"\n".join(urls)+"\n</urlset>\n")
items=""
for a in arts:
    d=datetime.fromisoformat(a["published_at"].replace("Z","+00:00"))
    items+=f"<item><title>{esc(a['title'])}</title><link>{BASE}/news/{a['slug']}/</link><guid>{BASE}/news/{a['slug']}/</guid><description>{esc(a.get('excerpt'))}</description><pubDate>{d.strftime('%a, %d %b %Y %H:%M:%S GMT')}</pubDate><author>Our News Desk</author></item>\n"
open(os.path.join(repo,"feed.xml"),"w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Our News</title><link>{BASE}/</link><description>Trusted News, Always</description><language>en</language>\n{items}</channel></rss>\n')
cut=datetime.now(timezone.utc)-timedelta(hours=48)  # Google News: last 48 hours only
ns=[a for a in arts if datetime.fromisoformat(a["published_at"].replace("Z","+00:00"))>=cut]
nurls="\n".join(f"<url><loc>{BASE}/news/{a['slug']}/</loc><news:news><news:publication><news:name>Our News</news:name><news:language>en</news:language></news:publication><news:publication_date>{a['published_at'][:19].replace(' ','T')}Z</news:publication_date><news:title>{esc(a['title'])}</news:title></news:news></url>" for a in ns)
open(os.path.join(repo,"news-sitemap.xml"),"w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n'+nurls+"\n</urlset>\n")
_llms=["# Our News",""," > Our News is an international news website for readers in the USA, Canada and the UK, with a lead focus on artificial intelligence, plus trending world, business and sports stories explained clearly.".replace(" > ","> "),"","## Main pages","",f"- [Homepage]({BASE}/): Latest headlines, trending stories and editors' picks.",f"- [Explore]({BASE}/explore/): Every section in one place.",f"- [Latest news]({BASE}/section/latest/): Newest stories first.",f"- [AI news]({BASE}/section/ai/): Artificial intelligence coverage.",f"- [Sitemap]({BASE}/sitemap.xml): Full list of published articles.",f"- [RSS feed]({BASE}/feed.xml): Latest articles in RSS format.",f"- [News sitemap]({BASE}/news-sitemap.xml): Recent articles for news crawlers.","","## Latest articles",""]+[f"- [{a['title']}]({BASE}/news/{a['slug']}/)" for a in arts[:12]]+[""]
open(os.path.join(repo,"llms.txt"),"w").write("\n".join(_llms))
open("/tmp/ournews-paths","wb").write(b"\0".join(p.encode() for p in paths)+b"\0")
print(len(arts),"articles prerendered,",len(ns),"in news sitemap")
