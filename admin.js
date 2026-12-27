"use strict";
/* Our News admin views — loaded only on /admin/ (27 Dec 2026 SEO weight fix). */
function viewAdmin(){
  var tabs = [["dashboard","Dashboard"],["reports","Reports"],["articles","Manage Articles"],["editor","Add / Edit Article"],["categories","Categories & Tags"],["authors","Authors"],["seo","SEO & Metadata"],["history","Publishing History"]];
  var side = '<div class="admin-side"><div class="brandline"><img src="' + LOGO_URL + '" alt="" width="38" height="38" decoding="async"><b>Our News<br><span style="font-weight:600;font-size:.75rem;color:#9db0d4">Admin Panel</span></b></div><nav>' +
    tabs.map(function(t){ return '<button type="button" data-tab="' + t[0] + '" class="' + (adminTab===t[0] ? "active" : "") + '">' + navIcon(t[0]) + '<span>' + t[1] + '</span></button>'; }).join("") +
    '<button type="button" data-tab="__site">' + navIcon("external") + '<span>View Website</span></button></nav>' +
    '<p class="mini" style="color:#7e93bd;margin-top:16px">Newsroom workspace. Changes you make here update the site immediately for this session.</p></div>';
  var main = "";
  if(adminTab==="dashboard"){
    var pub = published().length, drafts = ARTICLES.filter(function(a){ return a.statusPub==="draft"; }).length;
    var rev = ARTICLES.filter(function(a){ return a.statusPub==="review"; }).length;
    var aiCount = ARTICLES.filter(function(a){ return a.cat==="ai"; }).length;
    main = '<h1>Dashboard</h1><div class="sub">Welcome back, Admin \u2014 here is the state of the newsroom today, ' + todayLong() + '.</div>' +
    '<div class="statgrid"><div class="stat"><div class="n">' + ARTICLES.length + '</div><div class="l">Total Articles</div></div>' +
    '<div class="stat"><div class="n">' + pub + '</div><div class="l">Published</div></div>' +
    '<div class="stat"><div class="n">' + aiCount + '</div><div class="l">AI Stories (lead desk)</div></div>' +
    '<div class="stat"><div class="n">' + CATEGORIES.length + '</div><div class="l">Sections</div></div></div>' +
    '<div class="grid c2"><div class="panel"><h3>Needs attention</h3>' +
      (drafts + rev === 0 ? '<p class="mini">No drafts or stories waiting in review. The desk is clear.</p>' :
        '<p>' + drafts + ' draft(s), ' + rev + ' in review.</p><p><button class="btn small" data-goto="articles" type="button">Review articles</button></p>') +
      '<h3 style="margin-top:16px">Quick actions</h3><p style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn small red" data-goto="editor" type="button">+ Add New Article</button><button class="btn small" data-goto="categories" type="button">Manage Categories</button><button class="btn small ghost" data-goto="seo" type="button">SEO Overview</button></p></div>' +
    '<div class="panel"><h3>Recent publishing activity</h3>' + historyLog.slice(0,5).map(function(h){ return '<div class="row-item" style="display:block"><div class="mini">' + esc(h.when) + '</div><div>' + esc(h.what) + '</div></div>'; }).join("") + '</div></div>' +
    '<div class="panel" style="margin-top:18px"><h3>Visitors — at a glance</h3><p class="mini" style="line-height:1.6">Live visitor totals from the site_visits table are in Reports — total pageviews, distinct sessions, today and the last 7 days, plus the pages readers open most.</p><p><button class="btn small" data-goto="reports" type="button">Open Reports</button></p></div>';
  }
  if(adminTab==="reports"){
    main = '<h1>Reports — Visitors</h1><div class="sub">Who is actually coming to Our News: real pageviews recorded by the site beacon into Supabase (table site_visits). If nobody has visited, the totals honestly read zero — nothing here is estimated.</div>' +
    '<p style="display:flex;gap:8px;flex-wrap:wrap;align-items:center"><button class="btn small" id="repRefresh" type="button">Refresh visitor data</button><span class="mini" id="repStatus">Loading visitor data…</span></p>' +
    '<div class="statgrid">' +
    '<div class="stat"><div class="n" id="repTotal">…</div><div class="l">Total Pageviews</div></div>' +
    '<div class="stat"><div class="n" id="repSessions">…</div><div class="l">Visitors (Sessions)</div></div>' +
    '<div class="stat"><div class="n" id="repToday">…</div><div class="l">Views Today</div></div>' +
     '<div class="stat"><div class="n" id="repWeek">…</div><div class="l">Views — Last 7 Days</div></div>' +
    '<div class="stat"><div class="n" id="repAvgPage">…</div><div class="l">Avg Time / Page</div></div>' +
    '<div class="stat"><div class="n" id="repAvgSession">…</div><div class="l">Avg Session Duration</div></div>' +
    '<div class="stat"><div class="n" id="repPagesSession">…</div><div class="l">Pages / Session</div></div></div>' +
    '<div class="grid c2"><div class="panel"><h3>Top Pages</h3><p class="mini" style="margin-bottom:8px">The pages readers open most, from recorded pageviews.</p><div style="overflow-x:auto"><table class="tbl"><thead><tr><th>#</th><th>Page</th><th>Views</th><th>Avg Time</th><th>Share</th></tr></thead><tbody id="repTopPages"><tr><td colspan="5" class="mini">Loading…</td></tr></tbody></table></div></div>' +
    '<div class="panel"><h3>Where Readers Come From</h3><p class="mini" style="margin-bottom:8px">Top referrers recorded with each visit. “Direct” means the reader typed the address, used a bookmark, or the source did not pass a referrer.</p><div id="repReferrers"><p class="mini">Loading…</p></div>' +
    '<h3 style="margin-top:18px">Google Analytics &amp; Impressions</h3><p class="mini" style="line-height:1.65">Status: <strong>GA4 connected</strong> — the standard Google tag (gtag.js) with Measurement ID <strong>G-3JPBH7CYBG</strong> for ournews.pages.dev is installed in the page head, and in-site navigation is forwarded to GA4 as page views alongside the beacon above. GA4 reports users, sessions and engagement in the Google Analytics console (data starts accumulating from installation; the Realtime report confirms it first). The totals in this Reports tab are the separate first-party site_visits count, so the two systems can be cross-checked. <strong>Impressions</strong> (how often Our News appears in Google results) are a Google Search Console figure, not a GA4 one: they appear in Search Console, Performance, for the verified ournews.pages.dev property.</p></div></div>' +
    '<div class="panel" style="margin-top:18px"><h3>Most Recent Visits</h3><p class="mini" style="margin-bottom:8px">Newest recorded pageviews first — time, page, where the reader came from, and their browser.</p><div style="overflow-x:auto"><table class="tbl"><thead><tr><th>Time</th><th>Page</th><th>Referrer</th><th>Browser / Device</th></tr></thead><tbody id="repRecent"><tr><td colspan="4" class="mini">Loading…</td></tr></tbody></table></div></div>' +
    '<div class="notice" style="margin-top:18px">How counting works: every page load and every in-site navigation records one pageview with a per-tab session id (sessionStorage only — no account, no name, no email). “Visitors (Sessions)” counts distinct session ids, so one person reading three stories counts as 1 visitor and 3 pageviews. Time on page is measured by a 30-second heartbeat while the tab is visible (added 22 December 2026), so average time fills in from then; older visits have no dwell data. Visits before the beacon was restored on 9 December 2026 were not recorded and cannot be recovered.</div>';
  }
  if(adminTab==="articles"){
    main = '<h1>Manage Articles</h1><div class="sub">Publish, unpublish, feature, send for review or delete. Published stories appear on the site immediately.</div>' +
    '<p><button class="btn red small" data-goto="editor" type="button">+ Add New Article</button></p>' +
    '<div style="overflow-x:auto"><table class="tbl"><thead><tr><th>Headline</th><th>Section</th><th>Author</th><th>Date</th><th>Status</th><th>Homepage</th><th>Actions</th></tr></thead><tbody>' +
    ARTICLES.map(function(a){
      return '<tr><td><strong>' + a.title.replace(/<[^>]+>/g,"").slice(0,70) + '\u2026</strong></td><td>' + esc(catName(a.cat)) + '</td><td>' + esc(a.author) + '</td><td>' + esc(a.date) + '</td><td>' + statusPill(a) + '</td>' +
      '<td>' + (a.featured ? '\u2605 Featured' : '\u2014') + '</td>' +
      '<td><div class="admin-actions"><button class="btn small ghost" data-act="edit" data-id="' + a.id + '" type="button">Edit</button>' +
      (a.statusPub==="draft" || a.statusPub==="review" ? '<button class="btn small" data-act="publish" data-id="' + a.id + '" type="button">Publish</button>' : '<button class="btn small ghost" data-act="unpublish" data-id="' + a.id + '" type="button">Unpublish</button>') +
      '<button class="btn small ghost" data-act="feature" data-id="' + a.id + '" type="button">' + (a.featured ? "Unfeature" : "Feature") + '</button>' +
      '<button class="btn small ghost" data-act="del" data-id="' + a.id + '" type="button">Delete</button></div></td></tr>';
    }).join("") + '</tbody></table></div>';
  }
  if(adminTab==="editor"){
    var a = editingId ? byId(editingId) : null;
    main = '<h1>' + (a ? "Edit Article" : "Add New Article") + '</h1><div class="sub">Write in professional English, attribute sources, and set SEO fields before publishing.</div>' +
    '<form id="editorForm"><div class="grid c2"><div>' +
    '<div class="field"><label for="efTitle">Headline</label><input type="text" id="efTitle" required value="' + (a ? esc(a.title.replace(/<[^>]+>/g,"")) : "") + '"></div>' +
    '<div class="field"><label for="efExcerpt">Standfirst / summary</label><textarea id="efExcerpt" required>' + (a ? esc(a.excerpt) : "") + '</textarea></div>' +
    '<div class="field"><label for="efBody">Article body (one paragraph per line)</label><textarea id="efBody" style="min-height:180px" required>' + (a ? esc(a.body.join("\n\n")) : "") + '</textarea></div>' +
    '<div class="field"><label for="efKeys">Key points (one per line)</label><textarea id="efKeys">' + (a ? esc(a.keypoints.join("\n")) : "") + '</textarea></div>' +
    '</div><div>' +
    '<div class="field"><label for="efCat">Section</label><select id="efCat">' + CATEGORIES.filter(function(c){ return c.slug!=="trending" && c.slug!=="latest"; }).map(function(c){ return '<option value="' + c.slug + '"' + (a && a.cat===c.slug ? " selected" : "") + '>' + esc(c.name) + '</option>'; }).join("") + '</select></div>' +
    '<div class="field"><label for="efAuthor">Author</label><select id="efAuthor">' + AUTHORS.map(function(x){ return '<option' + (a && a.author===x.name ? " selected" : "") + '>' + esc(x.name) + '</option>'; }).join("") + '</select></div>' +
    '<div class="field"><label for="efPlace">Dateline place (e.g. LONDON)</label><input type="text" id="efPlace" value="' + (a ? esc(a.place) : "LONDON") + '"></div>' +
    '<div class="field"><label for="efImg">Featured image URL</label><input type="text" id="efImg" placeholder="https://\u2026 paste a hosted image link" value="' + (a ? esc(a.img) : "") + '">' +
    '<select id="efImgPreset" style="margin-top:8px" aria-label="Pick a newsroom photo"><option value="">\u2014 or pick a newsroom photo \u2014</option>' + [[IMG_AI,"AI data centre"],[IMG_WESTMINSTER,"Westminster, London"],[IMG_CAPITOL,"US Capitol"],[IMG_WHITEHOUSE,"White House"],[IMG_OTTAWA,"Ottawa, Parliament Hill"],[IMG_TORONTO,"Toronto"],[IMG_NYC,"New York City"],[IMG_LONDON,"City of London"],[IMG_STADIUM,"Football stadium"],[IMG_HEALTH,"Doctor & patient"],[IMG_CLASSROOM,"Classroom"],[IMG_PAKISTAN,"Faisal Mosque, Islamabad"],[IMG_CONCERT,"Concert stage"]].map(function(o){ return '<option value="' + o[0] + '"' + (a && a.img===o[0] ? " selected" : "") + '>' + o[1] + '</option>'; }).join("") + '</select>' +
    '<p class="mini" style="margin-top:6px">Images load by link only \u2014 paste any hosted photo URL, or pick a newsroom photo. Leave empty to use the section\u2019s photo.</p></div>' +
    '<div class="field"><label for="efAlt">Image alt text (image SEO)</label><input type="text" id="efAlt" value="' + (a ? esc(a.imgAlt) : "") + '"></div>' +
    '<div class="field"><label for="efTags">Tags (comma separated)</label><input type="text" id="efTags" value="' + (a ? esc(a.tags.join(", ")) : "") + '"></div>' +
    '<div class="field"><label for="efSrcName">Source name</label><input type="text" id="efSrcName" value="' + (a ? esc(a.sources[0].name) : "") + '"></div>' +
    '<div class="field"><label for="efSrcUrl">Source URL</label><input type="text" id="efSrcUrl" value="' + (a ? esc(a.sources[0].url) : "") + '"></div>' +
    '<div class="field"><label for="efStatus">Status</label><select id="efStatus"><option value="published"' + (a && !a.statusPub ? " selected" : "") + '>Published</option><option value="draft"' + (a && a.statusPub==="draft" ? " selected" : "") + '>Draft</option><option value="review"' + (a && a.statusPub==="review" ? " selected" : "") + '>In Review (needs approval)</option><option value="scheduled"' + (a && a.statusPub==="scheduled" ? " selected" : "") + '>Scheduled</option></select></div>' +
    '<div class="field"><label><input type="checkbox" id="efFeatured"' + (a && a.featured ? " checked" : "") + '> Feature on homepage</label></div>' +
    '<div class="field"><label for="efSeoTitle">SEO title</label><input type="text" id="efSeoTitle" value="' + (a ? esc(a.title.replace(/<[^>]+>/g,"")) : "") + '"></div>' +
    '<div class="field"><label for="efSeoDesc">Meta description</label><textarea id="efSeoDesc" style="min-height:70px">' + (a ? esc(a.excerpt) : "") + '</textarea></div>' +
    '<p style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn red" type="submit">' + (a ? "Save Changes" : "Publish Article") + '</button>' + (a ? '<button class="btn ghost" type="button" id="efCancel">Cancel edit</button>' : '') + '</p>' +
    '</div></div></form>';
  }
  if(adminTab==="categories"){
    main = '<h1>Categories &amp; Tags</h1><div class="sub">Sections structure the whole site. Hide a section to remove it from the navigation, the homepage and All Sections \u2014 the same visibility the backend is_visible setting controls. Sections with no published stories stay off the public site automatically. Story counts update live.</div>' +
    '<div class="grid c3">' + CATEGORIES.map(function(c){ var n = c.slug==="latest" ? published().length : catArticles(c.slug).length; var vis = catVisible(c.slug); return '<div class="panel"><h3>' + esc(c.name) + '</h3><p class="mini">/' + c.slug + ' \u00b7 ' + n + ' stories \u00b7 ' + (vis ? (n ? 'Visible on site' : 'Visible, but empty \u2014 not shown until a story is published') : 'Hidden from site') + '</p><p style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn small ghost" href="/section/' + c.slug + '">View section</a><button class="btn small' + (vis ? ' ghost' : '') + '" data-vis="' + c.slug + '" type="button">' + (vis ? 'Hide section' : 'Show section') + '</button></p></div>'; }).join("") + '</div>' +
    '<div class="panel" style="margin-top:18px"><h3>Most used tags</h3><div class="tagrow">' + allTags().slice(0,24).map(function(t){ return '<a href="/search?q=' + encodeURIComponent(t) + '">' + esc(t) + '</a>'; }).join("") + '</div></div>';
  }
  if(adminTab==="authors"){
    main = '<h1>Authors</h1><div class="sub">The Our News newsroom. Bylines and roles appear on every story.</div><div class="grid c3">' +
    AUTHORS.map(function(x){ var n = ARTICLES.filter(function(a){ return a.author===x.name; }).length; return '<div class="panel"><h3>' + esc(x.name) + '</h3><p class="mini">' + esc(x.role) + '</p><p>' + n + (n===1 ? ' story' : ' stories') + ' filed</p></div>'; }).join("") + '</div>';
  }
  if(adminTab==="seo"){
    main = '<h1>SEO &amp; Metadata</h1><div class="sub">Technical SEO built into every page of Our News.</div><div class="grid c2">' +
    '<div class="panel"><h3>Structured data</h3><ul style="line-height:1.8;color:var(--ink-2)"><li>NewsMediaOrganization schema (site-wide)</li><li>WebSite schema with SearchAction</li><li>NewsArticle schema on every story: headline, author, datePublished, dateModified, image, section, keywords</li><li>Breadcrumb trail on article and section pages</li></ul></div>' +
    '<div class="panel"><h3>Technical checklist</h3><ul style="line-height:1.8;color:var(--ink-2)"><li>Unique title &amp; meta description per view</li><li>Open Graph &amp; X card tags</li><li>Image alt text on every photograph</li><li>Mobile-first responsive layout, no horizontal scrolling</li><li><a href="/sitemap/" style="text-decoration:underline">HTML sitemap</a> listing every section and story</li><li>Robots: index, follow with large image previews</li></ul><p class="mini">Note: structured data prepares the site for Google News eligibility; inclusion is Google\u2019s decision and is never guaranteed.</p></div></div>' +
    '<div class="panel" style="margin-top:18px"><h3>Per-story SEO</h3><p class="mini">Edit any story to review its SEO title, meta description, tags and image alt text.</p><p><button class="btn small" data-goto="articles" type="button">Open Manage Articles</button></p></div>';
  }
  if(adminTab==="history"){
    main = '<h1>Publishing History</h1><div class="sub">Recent newsroom activity, newest first.</div><div class="panel">' +
    historyLog.map(function(h){ return '<div class="row-item" style="display:block"><div class="mini">' + esc(h.when) + '</div><div>' + esc(h.what) + '</div></div>'; }).join("") + '</div>';
  }
  return '<div class="admin-shell">' + side + '<div class="admin-main">' + main + '</div></div>';
}
function allTags(){
  var seen = {}, out = [];
  ARTICLES.forEach(function(a){ a.tags.forEach(function(t){ if(!seen[t]){ seen[t]=1; out.push(t); } }); });
  return out;
}
function bindAdmin(){
  var repBtn = document.getElementById("repRefresh");
  if(repBtn) repBtn.addEventListener("click", function(){ loadVisitorReports(); });
  if(adminTab === "reports") loadVisitorReports();
  document.querySelectorAll("[data-tab]").forEach(function(b){
    b.addEventListener("click", function(){
      if(b.getAttribute("data-tab")==="__site"){ navigateTo("/"); return; }
      adminTab = b.getAttribute("data-tab"); render();
    });
  });
  document.querySelectorAll("[data-goto]").forEach(function(b){
    b.addEventListener("click", function(){ adminTab = b.getAttribute("data-goto"); render(); });
  });
  document.querySelectorAll("[data-vis]").forEach(function(b){
    b.addEventListener("click", function(){
      var slug = b.getAttribute("data-vis");
      CAT_VIS_LOCAL[slug] = !catVisible(slug);
      if(refreshChrome) refreshChrome();
      log((CAT_VIS_LOCAL[slug] ? "Showed" : "Hid") + " the \u201c" + catName(slug) + "\u201d section on the site");
      toast(catVisible(slug) ? "Section is now visible on the site." : "Section hidden from the site.");
      render();
    });
  });
  document.querySelectorAll("[data-act]").forEach(function(b){
    b.addEventListener("click", function(){
      var a = byId(b.getAttribute("data-id")), act = b.getAttribute("data-act");
      if(!a) return;
      if(act==="edit"){ editingId = a.id; adminTab = "editor"; }
      if(act==="publish"){ a.statusPub = undefined; log("Published \u201c" + plain(a.title).slice(0,60) + "\u201d"); toast("Story published."); }
      if(act==="unpublish"){ a.statusPub = "draft"; log("Unpublished \u201c" + plain(a.title).slice(0,60) + "\u201d (moved to drafts)"); toast("Story moved to drafts."); }
      if(act==="feature"){ a.featured = !a.featured; log((a.featured ? "Featured " : "Unfeatured ") + "\u201c" + plain(a.title).slice(0,60) + "\u201d"); toast(a.featured ? "Story featured on the homepage." : "Story removed from featured."); }
      if(act==="del"){ ARTICLES.splice(ARTICLES.indexOf(a),1); log("Deleted \u201c" + plain(a.title).slice(0,60) + "\u201d"); toast("Story deleted."); }
      render();
    });
  });
  var ef = document.getElementById("editorForm");
  if(ef){
    var preset = document.getElementById("efImgPreset");
    if(preset) preset.addEventListener("change", function(){ if(preset.value) document.getElementById("efImg").value = preset.value; });
    var cancel = document.getElementById("efCancel");
    if(cancel) cancel.addEventListener("click", function(){ editingId = null; adminTab = "articles"; render(); });
    ef.addEventListener("submit", function(e){
      e.preventDefault();
      var title = document.getElementById("efTitle").value.trim();
      if(!title) return;
      var status = document.getElementById("efStatus").value;
      var data = {
        title: title,
        excerpt: document.getElementById("efExcerpt").value.trim(),
        body: document.getElementById("efBody").value.split(/\n\s*\n/).map(function(s){ return s.trim(); }).filter(Boolean),
        keypoints: document.getElementById("efKeys").value.split(/\n/).map(function(s){ return s.trim(); }).filter(Boolean),
        cat: document.getElementById("efCat").value,
        author: document.getElementById("efAuthor").value,
        place: document.getElementById("efPlace").value.trim().toUpperCase() || "LONDON",
        img: document.getElementById("efImg").value.trim() || SB_CAT_IMG[document.getElementById("efCat").value] || IMG_NYC,
        imgAlt: document.getElementById("efAlt").value.trim() || title,
        imgCaption: "",
        tags: document.getElementById("efTags").value.split(",").map(function(s){ return s.trim(); }).filter(Boolean),
        featured: document.getElementById("efFeatured").checked,
        statusPub: status === "published" ? undefined : status
      };
      var srcName = document.getElementById("efSrcName").value.trim(), srcUrl = document.getElementById("efSrcUrl").value.trim();
      data.sources = srcName && srcUrl ? [{name: srcName, url: srcUrl}] : [{name:"Our News reporting", url:"/editorial"}];
      if(editingId){
        var a = byId(editingId);
        for(var k in data) a[k] = data[k];
        a.updated = todayLong();
        log("Edited \u201c" + title.slice(0,60) + "\u201d");
        toast("Changes saved.");
        editingId = null;
      } else {
        data.id = "story-" + Date.now();
        data.date = todayISO(); data.dateLabel = todayLong(); data.updated = todayLong(); data.pubAt = new Date().toISOString();
        data.status = "Confirmed"; data.trend = 50; data.also = [];
        if(!data.keypoints.length) data.keypoints = [data.excerpt.slice(0,120)];
        ARTICLES.unshift(data);
        log((status === "published" ? "Published new story \u201c" : "Saved " + status + " \u201c") + title.slice(0,60) + "\u201d");
        toast(status === "published" ? "Story published \u2014 it is live on the site." : "Saved as " + status + ".");
      }
      adminTab = "articles"; render();
    });
  }
}
function statusPill(a){
  if(!a || !a.statusPub) return '<span class="pill pub">Published</span>';
  if(a.statusPub==="draft") return '<span class="pill draft">Draft</span>';
  if(a.statusPub==="review") return '<span class="pill rev">In Review</span>';
  if(a.statusPub==="scheduled") return '<span class="pill sched">Scheduled</span>';
  return '<span class="pill pub">Published</span>';
}
