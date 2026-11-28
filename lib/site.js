/* shared nav and links for every page */
(()=>{
const me=document.currentScript&&document.currentScript.src||'';
const base=me.replace(/lib\/site\.js.*$/,'');
const L=[['Reports','reports/arsenal-winger/'],['Dossiers','dossiers/'],['Build Your Own','build/'],['Tactics Board','tactics/'],['Your Assets','your-assets/'],['Method','method/'],['About','about/']];
/* one small icon per page: in the nav and as the tab icon */
const IC={'':['#0b3a47','<circle cx="12" cy="12" r="9"/><path d="M12 7.5l3.6 2.6-1.4 4.3H9.8l-1.4-4.3z"/><path d="M12 3v4.5M20.6 9.2l-5 .9M17.3 19.3l-3.1-4.9M6.7 19.3l3.1-4.9M3.4 9.2l5 .9"/>'],
 'reports/arsenal-winger/':['#0b3a47','<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/>'],
 'dossiers/':['#1f4b37','<rect x="5" y="3" width="14" height="18" rx="2"/><circle cx="12" cy="10" r="3"/><path d="M8 18c.8-2.2 2.2-3.2 4-3.2s3.2 1 4 3.2"/>'],
 'build/':['#2b2927','<path d="M4 6h16M4 12h16M4 18h16"/><circle cx="9" cy="6" r="2.2" fill="currentColor"/><circle cx="15" cy="12" r="2.2" fill="currentColor"/><circle cx="8" cy="18" r="2.2" fill="currentColor"/>'],
 'tactics/':['#1b2747','<rect x="3" y="5" width="18" height="14" rx="1.5"/><path d="M12 5v14M6 9.5l2.5 2.5M8.5 9.5L6 12M14.5 16c1.2-2.6 2.6-3.8 4-4.3"/>'],
 'your-assets/':['#3a2820','<path d="M4 18l5-5 4 3 7-8"/><path d="M15 8h5v5"/>'],
 'method/':['#0b3a47','<circle cx="5" cy="12" r="2.2"/><circle cx="12" cy="12" r="2.2"/><circle cx="19" cy="12" r="2.2"/><path d="M7.2 12h2.6M14.2 12h2.6"/>'],
 'about/':['#1f4b37','<rect x="5" y="3" width="13" height="18" rx="1.5"/><path d="M9 3v18M12 8h3M12 12h3"/>']};
const ico=(k,sz)=>`<svg class="nic" viewBox="0 0 24 24" width="${sz}" height="${sz}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:none;vertical-align:-.16em;margin-right:.34em">${IC[k][1]}</svg>`;
const here=location.href.split('#')[0].replace(/index\.html$/,'');
const link=nav=>{nav.dataset.ln='1';
 const logo=nav.querySelector(':scope > b');
 if(logo&&!logo.querySelector('svg'))logo.insertAdjacentHTML('afterbegin','<svg class="sball" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10.5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M12 7.2l4.3 3.1-1.6 5h-5.4l-1.6-5z" fill="currentColor"/><path d="M12 7.2V1.6M16.3 10.3l5.3-1.7M14.7 15.3l3.3 4.5M9.3 15.3L6 19.8M7.7 10.3L2.4 8.6" stroke="currentColor" stroke-width="1.2"/></svg> ');
 if(logo&&!logo.closest('a')){const a=document.createElement('a');a.href=base;a.className='slogo';a.setAttribute('aria-label','Home');logo.replaceWith(a);a.appendChild(logo)}
 const box=nav.querySelector(':scope > nav')||nav.querySelector(':scope > span');if(!box)return;
 const sep='';if(box.tagName!=='NAV')nav.classList.add('tkn');
 box.innerHTML=L.map(([t,u])=>`<a href="${base+u}"${here.startsWith(base+u)?' aria-current="page"':''}>${ico(u,'1.05em')}${t}</a>`).join(sep)};
const home=()=>{
 document.querySelectorAll('a[href="#"],a[href="#board"]').forEach(a=>{const t=a.textContent;if(/all reports|latest report/i.test(t))a.href=base+'reports/arsenal-winger/';else if(/build your own/i.test(t))a.href=base+'build/'});
 const RU=['reports/arsenal-winger/','reports/barcelona-striker/','reports/man-utd-centre-back/'];
 document.querySelectorAll('.rc').forEach((rc,i)=>{if(!RU[i]||rc.dataset.ln)return;rc.dataset.ln='1';rc.style.cursor='pointer';rc.tabIndex=0;rc.setAttribute('role','link');
  const go=()=>{location.href=base+RU[i]};rc.addEventListener('click',go);rc.addEventListener('keydown',e=>{if(e.key==='Enter')go()})})};
const EXP=location.protocol==='file:'||/claude|anthropic/.test(location.hostname);
const fix=()=>{if(!EXP)return;document.querySelectorAll('a[href]:not([data-fx])').forEach(a=>{a.dataset.fx='1';const h=a.getAttribute('href');if(/^(https?:|mailto:|#)/.test(h))return;const m=h.match(/^([^#?]*\/)([?#].*)?$/);if(m)a.setAttribute('href',m[1]+'index.html'+(m[2]||''))})};
const fav=()=>{if(document.querySelector('link[rel=icon][data-tk]'))return;const rel=here.slice(base.length),k=Object.keys(IC).filter(u=>u&&rel.startsWith(u))[0]||(rel===''||rel==='index.html'?'':'reports/arsenal-winger/');
 const c=IC[k],sv=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" fill="${c[0]}"/><g transform="translate(4 4)" fill="none" stroke="#f1e8d7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" color="#f1e8d7">${c[1]}</g></svg>`;
 const l=document.createElement('link');l.rel='icon';l.type='image/svg+xml';l.dataset.tk='1';l.href='data:image/svg+xml,'+encodeURIComponent(sv);document.head.appendChild(l)};
fav();
const run=()=>{document.querySelectorAll('.nav:not([data-ln]),header.top:not([data-ln])').forEach(link);home();fix()};
run();let rq=0;new MutationObserver(()=>{if(!rq)rq=requestAnimationFrame(()=>{rq=0;run()})}).observe(document.body,{childList:true,subtree:true});
})();
