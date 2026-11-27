/* sample players and role templates, shared with Build your own */
window.TKD=(()=>{
const M=['Goals','Shots','Key passes','Assists','Dribbles','Prog. carries','Pass acc.','Duels won','Aerials won','Pressures'];
const T=[
 ['Inverted Winger','Wide',{4:22,2:20,3:18,6:10,1:8,7:8,5:8,9:6}],
 ['Inside Forward','Wide',{0:22,1:20,4:18,2:12,5:12,3:8,9:8}],
 ['Touchline Winger','Wide',{4:24,5:20,3:18,2:16,7:10,9:6,6:6}],
 ['Pressing Winger','Wide',{9:24,7:18,4:14,2:14,3:12,5:10,0:8}],
 ['Wide Forward','Wide',{0:24,1:18,4:16,5:14,3:10,7:10,9:8}],
 ['Creative 10','Through the middle',{2:26,3:20,6:18,4:14,5:12,1:10}],
 ['Pressing Ten','Through the middle',{9:26,2:18,7:14,6:14,3:14,5:14}],
 ['Shadow Striker','Through the middle',{0:24,1:20,2:14,4:12,3:12,9:10,5:8}],
 ['Second Striker','Through the middle',{0:20,2:18,3:16,1:16,4:14,6:8,5:8}],
 ['Raumdeuter','Through the middle',{0:30,1:26,3:12,2:10,9:10,6:6,7:6}],
 ['Poacher','Up top',{0:36,1:30,8:12,7:10,3:6,2:6}],
 ['Target Man','Up top',{8:30,7:24,0:18,3:10,1:10,6:8}],
 ['Pressing Forward','Up top',{9:28,7:18,0:18,1:14,5:12,3:10}],
 ['False Nine','Up top',{2:22,6:20,3:18,4:14,0:14,5:12}],
 ['Deep-Lying Forward','Up top',{6:22,2:22,3:16,7:14,0:14,8:12}],
 ['Complete Forward','Up top',{0:18,1:12,2:12,3:12,4:12,7:12,8:12,9:10}]];
const LG=[['Premier League','Big 5',1],['La Liga','Big 5',1],['Serie A','Big 5',1],['Bundesliga','Big 5',1],['Ligue 1','Big 5',1],['Liga Portugal','Portugal',.9],['Eredivisie','Netherlands',.88],['Belgian Pro League','Belgium',.85],['Austrian Bundesliga','Austria',.8],['Brasileirão','Brazil',.86],['Championship','Championship',.87],['MLS','MLS',.78]];
const LGRP=['Big 5','Portugal','Netherlands','Belgium','Austria','Brazil','Championship','MLS'];
let sd=29;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
const ARCH={w:[56,56,70,70,84,80,60,55,26,60],m:[56,56,84,72,62,64,82,50,30,64],s:[82,82,48,50,45,45,55,66,74,60]};
const PL='EFGHIJKLMNOPQRSTUVWXYZ'.split('').map((L,i)=>{const ar='wms'[i%3],lg=LG[Math.floor(rnd()*LG.length)],a=18+Math.floor(rnd()*12);
 const p=ARCH[ar].map(b=>Math.max(4,Math.min(99,Math.round(b+(rnd()-.5)*58))));const q=p.reduce((s,v)=>s+v,0)/p.length;
 const ag=a<=21?1.3:a<=24?1.12:a<=27?1:.65,mv=Math.max(1,Math.round(Math.pow(q/50,3)*15*ag*Math.pow(lg[2],6)*(.7+rnd()*.6))),model=Math.max(1,Math.round(mv*(.65+rnd()*.8)));
 const tag=mv>=30||(lg[2]===1&&a>=25)?'Proven':(a<=23&&mv>=8?'Rising':'Deep unknown');
 return {arch:ar,n:'Player '+L,club:'Club '+L,lg:lg[0],grp:lg[1],f:lg[2],a,ft:rnd()<.55?'Left':'Right',p,mv,model,tag}});
return {M,T,PL}})();
