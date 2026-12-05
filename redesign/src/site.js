(function(){
  var BASE=document.documentElement.dataset.base||"/";
  // Mega menus
  var tops=[].slice.call(document.querySelectorAll(".nav-top"));
  function closeAll(except){tops.forEach(function(b){if(b!==except){b.setAttribute("aria-expanded","false");document.getElementById(b.getAttribute("aria-controls")).classList.remove("open");}});}
  tops.forEach(function(b){
    var m=document.getElementById(b.getAttribute("aria-controls"));
    b.addEventListener("click",function(e){e.stopPropagation();var o=b.getAttribute("aria-expanded")==="true";closeAll(b);b.setAttribute("aria-expanded",String(!o));m.classList.toggle("open",!o);});
  });
  document.addEventListener("click",function(e){if(!e.target.closest(".nav"))closeAll();});
  // Tab out of an open menu closes it
  document.addEventListener("focusin",function(e){var li=e.target.closest(".nav > li");if(!li){closeAll();return;}var own=li.querySelector(".nav-top");tops.forEach(function(b){if(b!==own&&b.getAttribute("aria-expanded")==="true")closeAll(own);});});
  document.addEventListener("keydown",function(e){if(e.key!=="Escape")return;var open=tops.filter(function(b){return b.getAttribute("aria-expanded")==="true"})[0];closeAll();if(open)open.focus();});
  // Mobile drawer: scroll lock, focus into the drawer, Escape and toggle close it and return focus.
  var mt=document.querySelector(".menu-toggle"),drawer=document.getElementById("main-nav");
  function setDrawer(o){if(!drawer)return;drawer.classList.toggle("open",o);mt.setAttribute("aria-expanded",String(o));mt.setAttribute("aria-label",o?"Close menu":"Open menu");document.body.classList.toggle("no-scroll",o);
    if(o){var f=drawer.querySelector("button,a");if(f)f.focus();}else{closeAll();}}
  if(mt){mt.addEventListener("click",function(){setDrawer(mt.getAttribute("aria-expanded")!=="true");});
    document.addEventListener("keydown",function(e){if(e.key==="Escape"&&mt.getAttribute("aria-expanded")==="true"){setDrawer(false);mt.focus();}});
    window.addEventListener("resize",function(){if(getComputedStyle(mt).display==="none"&&drawer.classList.contains("open"))setDrawer(false);});}

  // Search dialog (R05): initial focus, focus containment, Escape, focus return, live count, empty state.
  var panel=document.querySelector(".search-panel"),input=panel&&panel.querySelector("input"),out=panel&&panel.querySelector(".search-results"),count=panel&&panel.querySelector(".search-count"),idx=null,opener=null;
  function openSearch(e){if(!panel)return;opener=e&&e.currentTarget||document.activeElement;panel.hidden=false;panel.classList.add("open");document.body.classList.add("no-scroll");input.focus();
    if(!idx){fetch(BASE+"search-index.json").then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){idx=j;run();}).catch(function(){count.textContent="Search is unavailable right now.";});}else run();}
  function closeSearch(){if(!panel||panel.hidden)return;panel.classList.remove("open");panel.hidden=true;document.body.classList.remove("no-scroll");if(opener&&opener.focus)opener.focus();}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]});}
  function run(){if(!idx)return;var q=input.value.trim().toLowerCase().slice(0,120);var terms=q.split(/\s+/).filter(Boolean);
    var res=q?idx.filter(function(p){var h=(p.t+" "+p.d+" "+p.k).toLowerCase();return terms.every(function(t){return h.indexOf(t)>-1});}).slice(0,12):idx.filter(function(p){return p.f}).slice(0,8);
    out.innerHTML=res.map(function(p){return '<li><a href="'+BASE+esc(p.u)+'"><span class="kind">'+esc(p.c)+'</span><br>'+esc(p.t)+'<small>'+esc(p.d)+'</small></a></li>'}).join("");
    count.textContent=!q?"Suggested pages":res.length?(res.length+(res.length===1?" result":" results")+" for \u201c"+input.value.trim().slice(0,120)+"\u201d"):"No pages match \u201c"+input.value.trim().slice(0,120)+"\u201d. Try a service, sector or project name.";}
  document.querySelectorAll("[data-search]").forEach(function(b){b.addEventListener("click",openSearch)});
  if(panel){panel.addEventListener("click",function(e){if(e.target===panel)closeSearch()});input.addEventListener("input",run);
    var sc=panel.querySelector("[data-search-close]");if(sc)sc.addEventListener("click",closeSearch);
    panel.addEventListener("keydown",function(e){if(e.key==="Escape"){e.stopPropagation();closeSearch();return;}
      if(e.key!=="Tab")return;var f=[].slice.call(panel.querySelectorAll("input,button,a[href]")).filter(function(x){return x.offsetParent!==null});if(!f.length)return;
      var first=f[0],last=f[f.length-1];if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}});}

  // Filters (portfolio, blog): each filter group controls only the cards in its own section; hash value is matched against the group's own keys.
  [].forEach.call(document.querySelectorAll(".filters"),function(group){
    var fb=[].slice.call(group.querySelectorAll("button[data-f]")),scope=group.closest("section")||document;
    fb.forEach(function(b){b.addEventListener("click",function(){fb.forEach(function(x){x.setAttribute("aria-pressed",String(x===b))});var f=b.dataset.f;
      scope.querySelectorAll("[data-tags]").forEach(function(c){c.hidden=!(f==="all"||c.dataset.tags.split("|").indexOf(f)>-1)});});});
    var hash="";try{hash=decodeURIComponent(location.hash.slice(1));}catch(_){}
    var hb=fb.filter(function(b){return b.dataset.f===hash})[0];if(hb)hb.click();
  });

  // Portfolio filters (P04): multi-select per group (OR within a group, AND across groups), state in the query string,
  // live result count, clear all and an empty state. Values are matched against the form's own checkboxes (allowlist).
  (function(){var form=document.querySelector("[data-pfilters]");if(!form)return;var grid=document.querySelector("[data-pf-grid]"),cards=[].slice.call(grid.children),
    count=form.querySelector(".pf-count"),empty=document.querySelector(".pf-empty"),groups=["cap","sector","tech"],boxes=[].slice.call(form.querySelectorAll("input[type=checkbox]"));
    function sel(g){return boxes.filter(function(b){return b.name===g&&b.checked}).map(function(b){return b.value});}
    function apply(push){var s={},shown=0;groups.forEach(function(g){s[g]=sel(g);});
      cards.forEach(function(c){var ok=groups.every(function(g){if(!s[g].length)return true;var have=(c.getAttribute("data-"+g)||"").split(" ");return s[g].some(function(v){return have.indexOf(v)>-1});});c.hidden=!ok;if(ok)shown++;});
      count.textContent=shown+(shown===1?" project":" projects");empty.hidden=shown>0;
      if(push){var q=new URLSearchParams();groups.forEach(function(g){if(s[g].length)q.set(g,s[g].join(","));});var qs=q.toString();history.replaceState(null,"",location.pathname+(qs?"?"+qs:"")+location.hash);}}
    var q;try{q=new URLSearchParams(location.search);}catch(_){q=new URLSearchParams();}
    groups.forEach(function(g){var vals=(q.get(g)||"").split(",");boxes.forEach(function(b){if(b.name===g&&vals.indexOf(b.value)>-1)b.checked=true;});});
    var h="";try{h=decodeURIComponent(location.hash.slice(1));}catch(_){}
    if(h&&h!=="featured"){boxes.forEach(function(b){if(b.value===h&&(b.name==="cap"||b.name==="sector"))b.checked=true;});var t=form.closest("section");if(t&&boxes.some(function(b){return b.checked}))setTimeout(function(){t.scrollIntoView();},0);}
    form.addEventListener("change",function(){apply(true);});form.addEventListener("submit",function(e){e.preventDefault();});
    form.querySelector("[data-pf-clear]").addEventListener("click",function(){boxes.forEach(function(b){b.checked=false});apply(true);boxes[0].focus();});
    apply(false);})();

  // Contact form preselection (R04): ?type= is matched against the form's own radio values (explicit allowlist), never used in a selector.
  (function(){var form=document.querySelector("form[data-enquiry][data-prefill]");if(!form)return;var q;try{q=new URLSearchParams(location.search);}catch(_){return;}
    var t=q.get("type"),m=q.get("msg");
    if(t){[].forEach.call(form.querySelectorAll("input[name=type][data-k]"),function(r){if(r.dataset.k===t)r.checked=true;});}
    if(m){var a=form.querySelector("textarea[name=message]");if(a&&!a.value)a.value=m.slice(0,1000);}})();

  // Product showcase tabs
  // Scoped per tablist (R04): several tab sets on one page never affect each other.
  [].forEach.call(document.querySelectorAll(".show-tabs [role=tablist], [data-tabs] [role=tablist]"),function(list){
  var tabs=[].slice.call(list.querySelectorAll("[role=tab]"));
  tabs.forEach(function(t){t.addEventListener("click",function(){tabs.forEach(function(x){var on=x===t;x.setAttribute("aria-selected",String(on));x.tabIndex=on?0:-1;document.getElementById(x.getAttribute("aria-controls")).hidden=!on;});});
    t.addEventListener("keydown",function(e){var i=tabs.indexOf(t);if(e.key==="ArrowDown"||e.key==="ArrowRight"){e.preventDefault();var n=tabs[(i+1)%tabs.length];n.focus();n.click();}if(e.key==="ArrowUp"||e.key==="ArrowLeft"){e.preventDefault();var p=tabs[(i-1+tabs.length)%tabs.length];p.focus();p.click();}if(e.key==="Home"||e.key==="End"){e.preventDefault();var h=tabs[e.key==="Home"?0:tabs.length-1];h.focus();h.click();}});});});

  // Enquiry forms -> OrionGIS contact endpoint
  document.querySelectorAll("form[data-enquiry]").forEach(function(form){
    var status=form.querySelector(".form-status");
    form.addEventListener("submit",function(e){e.preventDefault();var ok=true;
      form.querySelectorAll("[required]").forEach(function(f){var w=f.closest(".field");var bad=!f.value.trim()||(f.type==="email"&&!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.value));if(w)w.classList.toggle("invalid",bad);if(bad)ok=false;});
      if(!ok){status.className="form-status bad";status.textContent="Please complete the highlighted fields.";var fi=form.querySelector(".invalid input,.invalid textarea");if(fi)fi.focus();return;}
      if(form.querySelector(".hp input").value){return;}
      if(form.dataset.busy==="1")return;form.dataset.busy="1";   // duplicate-submit guard
      if(!form.dataset.ref)form.dataset.ref="OT-"+Date.now().toString(36).toUpperCase()+"-"+Math.random().toString(36).slice(2,6).toUpperCase();
      var d=new FormData(form),type=(d.get("type")||form.dataset.enquiry);
      var lines=["["+type+"] via Orion TerraMetrics corporate site ("+location.pathname+")","Reference: "+form.dataset.ref];
      ["role","sector","country","timeline","budget","link"].forEach(function(k){if(d.get(k))lines.push(k[0].toUpperCase()+k.slice(1)+": "+d.get(k))});
      lines.push("",d.get("message"));
      var btn=form.querySelector("button[type=submit]");btn.disabled=true;btn.setAttribute("aria-busy","true");btn.textContent="Sending…";status.className="form-status";status.textContent="";
      fetch(form.dataset.endpoint,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({name:d.get("name"),email:d.get("email"),organization:d.get("organization")||"",message:lines.join("\n")})})
        .then(function(r){if(!r.ok)throw 0;status.className="form-status ok";status.textContent="Thank you. Your enquiry has been sent to our team. Your reference is "+form.dataset.ref+".";form.reset();delete form.dataset.ref;})
        .catch(function(){status.className="form-status bad";status.textContent="We could not send that just now and nothing was submitted. Your details are still in the form: please try again, or email info@orionterrametrics.co.ke or call +254 799 882 124.";})
        .finally(function(){form.dataset.busy="";btn.disabled=false;btn.removeAttribute("aria-busy");btn.textContent=btn.dataset.label;});
    });
  });
})();
(function(){
  // Sector index: swap the large image on hover/focus
  var fig=document.querySelector(".sectors-img"),im=fig&&fig.querySelector("img");
  if(im){[].forEach.call(document.querySelectorAll(".sectors-lists a[data-img]"),function(a){
    var pre=new Image();pre.src=a.dataset.img;
    function show(){if(im.getAttribute("src")===a.dataset.img)return;fig.classList.add("fade");setTimeout(function(){im.src=a.dataset.img;fig.classList.remove("fade");},160);}
    a.addEventListener("mouseenter",show);a.addEventListener("focus",show);});}
  // Project rails (R04): each pair of arrows scrolls only the rail in its own section.
  var reduce=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;
  // Arrows are hidden when the rail does not overflow, and aria-disabled (still focusable) at either end.
  [].forEach.call(document.querySelectorAll("[data-scroll]"),function(b){var sec=b.closest("section"),rail=sec&&sec.querySelector(".rail");
    b.addEventListener("click",function(){if(!rail||b.getAttribute("aria-disabled")==="true")return;var w=rail.querySelector("li");rail.scrollBy({left:(+b.dataset.scroll)*((w?w.offsetWidth:400)+22)*2,behavior:reduce?"auto":"smooth"});});});
  [].forEach.call(document.querySelectorAll(".rail"),function(rail){var sec=rail.closest("section"),bs=sec?[].slice.call(sec.querySelectorAll("[data-scroll]")):[];if(!bs.length)return;
    function upd(){var max=rail.scrollWidth-rail.clientWidth,fits=max<=1;bs.forEach(function(b){b.hidden=fits;var end=+b.dataset.scroll<0?rail.scrollLeft<=1:rail.scrollLeft>=max-1;b.setAttribute("aria-disabled",String(!fits&&end));});}
    rail.addEventListener("scroll",upd,{passive:true});window.addEventListener("resize",upd);window.addEventListener("load",upd);if(window.ResizeObserver)new ResizeObserver(upd).observe(rail);upd();});
  // Arrow keys on a focused rail move one card (engines differ on keyboard scrolling with mandatory snap).
  [].forEach.call(document.querySelectorAll(".rail"),function(rail){rail.addEventListener("keydown",function(e){if(e.target!==rail||(e.key!=="ArrowRight"&&e.key!=="ArrowLeft"))return;e.preventDefault();var w=rail.querySelector("li");rail.scrollBy({left:(e.key==="ArrowRight"?1:-1)*((w?w.offsetWidth:300)+22),behavior:reduce?"auto":"smooth"});});});
})();
(function(){
  // "Talk to us" launcher
  var lb=document.querySelector(".launch-btn"),lp=document.getElementById("launch-panel");
  if(lb){lb.addEventListener("click",function(e){e.stopPropagation();var o=lp.hidden;lp.hidden=!o;lb.setAttribute("aria-expanded",String(o));});
    document.addEventListener("click",function(e){if(!e.target.closest(".launch")){lp.hidden=true;lb.setAttribute("aria-expanded","false");}});
    document.addEventListener("keydown",function(e){if(e.key==="Escape"){lp.hidden=true;lb.setAttribute("aria-expanded","false");}});}

  // Solution finder (R09: keyword routing in the browser, not AI): routes a plain-language need to the right sector, capabilities, proof and a human handoff.
  var box=document.querySelector("[data-ask]");if(!box)return;
  var kb=JSON.parse(document.getElementById("ask-kb").textContent),form=box.querySelector("form"),q=box.querySelector("input"),out=box.querySelector(".ask-out");
  var SYN={"Banking":"bank branch atm agent loan lend lending credit collateral mortgage microfinance fintech sacco unbanked","Insurance":"insur claim claims exposure premium underwrit parametric reinsur catastrophe","Retail":"store stores shop shops outlet outlets catchment footfall retail fmcg distributor supermarket franchise sales territory","Real estate":"property properties real estate developer development plot plots valuation housing apartment land buy","Telecoms":"tower towers fibre fiber coverage network telecom mobile operator 5g site acquisition","Mining":"mine mining quarry stockpile pit tailings concession oil gas mineral","Transport":"route routes routing depot warehouse fleet delivery deliveries logistics last-mile address truck trucks transport","Agriculture":"farm farms farmer crop crops drought yield tea coffee irrigation agri harvest livestock traceab deforestation","Health":"health clinic clinics hospital hospitals facility facilities disease malaria patients maternal","Government":"county counties ministry government public citizen registry parcel parcels cadastr planning permit","Energy":"water pipe pipes power utility utilities electricity grid meter leakage non-revenue transmission","Infrastructure":"road roads bridge bridges construction contractor engineering corridor dam railway","Environment":"forest forests climate carbon flood floods wetland conservation environment biodiversity emissions","Education":"school schools university universities research students enrolment","International development":"ngo donor donors beneficiar humanitarian refugee programme vulnerab aid"};
  var SSYN={"Survey":"survey surveys measure boundary topographic lidar drone uav setting-out volume volumes","Location analytics":"where site sites select selection location analysis best open next suitab catchment risk","Earth observation":"satellite imagery monitor monitoring change drought stress crop vegetation flood from space","Digital operations":"dashboard dashboards report reporting forms paper spreadsheet field team live operations","Enterprise data":"registry registries portal platform database single source data hub catalogue","Strategy":"strategy plan advise advice procurement roadmap where to start"};
  function words(t){return t.toLowerCase().replace(/[^a-z0-9\s-]/g," ").split(/\s+/).filter(function(w){return w.length>2});}
  function score(list,syn,ws){return list.map(function(x){var s=0;for(var key in syn){if(x.n.indexOf(key)===0||x.n.indexOf(key)>-1){syn[key].split(" ").forEach(function(sw){ws.forEach(function(w){if(w.indexOf(sw)===0||sw.indexOf(w)===0&&w.length>4)s+=3;});});}}
    ws.forEach(function(w){if(w.length>3&&x.k.indexOf(w)>-1)s+=1;});return {x:x,s:s};}).sort(function(a,b){return b.s-a.s});}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]});}
  function answer(text){
    var ws=words(text);if(!ws.length)return;
    var sec=score(kb.sectors,SYN,ws),sol=score(kb.solutions,SSYN,ws),s0=sec[0].s>2?sec[0].x:null,sols=sol.filter(function(r){return r.s>1}).slice(0,2).map(function(r){return r.x});
    if(!sols.length)sols=[kb.solutions[1],kb.solutions[3]];
    var pr=kb.projects.map(function(p){var s=0;ws.forEach(function(w){if(w.length>3&&p.k.indexOf(w)>-1)s++;});if(s0&&p.k.indexOf(s0.n.split(" ")[0].toLowerCase())>-1)s+=1;return{p:p,s:s}}).sort(function(a,b){return b.s-a.s})[0];
    var msg=encodeURIComponent(text),h='<p class="ask-q">“'+esc(text)+'”</p><div class="ask-a">';
    h+=s0?'<p>This is '+(/^[aeiou]/i.test(s0.n)?'an':'a')+' <a href="'+s0.u+'">'+esc(s0.n.toLowerCase())+'</a> decision, and one we can help with. ':'<p>We can help with that. ';
    h+='We would typically combine '+sols.map(function(s){return'<a href="'+s.u+'">'+esc(s.n.toLowerCase())+'</a>'}).join(' and ')+', then put the answer on a live map your team can question in plain words.</p>';
    if(pr&&pr.s>1)h+='<a class="ask-proof" href="'+pr.p.u+'"><span>Related work</span><b>'+esc(pr.p.n)+'</b><em>'+esc(pr.p.m)+'</em></a>';
    h+='<div class="ask-act"><a class="btn btn-primary btn-sm" href="'+kb.contact+'?type=project&msg='+msg+'">Send this to a specialist</a><a class="btn btn-ghost btn-sm" href="https://wa.me/'+kb.wa+'?text='+encodeURIComponent("Hello Orion TerraMetrics. "+text)+'" target="_blank" rel="noopener">Continue on WhatsApp</a><a class="btn btn-ghost btn-sm" href="tel:+'+kb.wa+'">Call us</a></div>';
    h+='<p class="ask-note">Suggestions are matched from keywords on this site. A specialist will confirm the right approach.</p></div>';
    out.innerHTML=h;out.hidden=false;
  }
  form.addEventListener("submit",function(e){e.preventDefault();answer(q.value.trim());});
  [].forEach.call(box.querySelectorAll(".ask-chips button"),function(b){b.addEventListener("click",function(){q.value=b.textContent;answer(b.textContent);});});
})();
