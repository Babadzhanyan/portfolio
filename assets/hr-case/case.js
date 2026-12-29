/* Keep every view readable as a static figure when scripts are unavailable. */
(() => {
  'use strict';
  if(new URLSearchParams(location.search).has('dashboard') && typeof openWorkforce==='function' && typeof workforceModel==='function'){
    openWorkforce();
    return;
  }
  const $ = id => document.getElementById(id);
  const all = selector => [...document.querySelectorAll(selector)];
  const en = document.documentElement.lang === 'en';
  const tr = (ru, english) => en ? english : ru;
  const group=document.querySelector('.selectors'),controls=all('[data-view]');
  const names=controls.map(a=>a.dataset.view);
  const fromUrl=()=>location.hash.replace('#view-','');
  function select(key){
    controls.forEach(a=>{
      const current=a.dataset.view===key;
      a.setAttribute('aria-selected',String(current));
      a.tabIndex=current?0:-1;
      $('view-'+a.dataset.view).hidden=!current;
    });
  }
  group.setAttribute('role','tablist');
  controls.forEach((a,i)=>{
    const panel=$('view-'+a.dataset.view);
    a.setAttribute('role','tab');
    a.setAttribute('aria-controls',panel.id);
    panel.setAttribute('role','tabpanel');
    panel.setAttribute('aria-labelledby',a.id);
    a.addEventListener('keydown',e=>{
      const n=controls.length;
      const at={ArrowLeft:(i+n-1)%n,ArrowRight:(i+1)%n,Home:0,End:n-1,' ':i}[e.key];
      if(at===undefined)return;
      e.preventDefault();controls[at].focus();controls[at].click();
    });
  });
  function activate(key,step=false){
    if(!names.includes(key))return;
    select(key);
    if(location.protocol!=='file:'){
      if(step && fromUrl()!==key)history.pushState(null,'','#view-'+key);
      else history.replaceState(null,'','#view-'+key);
    }
  }
  controls.forEach(a=>a.addEventListener('click',e=>{
    if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    e.preventDefault();activate(a.dataset.view);
  }));
  function jump(key){
    const workspace=$('workspace'),panel=$('view-'+key);
    // WebKit can apply its fragment scroll after the initial focus change.
    const inset=panel.getBoundingClientRect().top-workspace.getBoundingClientRect().top;
    panel.style.scrollMarginTop='calc(var(--mast) + '+inset+'px)';
    $('tab-'+key).focus({preventScroll:true});
    workspace.scrollIntoView({block:'start'});
  }
  all('[data-open]').forEach(a=>a.addEventListener('click',e=>{
    if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    e.preventDefault();activate(a.dataset.open,true);jump(a.dataset.open);
  }));
  const first=fromUrl();
  select(names.includes(first)?first:'coverage');
  document.documentElement.classList.add('interactive');
  window.addEventListener('hashchange',()=>{const k=fromUrl();if(names.includes(k)){select(k);jump(k)}});
  // A different pilot assumption reverses the recommendation. Carry it across languages.
  const transfer=$('transfer');
  if(new URLSearchParams(location.search).get('pilot')==='transfer')transfer.checked=true;
  function withPilot(href){
    const url=new URL(href);
    if(transfer.checked)url.searchParams.set('pilot','transfer');
    else url.searchParams.delete('pilot');
    return url;
  }
  // Keep the link at the same viewport offset even when translated rows change height.
  const entries=new Map(all('figure [data-dashboard]').map(link=>[link.closest('figure').id,link]));
  for(const [id,link] of entries){
    link.dataset.entry=link.href;
    link.addEventListener('click',e=>{
      if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
      const visit={id,top:link.getBoundingClientRect().top,transfer:transfer.checked};
      history.replaceState({hrReturn:visit},'');
      try{sessionStorage.setItem('hr:return',JSON.stringify(visit))}catch(_){/* Back still has history.state. */}
      link.href=withPilot(link.href).href;
    });
  }
  window.addEventListener('pageshow',async e=>{
    let visit=history.state?.hrReturn;
    try{
      const pending=JSON.parse(sessionStorage.getItem('hr:return'));
      if(pending && location.hash==='#'+pending.id)visit=pending;
      sessionStorage.removeItem('hr:return');
    }catch(_){/* Keep direct links usable in private browsing. */}
    const link=entries.get(visit?.id);
    if(!link || !Number.isFinite(visit.top)){
      if(!e.persisted && names.includes(first) && fromUrl()===first){
        await document.fonts.ready;
        jump(first);
      }
      return;
    }
    const key=visit.id.slice(5);
    if(names.includes(key))select(key);
    $(visit.transfer?'transfer':'steady').checked=true;
    history.replaceState(null,'');
    const url=withPilot(link.dataset.entry);
    try{
      const saved=new URLSearchParams(sessionStorage.getItem('hr:filters:'+visit.id)||'');
      for(const [k,v] of saved)if(!['dashboard','lang','from','pilot'].includes(k))url.searchParams.set(k,v);
    }catch(_){/* The original link still opens the correct section. */}
    link.href=url.href;
    await document.fonts.ready;
    requestAnimationFrame(()=>requestAnimationFrame(()=>{
      // The entrance animation moves the card by four pixels during layout.
      $(visit.id).getAnimations().forEach(animation=>animation.finish());
      link.focus({preventScroll:true});
      const top=Math.max(document.querySelector('.mast').offsetHeight,Math.min(visit.top,innerHeight-link.offsetHeight));
      window.scrollBy({top:link.getBoundingClientRect().top-top,behavior:'instant'});
    }));
  });
  if(location.protocol!=='file:')$('scenarios').addEventListener('change',()=>{
    const url=withPilot(location.href);
    url.hash='scenarios';
    history.replaceState(null,'',url);
  });
  const sections=all('article > section[id],#pilot,#scenarios').reverse();
  all('.langs a').forEach(link=>link.addEventListener('click',()=>{
    const section=scrollY>0 && sections.find(el=>el.getBoundingClientRect().top<=Math.max(80,innerHeight/4));
    const tab=group.querySelector('[aria-selected="true"]');
    const keepView=section?.id==='demo' || (!section && tab.dataset.view!=='coverage');
    const url=withPilot(link.href);
    url.hash=keepView?tab.getAttribute('aria-controls'):section?.id||'';
    link.href=url.href;
  }));
  const box=$('lightbox'),photo=$('photo');
  let focusY=0;
  function zoom(enabled,point) {
    box.classList.toggle('zoomed',enabled);
    $('magnify').setAttribute('aria-pressed',String(enabled));
    $('magnify').querySelector('span').textContent=enabled ? tr('Целиком','Fit') : tr('Крупнее','Zoom');
    const scroller=photo.parentElement;
    if(enabled&&point){
      scroller.scrollTo(point.x*photo.width-scroller.clientWidth/2,point.y*photo.height-scroller.clientHeight/2);
    }else{
      scroller.scrollTo(0,enabled?focusY*(photo.height-scroller.clientHeight):0);
    }
  }
  if (typeof box.showModal==='function') {
    all('[data-zoom]').forEach(a=>a.addEventListener('click',e=>{
      if(e.metaKey||e.ctrlKey||e.altKey||e.shiftKey)return;
      e.preventDefault();
      const img=a.querySelector('img');
      const pos=getComputedStyle(img).objectPosition.split(' ')[1];
      focusY=pos?.endsWith('%')?parseFloat(pos)/100:0;
      if(a.closest('#view-shifts,.prototype'))focusY=0;
      photo.src=img.src;
      box.style.setProperty('--ratio',img.width && img.height ? img.getAttribute('width')/img.getAttribute('height') : 1.5);
      photo.alt=a.querySelector('img').alt;
      $('caption').textContent=a.dataset.label;
      a.focus({preventScroll:true});
      box.showModal();zoom(false);$('close').focus({preventScroll:true});
    }));
    $('magnify').addEventListener('click',()=>zoom(!box.classList.contains('zoomed')));
    photo.addEventListener('click',e=>zoom(!box.classList.contains('zoomed'),{x:e.offsetX/photo.width,y:e.offsetY/photo.height}));
    $('close').addEventListener('click',()=>box.close());
    box.addEventListener('click',e=>{if(e.target===box)box.close();});
  }
})();
