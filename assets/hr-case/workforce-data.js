/* Synthetic inputs for the public case. Dates 0..23 are Dec 2022 .. Nov 2024.
   Snapshots, staffing events and shift positions are separate statistical series.
   The stable key is a demo slot, not a personnel number. */
function workforceModel(){
  'use strict';
  const sequence=(n,fn)=>Array.from({length:n},(_,i)=>fn(i));
  const teams=sequence(12,i=>i);
  const calendar=m=>new Date(Date.UTC(2022,11+m,1));
  const days=m=>new Date(Date.UTC(2022,12+m,0)).getUTCDate();
  const sum=(xs,field)=>xs.reduce((s,r)=>s+r[field],0);
  const split=(count,n,i)=>Math.floor(count/n)+(i<count%n?1:0);
  const filter=(rows,f)=>{const pairs=Object.entries(f);return rows.filter(r=>pairs.every(([k,v])=>v===undefined||r[k]===v))};
  const snapshots=['org','division','team','crew','role','level','rank','group','age','band','service','sex','country','year'];
  const slots=['org','division','team','crew','rank','level','group'];
  const shiftFields=['org','division','team','shiftTeam','shift','job','status'];
  const pick=(f,keys)=>Object.fromEntries(keys.filter(k=>f[k]!==undefined).map(k=>[k,f[k]]));
  const head=[916,905,899,918,923,931,925,920,908,912,906,900];
  const pastHead=[884,892,871,881,874,895,902,897,889,892,904,910];
  const staff=[76,75,74,78,79,77,73,71,74,73,76,74];
  const holes=[8,7,6,4,4,3,3,2,2,2,1,0];
  const exits=[18,21,24,16,15,12,10,14,12,16,15,14];
  const other=[4,5,7,3,6,6,6,5,8,6,5,6];
  const entries=[18,24,24,19,26,21,24,21,20,19,21,17];
  const short=[5,7,8,4,6,4,4,4,3,4,3,2];
  const absence=[6.7,7.1,7.5,6.2,5.9,5.7,6.4,6.6,6.8,6.4,6.7,7.0];
  const loss=[7.8,8.2,9.2,6.2,6.7,5.7,7.1,6.5,6.8,6.9,6.4,6.5];
  const tons=[2720,2630,2820,2980,3140,3240,2970,3190,3430,3320,3400,3552];
  const people=[235,214,220,241,245,230,252,239,254,248,255,264];
  const overtime=[
    [340,320,380,520,490,580,630,610,720,770,840,890],
    [315,380,430,460,455,470,560,630,600,620,740,790],
    [310,290,300,470,440,370,410,470,520,490,540,600],
    [620,560,550,480,520,440,430,415,350,410,340,380],
    [540,420,460,390,400,480,420,330,410,300,320,300],
    [460,510,430,390,320,285,240,240,260,235,240,220],
    [390,340,390,430,470,400,395,450,470,510,490,510],
    [315,380,390,355,315,390,380,450,510,415,430,470],
    [355,355,310,370,390,450,540,505,460,395,390,460],
    [370,310,240,350,380,310,280,280,275,250,265,300],
    [260,310,295,310,260,250,215,200,210,210,205,200],
    [300,280,255,190,175,170,205,150,185,165,155,160]
  ];
  const byMonth=(total,columns,seed)=>{ // Match both margins, with a different mix each month.
    const left=columns.slice();
    return total.map((n,m)=>{
      const result=columns.map(()=>0);
      for(let j=0;j<n;j++){
        const weights=left.map((x,i)=>x?x*(1+((seed+7*j+5*i+3*m)%13)/11):0);
        const k=weights.indexOf(Math.max(...weights));
        result[k]++;left[k]--;
      }
      return result;
    });
  };
  const perUnit=(values,quarter,seed,annual)=>[
    ...byMonth(values.slice(0,9),annual?annual.map((v,i)=>v-quarter[i]):teams.map(i=>split(values.slice(0,9).reduce((a,b)=>a+b),12,i)),seed),
    ...byMonth(values.slice(9),quarter,seed+7)
  ];
  const quitMap=perUnit(exits,[7,6,6,4,4,4,3,3,3,2,2,1],11,[30,25,24,16,15,14,13,12,11,10,9,8]);
  const latestQuits=[2,2,2,1,1,1,1,1,1,1,0,1];
  const restQuits=teams.map(i=>quitMap.slice(9).reduce((s,r)=>s+r[i],0)-latestQuits[i]);
  quitMap.splice(9,3,...byMonth(exits.slice(9,11),restQuits,14),latestQuits);
  const inMap=perUnit(entries,[5,4,6,4,6,5,6,4,7,4,3,3],13);
  const outMap=perUnit(other,[2,2,2,1,2,1,1,1,1,2,1,1],2);
  // A small fixed roster keeps the public heatmaps, turnover, age and capacity views reproducible.
  const months=[],events=[],vacancies=[];
  const jobs=(team,idx)=>{
    const division=Math.floor(team/3),level=division<2?[7,6,7,6,5,6,7,4][idx%8]:[5,4,5,4,3,5,4,3][idx%8];
    return {org:division<2?0:1,division,team,crew:Math.floor(idx/2)%2,role:division*2+idx%2,
      group:level>=6?0:level>=4?1:2,rank:level>=6?0:1,level};
  };
  const profiles=teams.map(t=>sequence(80,j=>{
    const i=80*t+j,key=(i*173+29)%960;
    const pos=j<staff[t]?staff.slice(0,t).reduce((a,n)=>a+n,0)+j:900+(i%60);
    const v=(pos*47+11)%900,band=[168,436,676,800,900].findIndex(x=>v<x);
    const sex=v-[0,168,436,676,800][band] < [92,163,128,68,56][band]?0:1;
    const age=[22,30,40,50,60][band]+(key%(band===0?8:band===4?7:10));
    const tenure=pos<900&&((pos*73+43)%900)<191?key%12:12+((i*13+2)%Math.min(156,(age-20)*12));
    return {id:i+1,...jobs(t,j),sex,country:key%10<7?0:key%10<9?1:2,age,tenure};
  }));
  function person(base,m){
    const age=base.age-Math.floor((23-m+base.id%12)/12);
    const serviceMonths=Math.min((age-18)*12,(base.tenure+180+m-23)%180);
    return {...base,age,band:age<30?0:age<40?1:age<50?2:age<60?3:4,
      serviceMonths,service:serviceMonths<12?0:serviceMonths<36?1:serviceMonths<60?2:3,
      year:calendar(m-serviceMonths).getUTCFullYear()};
  }
  for(let m=0;m<24;m++){
    const mo=m%12,cal=(mo+11)%12+1,recent=m>=12;
    const active=recent?head[mo]:pastHead[mo],monthRows=[],empty=[];
    let missing=0,incoming=0,outgoing=0,allocated=0,occupied=0,divisionGap=0;
    for(const t of teams){
      const on=m===23?staff[t]:m===22?split([229,235,219,223][Math.floor(t/3)],3,t%3):split(active,12,(t+mo)%12);
      const total=recent?overtime[t][mo]:[320,540,360,300][Math.floor(t/3)]+(11-mo)*(((t+mo)%5-2)*7);
      if(t%3===0)divisionGap=0;
      const unit=profiles[t].map((p,j)=>{
        const absent=j>=on;
        let reason=0;
        const row=person(p,m);
        if(absent){
          const div=p.division;
          const care=m===23?[9,4,8,8][div]:Math.min(29,960-active-10);
          const school=care+(m===23?[2,1,2,1][div]:6);
          const other=school+(m===23?[1,0,1,0][div]:2);
          const index=m===23?divisionGap++:missing++;
          reason=index<care?1:index<school?2:index<other?3:4;
        }else if(recent){
          // Generate separate month-end compositions, not a reconstruction of employment histories.
          const ageOrder=(occupied*47+11)%active;
          const senior=ageOrder>=active-(111-mo),starter=(occupied*73+43)%active<169+2*mo;
          if(senior!== (row.age>=60))row.age=senior?60+row.id%7:50+row.id%10;
          row.band=row.age<30?0:row.age<40?1:row.age<50?2:row.age<60?3:4;
          row.serviceMonths=starter?row.id%12:Math.max(row.serviceMonths,12);
          row.service=row.serviceMonths<12?0:row.serviceMonths<36?1:row.serviceMonths<60?2:3;
          row.year=calendar(m-row.serviceMonths).getUTCFullYear();
          occupied++;
        }
        return {...row,active:absent?0:1,reason,h:0,base:160,cum:cal===1||m===0?0:months[m-1][p.id-1].cum};
      });
      const needed=split(recent?people[mo]:240,12,(t+mo)%12);
      const threshold=[3,5,12,14,18,24];
      let rest=total;
      for(let j=0;j<4;j++){
        const k=j*12+t;
        const goal=recent&&mo>0?(k<24?6+threshold.findIndex(z=>z>k):12):k<17?9+k%3:12;
        const h=cal<=goal?Math.floor(125*cal/goal)-Math.floor(125*(cal-1)/goal):5;
        unit[j].h=h;rest-=h;
        if(!m)unit[j].cum=125-h;
      }
      const chosen=unit.slice(4,on).sort((a,b)=>a.cum-b.cum||((a.id*31+m*3)%79)-((b.id*31+m*3)%79)).slice(0,needed-4);
      chosen.forEach((v,j)=>v.h=split(rest,chosen.length,j));
      let rate=loss[t]+(recent?absence[mo]-7:-0.8)+(mo===11?0:[.1,-.1,.2,-.2,0,0][(t+mo)%6]);
      const hours=Math.round(128*rate)-(t===11&&mo===11?1:0);
      const skipped=split(461,12,t),leave=64;
      let done=allocated;
      unit.forEach((r,j)=>{
        const sickKey=(j*31+mo*17+t*5)%80,skipKey=(j*13+t+m*3)%80;
        r.sick=sickKey<22?split(hours-skipped-leave,22,sickKey):0;
        r.skip=skipKey<5?split(skipped,5,skipKey):0;
        r.unpaid=(skipKey>=6&&skipKey<14)?8:0;
        r.lost=r.sick+r.skip+r.unpaid;
        r.cum+=r.h;
        r.first=Math.round(.55*(done+r.h))-Math.round(.55*done);
        done+=r.h;
      });
      allocated=done;
      monthRows.push(...unit);
      const open=mo===11&&recent?holes[t]:Math.max(0,holes[t]+(mo+t*7)%4-2);
      for(let k=0;k<open;k++)empty.push(jobs(t,(k+mo*7)%80));
      const ins=recent?inMap[mo][t]:split(24,12,t);
      const quits=recent?quitMap[mo][t]:split(16,12,t);
      const nout=recent?outMap[mo][t]:split(5,12,t);
      for(let j=0;j<ins;j++){
        const k=incoming++,person=unit[(m*13+7*j+3*t)%on];
        const order=(k+mo) % (recent?entries[mo]:24);
        const stay=order<1?0:order<2+mo%3?2:order<3+mo%3?5:order<5+(m+1)%3?10:24;
        events.push({...person,month:m,year:calendar(m).getUTCFullYear(),serviceMonths:0,service:0,kind:'in',type:k===0?2:k<4?1:0,stay});
      }
      for(let j=0;j<quits+nout;j++){
        const early=(outgoing++ + mo)%(recent?exits[mo]+other[mo]:21)<short[mo];
        const p=unit[(m*5+11*j+t*3+33)%80];
        const serviceMonths=early?(m+j)%3:Math.max(p.serviceMonths,3);
        events.push({...p,month:m,kind:'out',own:j<quits,early,serviceMonths,
          service:serviceMonths<12?0:serviceMonths<36?1:serviceMonths<60?2:3,
          year:calendar(m-serviceMonths).getUTCFullYear()});
      }
      if((m+t)%3===0)events.push({...unit.find(r=>r.level<7),month:m,kind:'up'});
    }
    months.push(monthRows);vacancies.push(empty);
  }
  function reduce(list,m,open=[],moves=[]){
    const hours=sum(list,'h'),first=sum(list,'first'),staff=list.length;
    return {staff,active:sum(list,'active'),base:sum(list,'base'),absent:sum(list,'lost'),
      sick:sum(list,'sick'),skip:sum(list,'skip'),unpaid:sum(list,'unpaid'),
      hours,first,second:hours-first,people:list.filter(r=>r.h>0).length,
      above:list.filter(r=>r.cum>120).length,near:list.filter(r=>r.cum>=100&&r.cum<=120).length,
      vacant:open.length,joins:moves.filter(r=>r.kind==='in').length,leaves:moves.filter(r=>r.kind==='out').length,
      quits:moves.filter(r=>r.own).length,early:moves.filter(r=>r.early).length,
      novice:list.filter(r=>r.active&&r.service===0).length,senior:list.filter(r=>r.active&&r.age>=60).length,
      tons:m>=12?tons[m-12]:Math.round(tons[m]*.785)};
  }
  function matching(m,f){
    const full=pick(f,snapshots),jobs=pick(f,slots);
    const list=filter(months[m],full),moves=filter(events.filter(r=>r.month===m),full);
    const assigned=filter(months[m],jobs),open=filter(vacancies[m],jobs);
    return {list,moves,assigned,open,summary:reduce(list,m,open,moves)};
  }
  function summary(m,f){return matching(m,f).summary}
  function positions(m,day){
    const records=[],anchor=m===23&&day===30;
    for(const team of teams){
      for(const shift of [0,1]){
        const n=(team*11+day*7+shift*13+m*3)%23;
        const unfilled=anchor?(!shift?[2,1,1][team]||0:0):n%6===0?1:0;
        const delta=anchor?(team<3?(shift?-1:team-4):shift&&team<5?2:0):(n===1||n===8?1:n%4===0?-2:n%5===0?-1:0);
        const substitute=anchor?(shift?+([0,3,4].includes(team)):+(team<2)):+(n%7===1);
        for(let i=0;i<2;i++){
          const base=jobs(team,i),need=i?4:6;
          const missing=split(unfilled,2,i),diff=Math.sign(delta)*split(Math.abs(delta),2,i);
          const planned=need-missing,actual=need+diff;
          const cover=i?0:substitute;
          const other=Math.max(0,actual-planned-cover)+(anchor&&team===0&&!shift&&i===1?1:0);
          const missed=planned-actual+cover+other;
          records.push({...base,month:m,day,shift,job:base.role,shiftTeam:team,need,planned,missed,cover,other,actual,
            deficit:Math.max(0,need-actual),extra:Math.max(0,actual-need),status:!anchor&&(day+team*4+shift*2+i)%17===0?1:0});
        }
      }
    }
    return records;
  }
  function shiftSummary(rows){
    const fields=['need','planned','missed','cover','other','actual','deficit','extra'];
    const r=Object.fromEntries(fields.map(k=>[k,sum(rows,k)]));
    return {...r,filled:r.need-r.deficit,review:sum(rows,'status')};
  }
  return {calendar,days,teams,months,events,vacancies,slots,snapshots,shiftFields,filter,pick,reduce,summary,matching,positions,shiftSummary};
}
if(typeof module!=='undefined')module.exports=workforceModel;
