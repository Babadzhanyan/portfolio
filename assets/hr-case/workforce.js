/* This is a standalone browser demonstration. It never uses an employer's dashboard, queries or accounts. */
function openWorkforce() {
  'use strict';
  const $=s=>document.querySelector(s),en=document.documentElement.lang==='en';
  const t=(ru,eng)=>en?eng:ru,words=(ru,eng)=>t(ru,eng).split('|');
  const locale=t('ru-RU','en-US'),M=workforceModel(),file=location.protocol==='file:';
  const params=new URLSearchParams(location.search);
  const escape=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
  const fmt=[0,1,2].map(n=>new Intl.NumberFormat(locale,{maximumFractionDigits:n,useGrouping:true}));
  const num=(v,d=0)=>Number.isFinite(v)?fmt[d].format(Math.round(v*10**d)/10**d):'–';
  const sign=(v,d=0)=>!Number.isFinite(v)?'–':(v>0?'+':v<0?'−':'')+num(Math.abs(v),d);
  const pct=(v,n)=>n?num(100*v/n,1)+'%':'–';
  const ratio=(v,n)=>n?v/n:null;
  const sum=(xs,k)=>xs.reduce((s,x)=>s+x[k],0),series=(n,f)=>Array.from({length:n},(_,i)=>f(i));
  const order=(x,k)=>[...new Set(x.map(r=>r[k]))].sort((a,b)=>a-b);
  const icons={
    overview:'M3 3h7v8H3zM14 3h7v5h-7zM14 12h7v9h-7zM3 15h7v6H3z',
    shifts:'M3 6h18v15H3zM7 3v6m10-6v6M3 11h18M8 16l2 2 5-4',
    strategy:'M3 20h18M4 16l6-6 4 3 6-8m-6 0h6v6',
    staff:'M15 20v-1a6 6 0 0 0-12 0v1M9 4a3.5 3.5 0 1 1 0 7 3.5 3.5 0 0 1 0-7m7 0a3 3 0 0 1 0 6m5 10v-2a5 5 0 0 0-4-5',
    movement:'M3 7h17l-4-4m4 14H3l4 4',
    overtime:'M12 3a9 9 0 1 0 .1 0M12 7v5l4 2',
    absence:'M3 12h4l3-8 4 16 3-8h4',
    guide:'M12 6c-3-3-7-2-10-2v15c3-1 7-1 10 1 3-2 7-2 10-1V4c-3 0-7-1-10 2v14',
    filters:'M3 7h5m5 0h8M3 17h10m5 0h3M8 4h5v6H8zM13 14h5v6h-5z',
    reset:'M4 10a8 8 0 1 1 1 7M4 4v6h6',close:'M5 5l14 14M19 5 5 19',
    back:'M10 5l-7 7 7 7M3 12h18',down:'M6 9l6 6 6-6',
    csv:'M12 3v12m-5-5 5 5 5-5m-13 6v5h16v-5',search:'M10 3a7 7 0 1 0 .1 0M15 15l6 6',
    right:'M9 5l7 7-7 7',more:'M3 6h18M3 12h18M3 18h18',info:'M12 3a9 9 0 1 0 .1 0M12 11v5m0-9v.5'
  };
  const icon=id=>`<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="${icons[id]}"/></svg>`;
  const pages={overview:t('Сводка','Overview'),shifts:t('Смены','Shift coverage'),strategy:t('Стратегия','Strategy'),staff:t('Численность','Headcount'),
    movement:t('Движение','Hiring & exits'),overtime:t('Переработки','Overtime'),absence:t('Отсутствия','Absence'),guide:t('Методика','Definitions')};
  const pageKeys=Object.keys(pages);
  const labels={
    month:t('Отчётный месяц','Report month'),org:t('Юрлицо','Company'),division:t('Отделение','Division'),team:t('Подразделение','Team'),crew:t('Бригада','Crew'),
    role:t('Должность','Job title'),level:t('Уровень','Level'),rank:t('Группа уровней','Level group'),group:t('Группа персонала','Staff group'),
    age:t('Возраст','Age'),band:t('Возрастная группа','Age band'),service:t('Стаж','Tenure'),sex:t('Пол','Gender'),country:t('Гражданство','Citizenship'),year:t('Год приёма','Year hired'),
    day:t('Дата смены','Shift date'),shiftTeam:t('Участок смены','Shift team'),shift:t('Смена','Shift'),job:t('Профессия в смене','Shift role'),status:t('Статус проверки','Review status')
  };
  const list={
    org:words('Завод|Центр услуг','Plant|Shared services'),
    division:words('Производство|Логистика|Сервис|Управление','Production|Logistics|Services|Management'),
    team:words('Линия А|Линия Б|Линия В|Склад|Комплектация|Доставка|Обслуживание|Энергетика|Контроль качества|Планирование|Снабжение|Администрация','Line A|Line B|Line C|Warehouse|Picking|Delivery|Maintenance|Utilities|Quality control|Planning|Procurement|Administration'),
    crew:words('Первая бригада|Вторая бригада','Crew 1|Crew 2'),
    role:words('Оператор|Упаковщик|Кладовщик|Комплектовщик|Инженер|Техник|Аналитик|Координатор','Operator|Packer|Warehouse clerk|Picker|Engineer|Technician|Analyst|Coordinator'),
    rank:words('Уровни 6–7|Уровни 3–5','Levels 6–7|Levels 3–5'),group:words('Рабочие|Специалисты|Руководители','Operators|Specialists|Managers'),
    band:words('До 30|30–39|40–49|50–59|60+','Under 30|30–39|40–49|50–59|60+'),
    service:words('До года|1–3 года|3–5 лет|От 5 лет','Under 1 year|1 to 3 years|3 to 5 years|5+ years'),
    sex:words('Мужчины|Женщины','Men|Women'),country:words('Страна А|Страна Б|Страна В','Country A|Country B|Country C'),
    shift:words('Дневная|Ночная','Day shift|Night shift'),status:words('Проверено|К проверке','Verified|To review'),
    reason:words('Работают|Уход за ребёнком|Обучение|Служба|Другие причины','Active|Parental leave|Study|Service leave|Other leave')
  };
  list.shiftTeam=list.team;list.job=list.role;
  const date=m=>M.calendar(m);
  const monthNames=words('Январь|Февраль|Март|Апрель|Май|Июнь|Июль|Август|Сентябрь|Октябрь|Ноябрь|Декабрь','January|February|March|April|May|June|July|August|September|October|November|December');
  const monthName=m=>monthNames[date(m).getUTCMonth()]+' '+date(m).getUTCFullYear();
  const tiny=m=>words('Янв|Фев|Мар|Апр|Май|Июн|Июл|Авг|Сен|Окт|Ноя|Дек','Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec')[date(m).getUTCMonth()];
  const md=m=>date(m).toISOString().slice(0,7);
  const monthRange=series(12,i=>23-i);
  let page=pageKeys.includes(params.get('dashboard'))?params.get('dashboard'):'overview';
  let current=monthRange.find(m=>md(m)===params.get('month'))??23;
  let day=M.days(current);
  const name=(key,v,m=current)=>key==='month'?monthName(v):key==='day'?String(v).padStart(2,'0')+'.'+md(m).slice(-2)+'.'+md(m).slice(0,4):key==='level'?t('Уровень ','Level ')+v:(list[key]?.[v]??String(v));
  const keys=[...M.snapshots,...M.shiftFields.slice(3)];
  const activeKeys=()=>page==='shifts'?M.shiftFields:M.snapshots;
  const extraKeys=()=>activeKeys().filter(k=>!['division','team'].includes(k));
  let filters={},chartKey='overtime';
  const charts=['overtime','absence','turn','working','above'];
  if(charts.includes(params.get('measure')))chartKey=params.get('measure');
  const defaults={division:t('Все отделения','All divisions'),team:t('Все команды','All teams'),shift:t('Обе смены','Both shifts')};
  for(const k of [...keys,'day']){
    const v=params.get(k);
    if(!/^\d{1,4}$/.test(v||''))continue;
    if(k==='day'){if(+v>0&&+v<=day)day=+v}
    else if(list[k]?+v<list[k].length:order(M.months[current],k).includes(+v))filters[k]=+v;
  }
  const units=['org','division','team'],jobs=[...units,'crew','role'];
  // Reconcile parents before their children, even when controls appear in a different order.
  const parents={
    division:['org'],team:['org','division'],shiftTeam:units,job:[...units,'shiftTeam'],status:[...units,'shiftTeam','shift','job'],
    role:units,rank:jobs,group:[...jobs,'rank'],level:[...jobs,'rank','group'],age:['band']
  };
  const cleanOrder=[...keys.filter(k=>!parents[k]),...Object.keys(parents)];
  function candidates(key,f,m=current){
    if(key==='month')return monthRange;
    if(key==='day')return series(M.days(m),i=>M.days(m)-i);
    const rows=M.shiftFields.slice(3).includes(key)?M.positions(m,Math.min(day,M.days(m))):M.months[m];
    return order(M.filter(rows,M.pick(f,parents[key]||[])),key);
  }
  function clean(f,m=current){
    for(const k of cleanOrder)if(k in f&&!candidates(k,f,m).includes(f[k]))delete f[k];
  }
  clean(filters);
  const select=(key,f,period=current,d=day)=>{const values=candidates(key,f,period),fixed=key==='month'||key==='day';
    const chosen=key==='month'?period:key==='day'?d:f[key];
    return `<label class="wf-field" for="wf-${key}"><span>${labels[key]}</span><select id="wf-${key}" data-key="${key}">${fixed?'':`<option value="">${defaults[key]||t('Все','All')}</option>`}${values.map(v=>`<option value="${v}"${v===chosen?' selected':''}>${name(key,v,period)}</option>`).join('')}</select>${icon('down')}</label>`;
  };
  const range=(m,n)=>series(n,i=>m-n+1+i);
  const heading=t('Персонал и нагрузка','Workforce & capacity');
  const story=$('#story'),langs=[...document.querySelectorAll('.langs a')];
  const langURL=langs.map(a=>a.href);
  const fromCard=params.get('from');
  const fromHome=/^home-(shifts|coverage|decision)$/.exec(fromCard);
  const source=fromCard==='explore'?(page==='absence'?'miss':page):fromCard;
  const card=document.getElementById('view-'+source);
  const origin=fromHome?'scene-'+fromHome[1]:card?.querySelector('[data-dashboard]')?card.id:fromCard==='explore'?'explore':'demo';
  // Language switches stay in the same visit, so Back still reaches the article.
  if(card||fromHome)for(const link of langs)link.addEventListener('click',e=>{
    if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    e.preventDefault();
    location.replace(link.href);
  });
  const returnURL=new URL(fromHome?'../../':'',location.href);
  returnURL.search=file?'?lang='+(en?'en':'ru'):'';
  returnURL.hash=origin;
  if(fromHome){
    try{
      const visit=JSON.parse(sessionStorage.getItem('hr:home'));
      if(visit?.id===origin)for(const k of ['areas','industries','all']){
        if(visit[k])returnURL.searchParams.set(k,visit[k]);
      }
    }catch(_){/* The scene anchor alone still works. */}
  }else if(params.get('pilot')==='transfer')returnURL.searchParams.set('pilot','transfer');
  const selection=()=>{
    const p=new URLSearchParams();
    if(current!==23)p.set('month',md(current));
    if(day!==M.days(current))p.set('day',day);
    for(const k of keys)if(k in filters)p.set(k,filters[k]);
    if(chartKey!=='overtime')p.set('measure',chartKey);
    return p;
  };
  const address=href=>{
    const url=new URL(href);
    const p=selection();
    if(file)p.set('lang',url.searchParams.get('lang')||(en?'en':'ru'));
    p.set('dashboard',page);
    if(params.get('pilot')==='transfer')p.set('pilot','transfer');
    if(origin!=='demo')p.set('from',source);
    url.search=p;url.hash='';return url.href;
  };
  const back=`<a data-article href="${escape(returnURL.href)}">${icon('back')}${fromHome?t('К примерам','Back to examples'):t('К статье','Case study')}</a>`;
  document.body.classList.add('wf-mode');
  $('.mast .contents').remove();
  $('.mast .utility').insertAdjacentHTML('afterbegin',back);
  $('.skip').textContent=t('К показателям','Skip to data');
  story.className='wf';
  story.innerHTML=`<div class="wf-grid"><aside class="wf-nav"><div class="wf-logo">${icon('overview')}${t('HR-аналитика','HR analytics')}</div>
    <nav aria-label="${t('Разделы дашборда','Dashboard sections')}">${pageKeys.map(k=>`<button data-page="${k}">${icon(k)}${pages[k]}</button>`).join('')}</nav>
    <div class="wf-key"><strong>${t('Демоданные','Fictional data')}</strong>${t('Все названия и числа вымышлены','All names and figures are fictional')}</div></aside>
    <div class="wf-page"><div class="wf-head"><div class="wf-heading"><h1>${heading}</h1><span>${t('Демоданные','Fictional data')}</span></div>
    <label class="wf-mobile">${icon('overview')}<select id="wf-section" aria-label="${t('Раздел','Section')}">${pageKeys.map(k=>`<option value="${k}">${pages[k]}</option>`).join('')}</select>${icon('down')}</label></div>
    <div id="wf-filters"></div><div class="sr" id="wf-live" role="status"></div><div id="wf-report"></div>
    <div class="wf-end">${back}<span>${t('Интерактивная версия / вымышленные данные','Interactive example / fictional data')}</span></div>
    </div></div>`;
  document.body.insertAdjacentHTML('beforeend',`<dialog class="wf-dialog" aria-labelledby="wf-dialog-title"></dialog>`);
  const dialog=$('.wf-dialog'),report=$('#wf-report');
  let signalCache=new Map();
  function scope(m=current,q=filters){
    const sel=M.pick(q,M.snapshots),key=JSON.stringify([m,sel]);
    if(!signalCache.has(key))signalCache.set(key,M.matching(m,sel));
    return signalCache.get(key);
  }
  const summary=(m=current,q=filters)=>scope(m,q).summary;
  const get=(r,k)=>k==='overtime'?ratio(r.hours,r.staff):k==='absence'?ratio(100*r.absent,r.base):k==='turn'?ratio(100*r.quits,r.staff):k==='working'?ratio(100*r.active,r.staff):r[k];
  const slice=(key,f=filters)=>candidates(key,f).filter(v=>!(key in f)||f[key]===v);
  const by=(key,v,q=filters)=>({...q,[key]:v});
  const scopes=(k,m=current,f=filters)=>slice(k,f).map(v=>({v,caption:name(k,v),key:k,sel:by(k,v,f),...summary(m,by(k,v,f))}));
  const enc=s=>encodeURIComponent(JSON.stringify(s));
  const from=el=>JSON.parse(decodeURIComponent(el));
  const drill=(text,what='people',f=filters,m=current,cls='',extra={},label='')=>`<button class="${cls}" ${label?'aria-label="'+escape(label)+'" ':''}data-drill="${enc({what,f,m,...extra})}">${text}</button>`;
  const tile=(key,title,body,sub='',size='')=>`<section class="wf-card ${size}" data-widget="${key}"><div class="wf-cardtitle"><h2>${title}</h2></div>${sub?`<p class="wf-note">${sub}</p>`:''}${body}</section>`;
  const columns=(...children)=>`<div class="wf-columns">${children.join('')}</div>`;
  const tag=(v,good)=>`<span class="wf-tag ${good?'good':'warn'}">${v}</span>`;
  const mini=(xs,cl='')=>{
    const vs=xs.filter(Number.isFinite);if(!vs.length)return '';
    const hi=Math.max(...vs),lo=Math.min(...vs);
    const pts=xs.map((v,i)=>[2+96*i/Math.max(1,xs.length-1),Number.isFinite(v)?26-21*(v-lo)/(hi-lo||1):null]);
    let line='';for(const [i,[x,y]] of pts.entries())if(y!==null)line+=(i&&pts[i-1][1]!==null?'L':'M')+x+' '+y;
    return `<svg aria-hidden="true" class="wf-spark ${cl}" viewBox="0 0 100 30" preserveAspectRatio="none"><path fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" d="${line}"/>${pts.at(-1)[1]===null?'':`<circle cx="98" cy="${pts.at(-1)[1]}" r="2" fill="currentColor"/>`}</svg>`;
  };
  function kpis(key,items){
    return `<div class="wf-metrics" data-widget="${key}" style="--count:${items.length}">${items.map(([id,label,val,note,what,spark],i)=>{
      const body=`<span>${label}</span><strong>${val}</strong><small>${note}</small>${spark?mini(spark):''}`;
      return `<div class="wf-metric" data-kpi="${id}">${what?drill(body,what,what==='sales'?{}:filters):`<div>${body}</div>`}</div>`;
    }).join('')}</div>`;
  }
  const empty=t('Выбери другую комбинацию фильтров','Try a different filter combination');
  const scroll=body=>`<div class="wf-scroll" tabindex="0">${body}</div>`;
  function table(header,rows,cls=''){
    if(!rows.length)return `<p class="wf-nothing">${empty}</p>`;
    return scroll(`<table class="wf-table ${cls}"><thead><tr>${header.map(h=>`<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr><th scope="row">${r[0]}</th>${r.slice(1).map(d=>`<td>${d}</td>`).join('')}</tr>`).join('')}</tbody></table>`);
  }
  const hour=t(' ч',' h'),per=t(' ч/чел.',' h/person'),allName=t('Компания','Company');
  const window12=()=>range(current,12);
  const timeline=()=>window12().map(m=>summary(m));
  const interval=(n=12)=>monthName(current-n+1)+' – '+monthName(current);
  const axis=xs=>xs.map(m=>tiny(m));
  function bars(vals,{names=axis(window12()),unit='',color='ink',digits=0,what='people',keys=window12(),tip='',avg=false,sel=filters,base=0}={}){
    const defined=vals.filter(Number.isFinite);
    if(!defined.length)return `<p class="wf-nothing">${empty}</p>`;
    const max=Math.max(0,...defined),min=Math.min(0,...defined),span=max-min||1;
    const mean=defined.reduce((a,b)=>a+b)/defined.length;
    return scroll(`<div class="wf-bars ${color}" style="--n:${vals.length};--zero:${-min/span*100}%">
      ${vals.map((v,i)=>{
        const m=keys[i],label=num(v,digits)+(Number.isFinite(v)?unit:'');
        return `<button data-drill="${enc({what,f:sel,m})}" title="${monthName(m)}  ${tip} ${label}" aria-label="${monthName(m)} ${label}" style="--v:${Math.abs(v||0)/span*100}%;--offset:${(Math.min(0,v)-min)/span*100}%"><span class="wf-plot"><i class="${(v??0)<base?'minus':avg&&v<mean?'low':''}"><b>${label}</b></i></span><span>${names[i]}</span></button>`;
      }).join('')}${avg?`<div class="wf-mean" style="--height:${(mean-min)/span}"></div>`:''}</div>`);
  }
  function rank(rows,what='people',unit='',digits=0){
    const valid=rows.filter(r=>Number.isFinite(r.value)).sort((a,b)=>b.value-a.value);
    const max=Math.max(1,...valid.map(r=>Math.abs(r.value)));
    if(!valid.length)return `<p class="wf-nothing">${empty}</p>`;
    return `<div class="wf-rank">${valid.map(r=>drill(`<span>${r.caption}</span><i><b style="width:${Math.abs(r.value)/max*100}%"></b></i><strong>${num(r.value,digits)}${unit}</strong>`,what,r.sel,current,'',r.extra||{})).join('')}</div>`;
  }
  const metricNames={overtime:t('Переработки','Overtime'),absence:t('Отсутствия','Absence'),turn:t('Текучесть','Turnover'),working:t('Работают','Active'),above:t('Свыше 120 ч','Over 120 h')};
  const metricUnit=k=>k==='overtime'?per:k==='above'?t(' чел.',' people'):'%';
  function tint(value,avg,k){
    if(value===null||avg===null)return 'blank';
    const d=(value-avg)*(k==='working'?-1:1)/Math.max(Math.abs(avg),1);
    return d>.45?'hi2':d>.12?'hi':d>.02?'hi1':d<-.35?'lo2':d<-.09?'lo':d<-.02?'lo1':'mid';
  }
  function heat(key,kind,title,changeable=false){
    const periods=window12(),overall=periods.map(m=>summary(m,{}));
    const history=key==='history';
    const metricRow=(caption,k,sel)=>{
      const values=periods.map(m=>get(summary(m,sel),k));
      return [caption,...periods.map((m,i)=>{
        const v=values[i],avg=get(overall[i],k);
        let tone=tint(v,avg,k);
        if(history&&v!==null){
          const group=values.filter((value,j)=>Number.isFinite(value)&&(k!=='above'||date(periods[j]).getUTCFullYear()===date(m).getUTCFullYear()));
          const low=Math.min(...group),high=Math.max(...group);
          const z=high===low?0.5:(v-low)/(high-low);
          tone=['lo2','lo','lo1','mid','hi1','hi','hi2'][Math.round((k==='working'?1-z:z)*6)];
        }
        const info=caption+', '+monthName(m)+', '+metricNames[k]+' '+num(v,1)+metricUnit(k)+', '+allName+' '+num(avg,1)+metricUnit(k);
        return `<button class="wf-cell ${tone}" aria-label="${info}" title="${info}" data-drill="${enc({what:k==='turn'?'quits':k==='working'?'active':k==='absence'?'lost':k==='above'?'above':'ot',f:sel,m})}">${num(v,1)}</button>`;
      })];
    };
    const teams=slice('team').filter(team=>window12().some(m=>summary(m,by('team',team)).staff));
    const rows=history?['working','turn','absence','overtime','above'].map(k=>metricRow(metricNames[k]+(k==='overtime'?per:k==='above'?'':' %'),k,filters)):
      teams.map(i=>metricRow(name('team',i),kind,by('team',i)));
    if(key!=='history')rows.push(metricRow(t('Вся компания','Company total'),kind,{}));
    const legend=`<div class="wf-colorkey"><span class="hi">${t('Выше','Higher')}</span><span class="mid">${t('На уровне','Similar')}</span><span class="lo">${t('Ниже','Lower')}</span>${t('среднего по компании','than the company average')}</div>`;
    const note=key==='history'?t('Цвет сравнивает месяцы внутри строки. Зелёный показывает лучший результат. Часы с начала года сравниваются в пределах календарного года','Colours compare months within each row. Green marks a better reading. Year-to-date hours are compared within each calendar year'):kind==='working'?t('Доля работающих в штате, %. Зелёный цвет означает долю выше средней','Active share of headcount, %. Green indicates an above-average share'):kind==='above'?t('Число сотрудников с переработкой свыше 120 часов с января','Staff with more than 120 hours of overtime since January'):kind==='overtime'?t('Часы на сотрудника по месяцам','Monthly hours per employee'):kind==='turn'?t('Уходы по своей инициативе, % от ССЧ','Voluntary exits as a percentage of average headcount'):t('Доля потерянного времени, %','Share of recorded hours lost, %');
    return tile(key,title,`<div class="wf-matrix-tools">${changeable?`<div class="wf-switch">${charts.map(k=>`<button data-measure="${k}" aria-pressed="${kind===k}">${metricNames[k]}</button>`).join('')}</div>`:''}${key==='history'||kind==='working'?'':legend}</div>`+
      table([key==='history'?t('Показатель','Metric'):labels.team,...periods.map(m=>`<abbr title="${monthName(m)}">${tiny(m)}${date(m).getUTCMonth()===0?' '+String(date(m).getUTCFullYear()).slice(-2):''}</abbr>`)],rows,'wf-matrix'),note);
  }
  const action=(to,label)=>`<button class="wf-action" data-page="${to}">${label}${icon('right')}</button>`;
  function sales(key){
    const values=window12().map(m=>{const a=summary(m,{});return a.tons/a.staff});
    const avg=values.reduce((a,b)=>a+b)/12;
    return tile(key,t('Продажи на сотрудника','Sales per employee'),
      bars(values,{digits:1,avg:true,what:'sales',sel:{}}),
      t('По компании, т/чел. Среднее за 12 месяцев','Company total, tonnes per employee. 12-month average')+' '+num(avg,1));
  }
  function overview(){
    const a=summary(),whole=summary(current,{}),ts=timeline();
    const trend=k=>ts.map(x=>get(x,k));
    const base=`<div class="wf-reference" data-widget="scope"><span>${icon('overview')}${t('По компании','Across the company')} <b>${num(whole.active)} / ${num(whole.staff)}</b> ${t('работают','active')}</span><span>${metricNames.overtime} <b>${num(whole.hours/whole.staff,1)}${per}</b></span><span>${metricNames.absence} <b>${pct(whole.absent,whole.base)}</b></span>
      <button class="wf-action" data-widget="roster" data-drill="${enc({what:'people',f:filters,m:current})}">${t('К сотрудникам','View staff')}${icon('right')}</button></div>`;
    return kpis('pulse',[
      ['staff',t('В штате','Headcount'),num(a.staff),monthName(current),'people',trend('staff')],
      ['active',metricNames.working,num(a.active),pct(a.active,a.staff)+t(' штата',' of staff'),'active',trend('active')],
      ['hours',metricNames.overtime,num(a.hours),num(get(a,'overtime'),1)+per,'ot',trend('hours')],
      ['absent',metricNames.absence,pct(a.absent,a.base),num(a.absent)+hour,'lost',trend('absence')],
      ['turn',metricNames.turn,pct(a.quits,a.staff),t('По своей инициативе ','Voluntary exits ')+num(a.quits),'quits',trend('turn')],
      ['sales',t('Продажи, т/чел.','Sales, t/person'),num(whole.tons/whole.staff,1),t('По компании','Company total'),'sales',window12().map(m=>summary(m,{}).tons/whole.staff)]
    ])+base+heat('teams',chartKey,t('Где повторяются отклонения?','Where do patterns persist?'),true)+
    `<div class="wf-jumps">${action('shifts',t('Проверить выходы в смену','Check shift coverage'))}${action('overtime',t('Разобрать переработки','Explore overtime'))}</div>`+
    heat('history','overtime',t('Когда изменились показатели?','When did the numbers change?'))+
    sales('sales');
  }
  function teamData(){
    const header=[labels.month,labels.org,labels.division,labels.team,staffText,metricNames.working,overtimeTitle,metricNames.above,t('По желанию','Voluntary'),lostTitle,t('Учтено часов','Recorded hours')];
    return [header,...scopes('team').filter(r=>r.staff).map(r=>{
      const {org,division}=scope(current,r.sel).list[0];
      return [monthName(current),name('org',org),name('division',division),r.caption,r.staff,r.active,r.hours,r.above,r.quits,r.absent,r.base];
    })];
  }
  function unitSummary(){
    const row=(caption,f)=>{
      const r=summary(current,f);
      return [drill(caption,'people',f),num(r.staff),drill(pct(r.active,r.staff),'active',f),drill(r.above,'above',f),drill(pct(r.quits,r.staff),'quits',f),drill(num(get(r,'overtime'),1),'ot',f),drill(pct(r.absent,r.base),'lost',f)];
    };
    const groups=scopes('org').filter(q=>q.staff).map(org=>{
      const units=scopes('division',current,org.sel).filter(q=>q.staff);
      return `<details><summary>${org.caption} / ${num(org.staff)}${icon('down')}</summary>${units.map(div=>{
        const lines=scopes('team',current,div.sel).filter(q=>q.staff).map(q=>row(q.caption,q.sel));
        return `<details><summary>${div.caption} / ${num(div.staff)}${icon('down')}</summary>`+
          table([labels.team,staffText,metricNames.working,metricNames.above,metricNames.turn,t('Ч/чел.','H/person'),metricNames.absence],[...lines,row(t('Итого','Total'),div.sel)])+'</details>';
      }).join('')}</details>`;
    });
    if(!groups.length)return '';
    return `<details class="wf-breakdown"><summary>${t('Показатели по отделениям','Metrics by division')} / ${monthName(current)}${icon('down')}</summary>${csvButton(t('Сводка в CSV','Summary CSV'))}${groups.join('')}</details>`;
  }
  const slotData=()=>M.filter(M.positions(current,day),M.pick(filters,M.shiftFields));
  const shHeader=words('Позиция|Дефицит|Явка|План|График|Сверх плана|Покрытие','Position|Short|Present|Required|Rostered|Extra|Covered');
  const shValues=r=>[tag(r.deficit,!r.deficit),r.actual,r.need,r.planned,r.extra,pct(r.filled,r.need)];
  const shiftTitle=r=>[name('team',r.team),name('job',r.job),name('shift',r.shift)].join(' / ');
  const rowShift=r=>[shiftTitle(r),tag(r.deficit,!r.deficit),r.actual,r.need,r.planned,r.extra,name('status',r.status)];
  function shifts(){
    const rows=slotData(),a=M.shiftSummary(rows);
    function groups(key){
      return order(rows,key).map(v=>({v,caption:name(key,v),sel:by(key,v),...M.shiftSummary(rows.filter(r=>r[key]===v))}));
    }
    const groupTable=key=>table([labels[key],...shHeader.slice(1)],groups(key).map(r=>[drill(r.caption,'shift',r.sel),...shValues(r)]));
    const stamp=`<div class="wf-stamp" data-widget="stamp">${icon('shifts')}${name('day',day)}<strong>${(filters.shift===undefined?defaults.shift:name('shift',filters.shift))}</strong>${rows.length?tag(a.review?t('Есть уточнения','Review pending'):t('Проверено','Verified'),!a.review):''}</div>`;
    const k=kpis('coverage',[
      ['deficit',t('Нужны замены','Unfilled'),a.deficit,t('По позициям','By position'),'shortage'],
      ['need',t('Потребность','Required'),a.need,t('выходов','assignments'),'shift'],
      ['planned',t('По графику','Scheduled'),a.planned,t('Открыто ','Unassigned ')+(a.need-a.planned),'shift'],
      ['actual',t('Вышли','Present'),a.actual,t('По явке','Attendance'),'shift'],
      ['extra',t('Сверх плана','Extra'),a.extra,t('На других позициях','Other positions'),'extra'],
      ['fill',t('Покрытие','Coverage'),pct(a.filled,a.need),num(a.filled)+' / '+a.need,'shift']
    ]);
    const text=!rows.length?empty:t('Закрыто ','Covered ')+a.filled+t(' из ',' of ')+a.need+'. '+
      (a.extra?t('В других позициях сверх плана вышли ','Extra assignments in other positions ')+a.extra:t('Все выходы пришлись на плановые позиции','Every assignment matched a planned slot'));
    const overview=tile('schedule',t('От графика к явке','From roster to attendance'),
      table(words('Смена|График|Отсутствуют|Замены|Дополнительно|Вышли|План|Дефицит','Shift|Scheduled|Absent|Cover|Extra arrivals|Present|Required|Short'),groups('shift').map(r=>[drill(r.caption,'shift',r.sel),r.planned,r.missed,r.cover,r.other,r.actual,r.need,r.deficit])),text);
    const coverage=tile('places',t('Где нужны замены?','Where is cover needed?'),groupTable('team'),t('Выбери подразделение, чтобы увидеть позиции по профессиям','Select a team to see coverage by role'));
    const jobs=tile('professions',t('Кого вывести в смену?','Which roles need cover?'),rank(groups('job').map(r=>({...r,value:r.deficit})),'shift'));
    const review=tile('quality',t('Какие позиции проверить?','Which records need review?'),rank(groups('status').map(r=>({...r,value:rows.filter(v=>v.status===r.v).length})),'shift'),t('Одна позиция соответствует участку, смене и профессии на выбранную дату','One record per team, shift and role on the selected day'));
    const tasks=tile('tasks',t('Сменное задание','Shift assignment sheet'),
      `<div class="wf-jumps">${drill(t('Все позиции','All assignments'),'shift',filters,current,'wf-link')}${drill(t('Только дефицит','Unfilled only'),'shortage',filters,current,'wf-link')}</div>`+
      table([...shHeader.slice(0,6),labels.status],[...rows].sort((a,b)=>b.deficit-a.deficit).slice(0,8).map(rowShift)),
      t('Первые восемь позиций по дефициту. Полный список можно выгрузить','Top eight positions by shortfall. Open the full list to export'));
    return stamp+k+overview+coverage+columns(jobs,review)+tasks;
  }
  const groupEvents=(n,sel=filters)=>M.filter(M.events.filter(r=>r.month>current-n&&r.month<=current),M.pick(sel,M.snapshots));
  function movementBy(key,keyName,title,n=3){
    const rows=slice(keyName).map(v=>{
      const sel=by(keyName,v),a=range(current,n).map(m=>summary(m,sel));
      const denom=averageStaff(current,n,sel),quits=sum(a,'quits');
      return {sel,caption:name(keyName,v),denom,quits,in:sum(a,'joins'),out:sum(a,'leaves'),rate:ratio(quits,denom)};
    }).filter(r=>r.denom||r.in||r.out).sort((a,b)=>b.rate-a.rate);
    return tile(key,title,table([labels[keyName],...words('ССЧ|Приём|Ушли|По желанию|Текучесть','Avg staff|Hires|Exits|Voluntary|Turnover')],rows.map(r=>[
      drill(r.caption,'events',r.sel,current,'',{months:n}),num(r.denom,1),r.in,r.out,r.quits,pct(r.quits,r.denom)])),interval(n));
  }
  function cohort(key,quarter){
    const starts=M.filter(M.events.filter(e=>e.kind==='in'&&e.month>=current-12&&e.month<current),M.pick(filters,M.snapshots));
    const dict=new Map();
    for(const r of starts){
      const label=quarter?t('Кв. ','Q')+(Math.floor(date(r.month).getUTCMonth()/3)+1)+' / '+date(r.month).getUTCFullYear():monthName(r.month);
      if(!dict.has(label))dict.set(label,[]);
      dict.get(label).push(r);
    }
    const rows=[...dict].map(([label,group])=>[label,group.length,...[1,3,6,12].map(h=>{
      const mature=group.filter(r=>current-r.month>=h),count=mature.filter(r=>r.stay>=h).length;
      return mature.length<20?'–':tag(pct(count,mature.length),count/mature.length>=.8);
    })]);
    return tile(key,quarter?t('Удержание по кварталу приёма','Retention by hiring quarter'):t('Удержание по месяцу приёма','Retention by hiring month'),
      table(words('Приём|Приняли|1 мес.|3 мес.|6 мес.|12 мес.','Hired|Hires|1 mo|3 mo|6 mo|12 mo'),rows),
      t('Доля оставшихся к сроку. Для публикации нужно 20 полных наблюдений в группе','Share still employed after each interval. At least 20 completed observations per group'));
  }
  function strategy(){
    const months=timeline(),n=sum(months,'joins'),out=sum(months,'leaves'),q=sum(months,'quits');
    const k=kpis('balance',[
      ['in',t('Приём за год','12-month hires'),num(n),interval(),'joinYear'],
      ['out',t('Увольнения','12-month exits'),num(out),interval(),'exitYear'],
      ['net',t('Баланс','Net change'),sign(n-out),t('Приёмы минус уходы','Hires less exits'),'allYear'],
      ['turn',metricNames.turn,pct(q,averageStaff(current,12,filters)),t('Добровольные уходы ','Voluntary exits ')+q,'quitYear']
    ]);
    const profile=tile('ages',t('Новички и сотрудники от 60 лет','New employees and staff aged 60+'),
      doubleBars(months.map(r=>ratio(r.novice*100,r.active)),months.map(r=>ratio(r.senior*100,r.active)),t('Стаж до года','Tenure under 1 year'),t('От 60 лет','Age 60+'),false,'active',1),t('Доля работающих, %','Share of active staff, %'));
    const group=tile('groups',t('Средняя численность по группам','Average headcount by staff group'),
      table([labels.group,...words('Штат|Работают|Баланс','Staff|Active|Net change')],slice('group').map(v=>{
        const f=by('group',v),a=window12().map(m=>summary(m,f));
        return [drill(name('group',v),'monthlyStaff',f),num(sum(a,'staff')/12,1),num(sum(a,'active')/12,1),sign(sum(a,'joins')-sum(a,'leaves'))];
      })),interval());
    const starters=groupEvents(12).filter(r=>r.kind==='in'&&r.group===0&&current-r.month>=3);
    const early=tile('starters',t('Уходы рабочих в первые три месяца','Early exits among operators'),
      table([labels.division,...words('Наблюдения|Ушли|Доля','Observed|Left|Share')],order(starters,'division').map(d=>{
        const a=starters.filter(r=>r.division===d),gone=a.filter(r=>r.stay<3).length;
        return [name('division',d),a.length,a.length>=20?gone:'–',a.length>=20?pct(gone,a.length):'–'];
      })),t('Уровни 6–7. Приём 3–11 месяцев назад. Порог показа 20 наблюдений','Levels 6–7. Hired 3–11 months ago. Minimum 20 observations'));
    return k+sales('productivity')+profile+movementBy('attrition','team',t('Текучесть за три месяца','Three-month turnover'))+
      movementBy('jobs','role',t('Увольнения по должностям','Exits by job title'),12)+group+
      cohort('monthly',false)+cohort('quarters',true)+early;
  }

  const staffText=t('В штате','Headcount'),hired=t('Приняли','Hires'),left=t('Ушли','Exits');
  const legend=(...names)=>`<div class="wf-legend">${names.map(n=>`<span>${n}</span>`).join('')}</div>`;
  function doubleBars(a,b,labelA,labelB,negative,what,digits=0){
    const high=Math.max(1,...a,...(negative?[]:b)),low=negative?Math.max(1,...b):0;
    return legend(labelA,labelB)+scroll(`<div class="wf-pair ${negative?'diverging':''}" style="--low:${low/(high+low)*100}%">${window12().map((m,i)=>{
      const pair=[a[i],b[i]].map((v,j)=>`<i style="height:${v/(high+low)*100}%"><b>${num(v,digits)}</b></i>`).join('');
      return drill(`<span class="wf-plot" title="${monthName(m)} / ${labelA} ${num(a[i],digits)} / ${labelB} ${num(b[i],digits)}">${pair}</span>${tiny(m)}`,what,filters,m,'',{},[monthName(m),labelA,num(a[i],digits),labelB,num(b[i],digits)].join(' '));
    }).join('')}</div>`);
  }
  function stacked(blocks,what,note=''){
    const totals=window12().map((m,i)=>blocks.every(([,vs])=>Number.isFinite(vs[i]))?blocks.reduce((a,[,vs])=>a+vs[i],0):null);
    const max=Math.max(1,...totals);
    return legend(...blocks.map(x=>x[0]))+scroll(`<div class="wf-stack">${window12().map((m,i)=>{
      const tip=blocks.map(([label,vs])=>label+' '+num(vs[i],1)).join(' / ');
      return drill(`<span class="wf-plot" title="${tip}"><span style="height:${100*totals[i]/max}%"><b>${num(totals[i],1)}${totals[i]===null?'':note}</b>${blocks.map(([,vs])=>`<i style="flex:${vs[i]??0}"></i>`).join('')}</span></span>${tiny(m)}`,what,filters,m,'',{},monthName(m)+' / '+tip);
    }).join('')}</div>`);
  }
  function waterfall(start,steps,end,what,sel=filters){
    let pos=start.value;
    const blocks=[{...start,base:0},...steps.map(r=>{
      pos+=r.value;
      return {...r,base:Math.min(pos,pos-r.value),step:true};
    }),{...end,base:0}];
    const max=Math.max(1,...blocks.map(r=>r.base+Math.abs(r.value))),min=Math.min(0,...blocks.map(r=>r.base));
    return scroll(`<div class="wf-falls" style="--n:${blocks.length}">${blocks.map(r=>{
      const content=`<span class="wf-plot"><i style="bottom:${100*(r.base-min)/(max-min)}%;height:${100*Math.abs(r.value)/(max-min)}%"><b>${r.step?sign(r.value):num(r.value)}</b></i></span><span>${r.caption}</span>`;
      return drill(content,r.what||what,r.sel||sel,r.month??current,r.step?r.value<0?'minus':'plus':'total',r.extra);
    }).join('')}</div>`);
  }
  const slotsLabel=t('Вакансии','Vacancies'),staffed=t('Занято','Filled'),capacity=t('Ставки','Positions');
  function staff(){
    const a=summary(),hist=timeline(),{list:rows,assigned,open}=scope(),all=assigned.length+open.length;
    const on=rows.filter(r=>r.active);
    const k=kpis('staffing',[
      ['staff',staffText,num(a.staff),monthName(current),'people'],
      ['active',metricNames.working,num(a.active),pct(a.active,a.staff)+t(' штата',' of staff'),'active'],
      ['away',t('Временно отсутствуют','On leave'),num(a.staff-a.active),t('На конец месяца','At month end'),'away'],
      ['open',slotsLabel,num(open.length),t('Ставок всего ','All positions ')+num(all),'open']
    ]);
    const graph=tile('payroll',t('Численность на конец месяца','Month-end headcount'),
      doubleBars(hist.map(r=>r.staff),hist.map(r=>r.active),staffText,metricNames.working,false,'people'),interval());
    const vacancy=tile('capacity',t('Как заполнен штат?','How many positions are filled?'),
      `<div class="wf-fill"><b>${pct(assigned.length,all)}</b><span>${num(assigned.length)} / ${num(all)}</span></div><div class="wf-track"><i style="width:${100*assigned.length/(all||1)}%"></i></div>`+
      legend(staffed,slotsLabel)+drill(t('Открыть список вакансий','View vacant positions'),'open',filters,current,'wf-link'),
      t('По выбранным штатным позициям','Based on the selected positions'));
    const slotQ=M.pick(filters,M.slots);
    const openTable=key=>table([labels[key],capacity,staffed,slotsLabel,'%'],slice(key,slotQ).map(v=>{
      const sel=by(key,v,slotQ),g=scope(current,sel),n=g.assigned.length+g.open.length;
      return [drill(name(key,v),'open',sel),n,g.assigned.length,g.open.length,pct(g.assigned.length,n)];
    }));
    const vacancies=scopes('team',current,slotQ).map(r=>({...r,value:r.vacant})).filter(r=>r.value).sort((a,b)=>b.value-a.value);
    const top=vacancies.slice(0,7);
    if(vacancies.length>7)top.push({caption:t('Прочие','Other teams'),value:sum(vacancies.slice(7),'value'),extra:{teams:vacancies.slice(7).map(r=>r.v)}});
    const waterfallView=tile('openings',t('Где сосредоточены вакансии?','Where are open positions concentrated?'),
      open.length?waterfall(top[0],top.slice(1),{caption:slotsLabel,value:open.length},'open',slotQ):
      `<p class="wf-nothing">${t('Все выбранные ставки заняты','All selected positions are filled')}</p>`,
      t('Сумма открытых ставок по подразделениям','Open positions added up across teams'));
    const strata=columns(tile('units',t('Ставки по отделениям','Positions by division'),openTable('division')),tile('grades',t('Ставки по уровням','Positions by level'),openTable('level')));
    const pyramid=slice('band').map(v=>({v,nums:[0,1].map(s=>on.filter(r=>r.band===v&&r.sex===s).length)}));
    const max=Math.max(1,...pyramid.flatMap(r=>r.nums));
    const pyramidView=tile('pyramid',t('Возраст работающих','Age of active staff'),legend(...list.sex)+
      `<div class="wf-pyramid">${pyramid.reverse().map(({v,nums})=>{
        const half=s=>`<button aria-label="${name('sex',s)}, ${name('band',v)}, ${nums[s]}" ${nums[s]?'data-drill="'+enc({what:'active',f:{...filters,band:v,sex:s},m:current})+'"':'disabled'}><b>${nums[s]}</b><i style="width:${74*nums[s]/max}%"></i></button>`;
        return `<div>${half(0)}<span>${name('band',v)}</span>${half(1)}</div>`;
      }).join('')}</div>`);
    const countryView=tile('citizens',t('Состав по гражданству','Composition by citizenship'),
      table([labels.country,labels.rank,metricNames.working,t('Доля','Share')],slice('country').flatMap(c=>{
        const f=by('country',c),n=summary(current,f).active;
        return scopes('rank',current,f).filter(r=>r.staff).map(r=>[drill(name('country',c),'active',r.sel),r.caption,r.active,pct(r.active,n)]);
      })),t('Доля каждой группы среди работающих своей страны','Share of each level group within each country'));
    const senior=tile('experience',t('Где особенно важна передача опыта?','Where does knowledge transfer matter most?'),
      table([labels.team,metricNames.working,...words('Ср. возраст|59 лет|60+|До года','Mean age|Age 59|60+|Under 1 yr')],scopes('team').filter(r=>r.active).sort((a,b)=>b.senior-a.senior).map(r=>{
        const group=on.filter(j=>j.team===r.v);
        return [drill(r.caption,'active',r.sel),r.active,num(sum(group,'age')/r.active,1),group.filter(j=>j.age===59).length,drill(r.senior,'senior',r.sel),r.novice];
      })),t('Сравни число опытных сотрудников и тех, кто пришёл за последний год','Compare the age profile with hires in the last year'));
    const shown=n=>n>0&&n<5?t('Скрыто','Withheld'):n;
    const retirement=tile('retiring',t('Кому исполнится 60 лет?','Who will turn 60?'),
      table(words('Год|Сейчас|Всего|Стаж 5+ лет','Year|Age now|Total|5+ years’ service'),series(5,i=>{
        const g=on.filter(r=>r.age===59-i);return [date(current).getUTCFullYear()+i+1,59-i,shown(g.length),shown(g.filter(r=>r.service===3).length)];
      })),t('По полному возрасту на дату среза. Группы от 1 до 4 человек скрыты','Based on age at month end. Groups of 1–4 are withheld'));
    const divisions=tile('engaged',t('Работающие по отделениям','Active staff by division'),
      table([labels.division,staffText,metricNames.working,t('За месяц','Change')],scopes('division').map(r=>[drill(r.caption,'people',r.sel),r.staff,r.active,sign(r.active-summary(current-1,r.sel).active)])),
      t('Изменение числа работающих за месяц','Month-on-month change in active staff'));
    return k+columns(graph,vacancy)+waterfallView+strata+columns(pyramidView,countryView)+senior+columns(retirement,divisions);
  }

  const kindLabels=words('Новый приём|Возврат|Переоформление','New hire|Rehire|Re-registration');
  const averageStaff=(last,n,f)=>{
    let peopleDays=0,total=0;
    for(const m of range(last,n)){peopleDays+=summary(m,f).staff*M.days(m);total+=M.days(m)}
    return peopleDays/total;
  };
  function rolling(){
    const rows=scopes('team').map(r=>[r.caption,...window12().map(m=>{
      if(m<2)return '–';
      const a=averageStaff(m,3,r.sel),n=sum(range(m,3).map(p=>summary(p,r.sel)),'quits');
      if(a<20||summary(m,r.sel).staff<5)return '–';
      const v=n*100/a;
      const css=v>=10?'hi2':v>=5?'hi':v>0?'lo1':'mid';
      return drill(num(v,1),'events',r.sel,m,'wf-cell '+css,{months:3});
    })]);
    return tile('rolling',t('Где растёт текучесть?','Where is turnover rising?'),
      table([labels.team,...axis(window12())],rows,'wf-matrix'),
      t('Уходы по своей инициативе за три месяца в % от ССЧ. Порог показа – средняя численность 20 и штат 5 человек на конец периода. Оранжевый от 5%, красный от 10%','Voluntary exits over three months as a share of average headcount. Minimum 20 on average and 5 at month end. Amber from 5%, red from 10%'));
  }
  function movement(){
    const a=summary(),hist=timeline(),n=sum(hist,'joins'),events=window12().map(m=>scope(m).moves.filter(e=>e.kind==='in'));
    const k=kpis('mobility',[
      ['turn',metricNames.turn,pct(a.quits,a.staff),t('По своей инициативе ','Voluntary exits ')+a.quits,'quits'],
      ['joins',hired,a.joins,monthName(current),'joins'],
      ['leaves',left,a.leaves,t('Стаж до 90 дней ','Under 90 days ')+a.early,'leaves'],
      ['net',t('Баланс','Net change'),sign(a.joins-a.leaves),t('Приёмы минус уходы','Hires less exits'),'events']
    ]);
    const flow=tile('flow',t('Как менялся баланс приёмов и уходов?','How did hiring compare with exits?'),
      doubleBars(hist.map(r=>r.joins),hist.map(r=>r.leaves),hired,left,true,'events'),interval()+' / '+t('Баланс за период ','Net change ')+sign(n-sum(hist,'leaves')));
    const hires=tile('hiring',t('Кто приходит в команду?','Who is joining?'),
      stacked(kindLabels.map((s,i)=>[s,events.map(g=>g.filter(e=>e.type===i).length)]),'joins'),
      t('Доля возвратов за год ','Rehire share over 12 months ')+pct(events.flat().filter(e=>e.type===1).length,n));
    const probation=tile('short',t('Доля уходов в первые 90 дней','Exits in the first 90 days'),bars(hist.map(r=>ratio(r.early*100,r.leaves)),{what:'leaves',digits:1,avg:true,color:'orange'}),
      t('В процентах от всех увольнений за месяц. Пунктир показывает среднюю долю','Percentage of all monthly exits. The dashed line marks the monthly mean'));
    const promotions=tile('promotions',t('Повышения за месяц','Promotions this month'),
      rank(scopes('level').map(r=>({...r,value:scope(current,r.sel).moves.filter(e=>e.kind==='up').length})),'up'),
      t('По новому уровню. При повышении с седьмого до шестого учитываем шестой','Grouped by new level. A move from level 7 to 6 counts under level 6'));
    return k+flow+rolling()+columns(hires,probation)+movementBy('movteam','team',t('Движение по подразделениям','Team movements'))+
      columns(movementBy('movdiv','division',t('По отделениям','By division')),movementBy('movgrade','level',t('По уровням','By level')))+promotions;
  }
  const limits=[0,20,40,60,80,100,120,121];
  const bucketName=i=>i===7?t('Свыше 120','Over 120'):i===6?'120':limits[i]+'–'+(limits[i+1]-1);
  const bucketRow=(r,i)=>r.cum>=limits[i]&&r.cum<(limits[i+1]??Infinity);
  const overtimeTitle=t('Часы переработки','Overtime hours'),lostTitle=t('Потеряно часов','Hours lost');
  function loadRank(key,byKey,title,k){
    const absence=k==='absence';
    return tile(key,title,rank(scopes(byKey).map(r=>({...r,value:get(r,k)})),absence?'lost':'ot',metricUnit(k),1),
      absence?t('Доля учтённых часов','Share of recorded hours'):t('Часы на сотрудника','Hours per employee'));
  }
  function overtime(){
    const a=summary(),hist=timeline(),last=summary(current-12),change=a.hours-last.hours;
    const k=kpis('drivers',[
      ['hours',overtimeTitle,num(a.hours),sign(change)+hour+t(' за год',' vs last year'),'ot'],
      ['average',t('Часов на человека','Hours per employee'),num(get(a,'overtime'),1),t('ССЧ ','Avg staff ')+num(a.staff),'ot'],
      ['recipients',t('С переработками','Worked overtime'),num(a.people),pct(a.people,a.staff)+t(' штата',' of staff'),'ot'],
      ['above',t('Свыше 120 ч','Over 120 h'),num(a.above),t('С начала года','Year to date'),'above']
    ]);
    const avg=tile('percap',t('Как менялась нагрузка?','How has workload changed?'),bars(hist.map(r=>get(r,'overtime')),{digits:1,what:'ot',avg:true}),
      t('Часы на человека. Пунктир показывает среднее за 12 месяцев','Hours per employee. The dashed line marks the 12-month mean'));
    const year=tile('beyond',t('Сколько сотрудников превысили 120 часов?','How many staff exceeded 120 hours?'),
      bars(hist.map(r=>r.above),{color:'orange',what:'above',avg:true}),t('Накопленные часы с января каждого года','Hours accumulated since January each year'));
    const warning=tile('warning',t('Кто приближается к 120 часам?','Who is approaching 120 hours?'),
      table([labels.team,...limits.map((v,i)=>bucketName(i))],scopes('team').filter(r=>r.staff).concat([{caption:t('Всего','Total'),sel:filters}]).map(r=>{
        const list=scope(current,r.sel).list;
        return [r.caption,...limits.map((v,i)=>{
          const n=list.filter(p=>bucketRow(p,i)).length;
          return drill(n,'bucket',r.sel,current,'wf-cell '+(!n?'blank':i===7?'hi2':i>=5?'hi':i>=4?'hi1':'lo1'),{bucket:i});
        })];
      }),'wf-matrix'),t('Человек по сумме часов с начала года. Выбери число для проверки состава','People grouped by year-to-date hours. Select a count to view individual records'));
    const mix=tile('paymix',t('Часы по ставке оплаты','Hours by pay multiplier'),
      stacked([[t('×1,5','×1.5'),hist.map(r=>r.first)],['×2',hist.map(r=>r.second)]],'ot'),
      t('Часы с коэффициентом 1,5 или 2 за каждый месяц','Monthly hours at 1.5 or 2 times base pay'));
    const steps=scopes('division').map(r=>({...r,value:r.hours-summary(current-12,r.sel).hours,what:'bridge'}));
    const bridge=tile('bridge',t('Что изменило нагрузку за год?','What drove the year-on-year change?'),
      waterfall({caption:monthName(current-12),value:last.hours,month:current-12},steps,{caption:monthName(current),value:a.hours},'ot'),
      t('Вклад каждого отделения, ч. Общее изменение ','Hours contributed by each division. Total change ')+sign(change)+hour);
    const audit=tile('audit',t('Как сходятся часы по начислениям?','How do the hours reconcile?'),
      table([labels.division,...words('Получатели|Часы ×1,5|Часы ×2|Всего|Расхождение','Recipients|Hours ×1.5|Hours ×2|Total|Difference')],scopes('division').map(r=>
        [drill(r.caption,'ot',r.sel),r.people,num(r.first),num(r.second),num(r.hours),tag(sign(r.first+r.second-r.hours),r.first+r.second===r.hours)])),
      t('Сумму двух тарифных групп сверяем с расчётными часами за месяц','Compare the sum of both pay bands with total monthly overtime'));
    return k+bridge+heat('heat','overtime',t('Нагрузка по подразделениям','Workload by team'))+columns(avg,year)+warning+mix+
      columns(loadRank('loadcountry','country',t('Нагрузка по гражданству','Workload by citizenship'),'overtime'),loadRank('loadgrade','level',t('Нагрузка по уровню','Workload by level'),'overtime'))+audit;
  }
  const lostKeys=['sick','skip','unpaid'],causes=words('Болезнь|Неявки|За свой счёт','Sick leave|No-shows|Unpaid leave');
  function absence(){
    const a=summary(),hist=timeline();
    const k=kpis('lost',[
      ['absent',metricNames.absence,pct(a.absent,a.base),num(a.absent)+hour+t(' из ',' of ')+num(a.base),'lost'],
      ...lostKeys.map((key,i)=>[key,causes[i],num(a[key])+hour,pct(a[key],a.base)+t(' времени',' of time'),key])
    ]);
    const reasons=tile('reasons',t('На что приходятся потери времени?','Which absences account for lost time?'),
      stacked(lostKeys.map((key,i)=>[causes[i],hist.map(r=>ratio(r[key]*100,r.base))]),'lost','%'),
      t('Часы по каждой причине делим на все учтённые часы месяца','Each category as a share of the month’s recorded hours'));
    return k+reasons+heat('absencemap','absence',t('Где потери повторяются?','Where do losses recur?'))+
      loadRank('missing','team',t('Доля отсутствий по подразделениям','Absence by team'),'absence')+
      columns(loadRank('offgrade','level',t('По уровню','By level'),'absence'),loadRank('offcountry','country',t('По гражданству','By citizenship'),'absence'));
  }

  const csvButton=label=>`<button class="wf-link" data-csv>${icon('csv')}${label}</button>`;
  const monthlyData=()=>[[labels.month,staffText,metricNames.working,overtimeTitle,lostTitle,t('Учтено часов','Recorded hours'),hired,left,t('По желанию','Voluntary'),slotsLabel],
    ...timeline().map((r,i)=>[monthName(window12()[i]),r.staff,r.active,r.hours,r.absent,r.base,r.joins,r.leaves,r.quits,r.vacant])];
  function guide(){
    const items=[
      [t('Что здесь можно проверить?','What can I explore?'),t('Воспроизведены восемь разделов рабочего дашборда. Все числа, названия и коды созданы для демонстрации. Расчёты выполняются в браузере','This example recreates the eight sections of a workforce dashboard. All numbers, labels and codes are fictional. All calculations run in your browser')],
      [t('Как работает отбор?','How do filters work?'),t('Месяц завершает ряд из 12 месяцев. Отделение и подразделение действуют во всех разделах. Фильтры кадрового состава относятся к людям и событиям. Смена и профессия задают отбор в сменном задании. Продажи доступны на уровне компании','The selected month ends a 12-month window. Division and team apply across sections. Staff filters cover people and events. Shift and role apply to daily assignments. Sales are reported for the whole company')],
      [t('Что означает код D?','What is a D code?'),t('Это условное место в месячном срезе. Кадровые события и выходы в смену образуют отдельные ряды. Сравнивай группы по месяцам, а карточку используй для проверки одного месяца','Each code represents a slot in a monthly snapshot. Staff events and shift assignments are separate series. Compare groups over time and use a record to check one month')],
      [t('Штат, работающие и ССЧ','Headcount, active staff and average headcount'),t('Из штата вычитаем тех, кто временно отсутствует на конец месяца. Для примера каждый занимает одну ставку весь месяц. Среднесписочная численность (ССЧ) за период равна сумме человеко-дней, делённой на календарные дни','Active staff equal headcount less people on leave at month end. Each demo slot represents one full-time position for that month. Average headcount equals person-days divided by calendar days')],
      [t('Ставки и вакансии','Positions and vacancies'),t('Укомплектованность равна доле занятых ставок в плане. Вакансии учитывают юрлицо, отделение, подразделение, бригаду, уровень и группы персонала и уровней','The fill rate is the share of planned positions occupied. Company, division, team, crew, level, level group and staff group apply to vacancies')],
      [t('Как считать дефицит смены?','How are shift shortages calculated?'),t('Для каждой профессии на участке сравниваем явку с планом отдельно в каждой смене. Складываем положительные разницы между планом и явкой. Дополнительные выходы на других позициях считаем отдельно','Compare attendance with required staffing for each role, team and shift. Add positive gaps to obtain the shortfall. Extra arrivals elsewhere are counted separately')],
      [t('Когда уход попадает в текучесть?','What counts towards turnover?'),t('Добровольные увольнения делим на ССЧ за тот же период. Для удержания сравниваем людей, принятых в один период. Публикуем долю при 20 наблюдениях, достигших срока проверки','Divide voluntary exits by average headcount over the same period. Retention groups hires by start date. Each percentage requires 20 hires with a complete observation window')],
      [t('Какие приёмы считаются возвратами?','What counts as a rehire?'),t('Перерыв от 8 до 365 дней означает возврат, до 7 дней – переоформление. Первый выход и перерыв свыше года относятся к новому приёму','A break of 8 to 365 days counts as a rehire and up to 7 days as a re-registration. First starts and breaks over a year count as new hires')],
      [t('Какие часы складываются?','Which hours are included?'),t('Часы переработки в двух тарифных группах учитываем один раз. Нагрузку за месяц делим на ССЧ. Порог 120 часов относится к сумме с января. Потери времени считаем по трём причинам и делим на все учтённые часы','Count each overtime hour once across both pay bands. Divide hours by average headcount. The 120-hour threshold uses year-to-date hours. Divide lost hours across three causes by total recorded hours')],
      [t('Как читать цвета и прочерки?','How should I read colours and dashes?'),t('Красные оттенки выделяют повышенную нагрузку, потери или текучесть. У работающих зелёный выделяет долю выше средней. Ноль означает измеренное значение. Прочерк появляется при пустой базе или малой группе','Red highlights higher workload, absence or turnover. Green highlights a higher active share. Zero is observed. A dash indicates a missing denominator or a group below the reporting threshold')]
    ];
    const [head,...rows]=monthlyData();
    return tile('terms',t('Как устроены показатели','How to read the metrics'),items.map(([q,a],i)=>`<details ${i?'':'open'}><summary>${q}${icon('down')}</summary><p>${a}</p></details>`).join(''))+
      tile('export',t('Выгрузка за 12 месяцев','12-month export'),csvButton(t('Скачать CSV','Download CSV'))+table(head,rows),t('Текущий отбор. Все строки содержат демонстрационные значения','Current selection. All figures are fictional'));
  }
  function focusLine(){
    if(chartKey!=='overtime')return '';
    const team=scopes('team').filter(r=>r.staff).sort((a,b)=>get(b,'overtime')-get(a,'overtime'))[0];
    if(!team)return '';
    let n=0;
    for(const m of window12().reverse()){
      const v=get(summary(m,team.sel),'overtime');
      if(v===null||v<=get(summary(m,{}),'overtime'))break;
      n++;
    }
    const label=name('team',team.v),own=num(get(team,'overtime'),1),all=num(get(summary(current,{}),'overtime'),1);
    return `<div class="wf-finding"><div><strong>${label}</strong>${own}${per}${t(' при среднем ',' vs company average ')}${all}${n?t('. Выше среднего подряд, мес. ','. Consecutive months above average ')+n:''}</div>
      <button class="wf-link" data-shift-focus="${team.v}">${t('Проверить смены','Check shifts')}${icon('right')}</button></div>`;
  }
  const descriptions={
    overview:t('Выбери показатель и открой ячейку, чтобы увидеть расчёт','Select a metric and open a cell to inspect the numbers'),
    shifts:t('Сравни потребность и фактическую явку по позициям','Compare demand with arrivals for each shift assignment'),
    strategy:t('Сопоставь производительность, текучесть и удержание','Compare productivity, turnover and retention'),
    staff:t('Сопоставь работающих со штатным расписанием','Compare active staff with planned positions'),
    movement:t('Проследи приём, переходы и увольнения','Follow hiring, promotions and exits'),
    overtime:t('Найди источник изменения и проверь часы по сотрудникам','Trace changes to a division and inspect hours by employee'),
    absence:t('Разложи потерянные часы по причинам и подразделениям','Break down lost time by cause and team'),
    guide:t('Проверь формулы и скачай данные своей выборки','Review the calculations and export your selection')
  };
  const views={overview,shifts,strategy,staff,movement,overtime,absence,guide};
  const shownKeys=()=>activeKeys().filter(k=>k in filters);
  const chips=()=>shownKeys().filter(k=>extraKeys().includes(k)).map(k=>`<button data-remove="${k}" aria-label="${t('Снять фильтр','Remove filter')} ${labels[k]}">${labels[k]} / ${name(k,filters[k])}${icon('close')}</button>`).join('');
  function render(){
    signalCache.clear();
    document.title=pages[page]+' | '+heading+' | '+t('Демо','Demo');
    const shift=page==='shifts',shiftQ=M.shiftFields.slice(3).filter(k=>k in filters),personal=M.snapshots.filter(k=>k in filters&&!M.shiftFields.includes(k));
    const pending=shift?personal:shiftQ;
    const hint=pending.length?shift?t('Смены рассчитаны по позициям. Кадровые фильтры сохранены для остальных разделов','Shifts use positions. Your staff filters are saved for the other sections'):t('Фильтры смен действуют в разделе «Смены»','Shift filters apply within Shift coverage'):'';
    const extra=chips();
    const noRows=shift?!slotData().length:!summary().staff;
    for(const b of document.querySelectorAll('.wf-nav [data-page]')){
      if(b.dataset.page===page)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');
    }
    $('#wf-section').value=page;
    $('.wf-mobile svg').outerHTML=icon(page);
    $('.wf-heading h1').textContent=heading;
    $('#wf-filters').innerHTML=`<div class="wf-controls ${shift?'is-shift':''}">
      ${select('month',filters)}${shift?select('day',filters):''}${select('division',filters)}${select('team',filters)}
      <button data-filters class="wf-btn">${icon('filters')}${t('Фильтры','Filters')}${extra?`<b>${extraKeys().filter(k=>k in filters).length}</b>`:''}</button>
      <button data-reset class="wf-reset" title="${t('Сбросить фильтры','Reset filters')}">${icon('reset')}${t('Сбросить','Reset')}</button></div>${extra?`<div class="wf-chips">${extra}</div>`:''}
      ${hint?`<p class="wf-hint">${hint}</p>`:''}
      ${noRows?`<p class="wf-empty" role="status">${shift?t('Выборка смен пуста','No shift assignments match'):t('Выборка сотрудников пуста','No staff match')}. ${empty}</p>`:''}`;
    report.innerHTML=`<div class="wf-caption"><h2>${pages[page]}</h2><span>${descriptions[page]}</span></div>`+views[page]();
    report.dataset.current=page;
    if(page==='overview')$('[data-widget=teams]').insertAdjacentHTML('beforeend',focusLine()+unitSummary());
    const total=shift?M.shiftSummary(slotData()).need:summary().staff;
    $('#wf-live').textContent=pages[page]+', '+monthName(current)+', '+(shift?t('план ','required '):t('в штате ','headcount '))+total;
    if(card||fromHome){
      try{sessionStorage.setItem('hr:filters:'+origin,selection().toString())}catch(_){/* Storage is optional. */}
    }
    langs.forEach((a,i)=>a.href=address(langURL[i]));
    if(!file&&location.href!==address(location.href))history.replaceState(null,'',address(location.href));
    for(const table of report.querySelectorAll('.wf-matrix')){
      const cells=table.querySelectorAll('.wf-cell');
      for(const b of cells)b.tabIndex=-1;
      if(cells.length)(table.rows[1].querySelector('td:last-child button')||cells[0]).tabIndex=0;
    }
    for(const node of report.querySelectorAll('.wf-bars,.wf-pair,.wf-stack,.wf-falls,.wf-matrix'))node.parentElement.scrollLeft=node.parentElement.scrollWidth;
  }
  function go(k){
    page=k;render();
    window.scrollTo(0,0);
  }
  function control(el,f){
    const k=el.dataset.key;
    if(el.value==='')delete f[k];else f[k]=Number(el.value);
    clean(f);
  }
  let draft={},previousFocus;
  const modalHead=(title,sub='')=>`<div class="wf-modal-head"><div><h2 id="wf-dialog-title">${title}</h2><p>${sub}</p></div><button data-close aria-label="${t('Закрыть','Close')}">${icon('close')}</button></div>`;
  function show(content){
    dialog.innerHTML=content;
    if(!dialog.open){previousFocus=document.activeElement;dialog.showModal()}
    dialog.scrollTop=0;
  }
  function filterValues(){
    return extraKeys().map(k=>select(k,draft)).join('');
  }
  function filterPanel(){
    draft={...filters};
    show(modalHead(t('Дополнительные фильтры','More filters'),page==='shifts'?t('Отбор по сменным позициям','Filter shift assignments'):t('Отбор сотрудников и кадровых событий','Filter employees and staff events'))+
      `<div class="wf-form">${filterValues()}</div><div class="wf-modal-foot">
      <button class="wf-reset" data-clear>${t('Очистить','Clear')}</button>
      <button class="wf-btn" data-apply>${t('Применить','Apply')}</button></div>`);
  }

  const code=id=>'D-'+String(id).padStart(3,'0');
  const labelCode=t('Демо-код','Demo ID'),yearHours=t('С января','Year to date');
  const moveTitle={joins:hired,leaves:left,events:pages.movement,quits:t('Уходы по своей инициативе','Voluntary exits'),up:t('Повышения','Promotions')};
  const yearNames={joinYear:'joins',exitYear:'leaves',allYear:'events',quitYear:'quits'};
  const titles={...moveTitle,monthlyStaff:t('Численность по месяцам','Monthly headcount'),people:t('Состав штата','Staff roster'),active:t('Работающие','Active staff'),away:t('Временно отсутствуют','On leave'),senior:t('Сотрудники от 60 лет','Staff aged 60+'),
    ot:metricNames.overtime,above:t('Свыше 120 часов','Over 120 hours'),bucket:yearHours,open:slotsLabel,lost:metricNames.absence,
    sick:causes[0],skip:causes[1],unpaid:causes[2],sales:t('Продажи на сотрудника','Sales per employee'),bridge:t('Изменение нагрузки','Change in workload'),
    shift:t('Позиции смены','Shift assignments'),extra:t('Выходы сверх плана','Extra assignments'),shortage:t('Дефицит по позициям','Unfilled assignments')};
  const eventType=r=>r.kind==='in'?kindLabels[r.type]:r.kind==='up'?t('Повышение','Promotion'):r.own?t('По желанию','Voluntary'):t('Другой уход','Other exit');
  const equals=(a,b,c)=>a+' / '+b+' = '+c;
  const noteFilter=(q,ks)=>ks.filter(k=>k in q).map(k=>name(k,q[k])).join(' / ');
  const codeBtn=p=>`<button data-person="${p.id}">${code(p.id)}${icon('right')}</button>`;
  const sliceSize=8;
  let detail,index,needle,selectedId;
  function rowsOf(d){
    const {m,f,bucket,teams}=d,what=yearNames[d.what]||d.what,n=d.months||(yearNames[d.what]?12:1);
    const {summary:a,list:members,open}=scope(m,f);
    const data={title:titles[what],m,sub:(n>1?monthName(m-n+1)+' – ':'')+monthName(m),f,n,what};
    if(['shift','shortage','extra'].includes(what)){
      const selected=M.pick(f,M.shiftFields);
      const positions=M.filter(M.positions(m,day),selected).sort((a,b)=>b.deficit-a.deficit);
      const s=M.shiftSummary(positions),bad=what==='shortage',g=bad?positions.filter(r=>r.deficit):what==='extra'?positions.filter(r=>r.extra):positions;
      return {...data,sub:name('day',day),f:selected,
        formula:num(s.filled)+t(' из ',' of ')+s.need+t(' закрыто. Дефицит ',' filled. Shortfall ')+s.deficit+t(', сверх плана ',', extra ')+s.extra,
        header:[shHeader[0],...shHeader.slice(1,6),labels.status],data:g.map(r=>[shiftTitle(r),r.deficit,r.actual,r.need,r.planned,r.extra,name('status',r.status)])};
    }
    if(what==='open'){
      const g=teams?open.filter(r=>teams.includes(r.team)):open;
      return {...data,f:M.pick(f,M.slots),formula:t('Открытых ставок ','Open positions ')+g.length,
        header:[labels.team,labels.role,labels.level,labels.crew],data:g.map(r=>[name('team',r.team),name('role',r.role),r.level,name('crew',r.crew)])};
    }
    if(what==='monthlyStaff'){
      const months=range(m,12).map(j=>summary(j,f));
      return {...data,sub:interval(),formula:t('Средний штат за 12 месяцев ','Average headcount over 12 months ')+equals(num(sum(months,'staff')),12,num(sum(months,'staff')/12,1)),
        header:[labels.month,staffText,metricNames.working,hired,left],data:months.map((r,i)=>[monthName(m-11+i),r.staff,r.active,r.joins,r.leaves])};
    }
    if(what==='sales'||what==='bridge'){
      const g=what==='sales',ms=g?window12():[m-12,m];
      const result=g?equals(num(a.tons)+t(' т',' t'),num(a.staff),num(a.tons/a.staff,1)+t(' т/чел.',' t/person')):sign(a.hours-summary(m-12,f).hours)+hour;
      return {...data,formula:result,header:g?[labels.month,t('Продажи, т','Sales, tonnes'),staffText,t('Тонн на человека','Tonnes per employee')]:[labels.month,labels.division,overtimeTitle],
        data:ms.map(i=>{const r=summary(i,f);return g?[monthName(i),r.tons,r.staff,num(r.tons/r.staff,1)]:[monthName(i),name('division',f.division),r.hours]})};
    }
    if(what in moveTitle){
      const events=range(m,n).flatMap(j=>scope(j,f).moves),pick={joins:r=>r.kind==='in',leaves:r=>r.kind==='out',up:r=>r.kind==='up',quits:r=>r.own,events:r=>r.kind!=='up'};
      const g=events.filter(pick[what]),avg=averageStaff(m,n,f),q=events.filter(r=>r.own).length;
      const outs=events.filter(r=>r.kind==='out'),starts=events.filter(r=>r.kind==='in').length;
      const formula=what==='up'?t('Повышений ','Promotions ')+g.length:what==='joins'?t('Приёмов ','Hires ')+g.length:what==='leaves'?t('Стаж до 90 дней ','Under 90 days ')+equals(outs.filter(r=>r.early).length,outs.length,pct(outs.filter(r=>r.early).length,outs.length)):
        (what==='events'?t('Баланс ','Net ')+sign(starts-outs.length)+'. ':'')+t('Текучесть ','Turnover ')+equals(q,num(avg,1),pct(q,avg));
      return {...data,formula,header:[labels.month,labels.team,t('Событие','Event'),labels.role,t('Статус','Status')],data:g.map(r=>[monthName(r.month),name('team',r.team),eventType(r),name('role',r.role),r.kind==='out'?(r.early?t('До 90 дней','Under 90 days'):t('90+ дней','90+ days')):name('level',r.level)])};
    }
    const test={people:()=>true,active:r=>r.active,away:r=>!r.active,senior:r=>r.active&&r.age>=60,ot:r=>r.h>0,above:r=>r.cum>120,bucket:r=>bucketRow(r,bucket),lost:r=>r.lost>0};
    const loss=what==='lost'||lostKeys.includes(what),ot=['ot','above','bucket'].includes(what);
    const metric=loss?what:what==='ot'?'h':ot?'cum':'active';
    const g=members.filter(test[what]||(r=>r[metric]>0)).sort((x,y)=>y[metric]-x[metric]||x.id-y.id);
    const formula=loss?equals(num(sum(g,metric))+hour,num(a.base)+hour,pct(sum(g,metric),a.base)):
      what==='ot'?equals(num(a.hours)+hour,num(a.staff),num(get(a,'overtime'),1)+per):
      ot?(what==='bucket'?bucketName(bucket)+hour+' / ':'')+t('Человек ','People ')+g.length:
      what==='senior'?t('От 60 лет ','Age 60+ ')+a.senior:t('Работают ','Active ')+equals(num(a.active),num(a.staff),pct(a.active,a.staff));
    const columns=loss?
      [['lost',t('Потери, ч','Lost, h')],...lostKeys.map((k,i)=>[k,causes[i]])]:
      ot?[['h',t('За месяц, ч','Month, h')],['cum',t('С января, ч','YTD, h')],['first',t('Часы ×1,5','Hours ×1.5')],['second',t('Часы ×2','Hours ×2')]]:
      [['reason',t('Статус','Status')],['role',labels.role],['age',labels.age]];
    const selected=columns.findIndex(([k])=>k===(what==='senior'?'age':metric));
    if(selected>0)columns.unshift(...columns.splice(selected,1));
    columns.splice(2,0,['team',labels.team]);
    return {...data,formula,people:g,header:[labelCode,...columns.map(([,title])=>title)],
      data:g.map(r=>[code(r.id),...columns.map(([k])=>k==='second'?r.h-r.first:list[k]?name(k,r[k]):r[k])])};
  }
  function searchRows(){
    const indexes=detail.data.map((r,i)=>i).filter(i=>!needle||detail.data[i].join(' ').toLocaleLowerCase(locale).includes(needle));
    return indexes;
  }
  function fillTable(){
    const where=searchRows(),n=where.length;
    index=Math.max(0,Math.min(index,Math.ceil(n/sliceSize)-1));
    const a=index*sliceSize,b=Math.min(n,a+sliceSize);
    const rows=where.slice(a,b).map(i=>detail.people?[codeBtn(detail.people[i]),...detail.data[i].slice(1)]:detail.data[i]);
    $('#wf-data').innerHTML=rows.length?table(detail.header,rows):`<p class="wf-nothing">${t('Записей в выборке 0. Измени запрос или фильтр','0 records. Try another search or filter')}</p>`;
    $('#wf-count').textContent=(n?(a+1)+'–'+b+' / ':'')+num(n);
    $('[data-prev]').disabled=index===0;$('[data-next]').disabled=b>=n;
    $('.wf-dialog [data-csv]').disabled=!n;
  }
  function detailView(){
    const d=detail,scopeNote=noteFilter(d.f,['shift','shortage','extra'].includes(d.what)?M.shiftFields:M.snapshots);
    const jump=monthRange.includes(d.m)&&!['bridge','sales','open'].includes(d.what)&&(d.m!==current||activeKeys().some(k=>d.f[k]!==filters[k]));
    show(modalHead(d.title,d.sub+(scopeNote?' / '+scopeNote:''))+
      `<div class="wf-modal-body"><div class="wf-formula">${d.formula}</div>
      <div class="wf-search"><label>${icon('search')}<input id="wf-find" type="search" autocomplete="off" aria-label="${t('Поиск в таблице','Search this table')}" placeholder="${d.people?t('Код или подразделение','ID or team'):t('Поиск по строкам','Search rows')}"></label>${csvButton('CSV')}</div>
      <div id="wf-data"></div><div class="wf-pager"><span id="wf-count" role="status"></span>
      <button data-prev aria-label="${t('Предыдущие строки','Previous rows')}">${icon('back')}</button><button data-next aria-label="${t('Следующие строки','Next rows')}">${icon('right')}</button></div>
      <p class="wf-note">${t('Все сведения вымышлены. Поиск меняет список и выгрузку','All records are fictional. Search filters the list and the export')}</p>
      ${jump?`<button class="wf-btn" data-use>${t('Применить этот отбор','Apply this selection')}</button>`:''}</div>`);
    $('#wf-find').value=needle;
    fillTable();
  }
  function personView(id){
    const p=detail.people.find(r=>r.id===id);
    const item=(k,v)=>`<div><dt>${k}</dt><dd>${v}</dd></div>`;
    show(modalHead(code(id),monthName(detail.m)+' / '+name('team',p.team))+
      `<div class="wf-modal-body"><button class="wf-action" data-return>${icon('back')}${t('К списку','Back to records')}</button>
      <div class="wf-person"><h3>${name('role',p.role)}</h3><span>${name('crew',p.crew)} / ${name('level',p.level)}</span>${tag(name('reason',p.reason),p.active)}</div>
      <dl class="wf-profile">${item(overtimeTitle,num(p.h)+hour)}${item(yearHours,num(p.cum)+hour)}
      ${item(t('Ставка ×1,5','Rate ×1.5'),p.first+hour)}${item(t('Ставка ×2','Rate ×2'),(p.h-p.first)+hour)}
      ${item(lostTitle,p.lost+hour)}${item(metricNames.absence,pct(p.lost,p.base))}
      ${item(causes[0],p.sick+hour)}${item(causes[1],p.skip+hour)}${item(causes[2],p.unpaid+hour)}${item(labels.service,name('service',p.service))}</dl>
      <p class="wf-note">${t('Код обозначает вымышленную запись за один месяц','This code represents one fictional monthly record')}</p></div>`);
  }
  function download(rows){
    const safe=v=>'"'+String(v).replaceAll('"','""')+'"';
    const csv=rows.map(row=>row.map(safe).join(en?',':';')).join('\r\n');
    const blob=new Blob(['\uFEFF',csv],{type:'text/csv;charset=utf-8'});
    const a=document.createElement('a');
    a.href=URL.createObjectURL(blob);a.download='workforce-demo-'+(dialog.open?detail.what:page)+'-'+md(dialog.open?detail.m:current)+'.csv';
    document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(a.href),10000);
  }
  story.addEventListener('keydown',e=>{
    const b=e.target.closest('.wf-cell');
    if(!b||!['ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;
    const table=b.closest('table'),y=b.parentElement.parentElement.rowIndex,x=b.parentElement.cellIndex;
    const row=table.rows[y],step=['ArrowDown','ArrowRight','Home'].includes(e.key)?1:-1;
    let j=e.key==='Home'?1:e.key==='End'?row.cells.length-1:x,i=y;
    e.preventDefault();
    while(table.rows[i]?.cells[j]){
      if(e.key==='ArrowLeft'||e.key==='ArrowRight')j+=step;
      else if(e.key==='ArrowUp'||e.key==='ArrowDown')i+=step;
      const next=table.rows[i]?.cells[j]?.querySelector('button');
      if(next){b.tabIndex=-1;next.tabIndex=0;next.focus();return}
      if(e.key==='Home'||e.key==='End')j+=step;
    }
  });
  story.addEventListener('change',e=>{
    const el=e.target,k=el.dataset.key;
    if(el.id==='wf-section'){go(el.value);return}
    if(!k)return;
    if(k==='month'){
      const last=day===M.days(current);current=Number(el.value);
      day=last?M.days(current):Math.min(day,M.days(current));clean(filters);
    }else if(k==='day'){day=Number(el.value);clean(filters)}
    else control(el,filters);
    render();$('#wf-'+k).focus({preventScroll:true});
  });
  story.addEventListener('click',e=>{
    const b=e.target.closest('button');
    if(!b)return;
    const d=b.dataset;
    if('page' in d){go(d.page);return}
    if('shiftFocus' in d){
      filters=M.pick(filters,M.snapshots);filters.team=Number(d.shiftFocus);
      go('shifts');return;
    }
    if('measure' in d){chartKey=d.measure;render();$('[data-measure="'+chartKey+'"]').focus({preventScroll:true});return}
    if('remove' in d){delete filters[d.remove];render();return}
    if('reset' in d){filters={};current=23;day=M.days(current);chartKey='overtime';render();return}
    if('filters' in d){filterPanel();return}
    if('drill' in d){detail=rowsOf(from(d.drill));needle='';index=0;detailView();return}
    if('csv' in d)download(page==='overview'?teamData():monthlyData());
  });
  dialog.addEventListener('close',()=>{if(previousFocus?.isConnected)previousFocus.focus({preventScroll:true})});
  dialog.addEventListener('input',e=>{
    if(e.target.id!=='wf-find')return;
    needle=e.target.value.trim().toLocaleLowerCase(locale);index=0;fillTable();
  });
  dialog.addEventListener('change',e=>{
    const id=e.target.id;
    if(!e.target.dataset.key)return;
    control(e.target,draft);
    $('.wf-form').innerHTML=filterValues();$('#'+id).focus({preventScroll:true});
  });
  dialog.addEventListener('click',e=>{
    if(e.target===dialog){
      const r=dialog.getBoundingClientRect();
      if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();
      return;
    }
    const b=e.target.closest('button');if(!b)return;
    const d=b.dataset;
    if('close' in d){dialog.close();return}
    if('clear' in d){draft={...filters};for(const k of extraKeys())delete draft[k];$('.wf-form').innerHTML=filterValues();return}
    if('apply' in d){filters=draft;dialog.close();render();$('[data-filters]').focus({preventScroll:true});return}
    if('use' in d){
      if(current!==detail.m){current=detail.m;day=M.days(current)}
      filters={...M.pick(filters,keys.filter(k=>!activeKeys().includes(k))),...M.pick(detail.f,activeKeys())};
      clean(filters);dialog.close();go(page);return;
    }
    if('prev' in d||'next' in d){index+='prev' in d?-1:1;fillTable();return}
    if('person' in d){selectedId=Number(d.person);personView(selectedId);$('[data-return]').focus({preventScroll:true});return}
    if('return' in d){detailView();$('[data-person="'+selectedId+'"]').focus();return}
    if('csv' in d)download([detail.header,...searchRows().map(i=>detail.data[i])]);
  });
  render();
  if(source==='signals'&&page==='overview')requestAnimationFrame(()=>$('[data-widget=history]').scrollIntoView());
}
