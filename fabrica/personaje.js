/* Personaje 2D con más acabado + extras animados. Todo es función pura de t (determinista). */
(function(){
const SK='#f6cba5',SKD='#dba67f',HAIR='#2a2438',SH='#ff6a4d',SHD='#cf4128',INK='#2b2233';
let ENV=[];window.initEnv=e=>{ENV=e};
const wrap=document.createElement('div');
wrap.innerHTML=`<svg id="chs" style="position:absolute;left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920">
<defs>
<linearGradient id="gsh" x1="0" x2="1"><stop offset="0" stop-color="#ff8266"/><stop offset=".55" stop-color="${SH}"/><stop offset="1" stop-color="#e2492e"/></linearGradient>
<radialGradient id="gsk" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#ffdcbc"/><stop offset=".7" stop-color="${SK}"/><stop offset="1" stop-color="#e9b287"/></radialGradient>
<linearGradient id="gha" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a3f63"/><stop offset="1" stop-color="${HAIR}"/></linearGradient>
<filter id="sd" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#000" flood-opacity=".32"/></filter>
</defs>
<g id="ex"></g>
<g id="ch" transform="translate(540,0)" filter="url(#sd)">
<g id="body"><path d="M-175 1600 L-175 1295 Q-175 1215 -100 1205 L100 1205 Q175 1215 175 1295 L175 1600Z" fill="url(#gsh)"/>
<path d="M-175 1295 Q-175 1215 -100 1205 L-30 1205 Q-120 1260 -130 1600 L-175 1600Z" fill="#fff" opacity=".1"/>
<path d="M-62 1203 L0 1268 L62 1203 L40 1196 L0 1240 L-40 1196Z" fill="#fff"/>
<path d="M-30 1330 Q0 1350 30 1330" stroke="#ffffff55" stroke-width="5" fill="none" stroke-linecap="round"/></g>
<g id="armL"></g><g id="armR"></g>
<g id="headg"><rect x="-40" y="1168" width="80" height="62" rx="22" fill="${SKD}"/>
<path d="M-40 1192 Q0 1232 40 1192 L40 1210 Q0 1246 -40 1210Z" fill="#c68a63" opacity=".45"/>
<circle cx="-123" cy="1092" r="25" fill="url(#gsk)"/><circle cx="-123" cy="1092" r="12" fill="#e0a07a"/><circle cx="123" cy="1092" r="25" fill="url(#gsk)"/><circle cx="123" cy="1092" r="12" fill="#e0a07a"/>
<circle cx="0" cy="1080" r="125" fill="url(#gsk)"/>
<path d="M-130 1078 A130 130 0 0 1 130 1078 Q100 1006 22 1010 Q-72 1006 -130 1078Z" fill="url(#gha)"/>
<path d="M-96 1030 Q-40 996 30 1002" stroke="#ffffff30" stroke-width="9" fill="none" stroke-linecap="round"/>
<g id="eyes"><ellipse cx="-46" cy="1090" rx="19" ry="21" fill="#fff"/><ellipse cx="46" cy="1090" rx="19" ry="21" fill="#fff"/>
<g id="pup"><ellipse id="eL" cx="-46" cy="1090" rx="12" ry="15" fill="${INK}"/><ellipse id="eR" cx="46" cy="1090" rx="12" ry="15" fill="${INK}"/>
<circle id="hL" cx="-42" cy="1084" r="4.5" fill="#fff"/><circle id="hR" cx="50" cy="1084" r="4.5" fill="#fff"/></g>
<path id="lidL" d="" fill="${SK}"/><path id="lidR" d="" fill="${SK}"/></g>
<line id="bL" x1="-74" y1="1050" x2="-22" y2="1050" stroke="${HAIR}" stroke-width="10" stroke-linecap="round"/>
<line id="bR" x1="22" y1="1050" x2="74" y2="1050" stroke="${HAIR}" stroke-width="10" stroke-linecap="round"/>
<ellipse cx="-80" cy="1130" rx="19" ry="12" fill="#ff8f80" opacity=".5"/><ellipse cx="80" cy="1130" rx="19" ry="12" fill="#ff8f80" opacity=".5"/>
<path d="M0 1098 Q-9 1118 3 1122" stroke="#d9966f" stroke-width="6" fill="none" stroke-linecap="round"/>
<path id="mc" d="" fill="none" stroke="${INK}" stroke-width="8" stroke-linecap="round"/>
<g id="mouth"><ellipse id="mo" cx="0" cy="1150" rx="31" ry="6" fill="#6b2f33"/><ellipse id="mt" cx="0" cy="1162" rx="18" ry="0" fill="#e07070"/></g></g></g></svg>`;
document.body.insertBefore(wrap.firstChild,document.getElementById('c'));
const $=id=>document.getElementById(id);
const POSE={neutral:[[175,1470],[-175,1470]],pensando:[[44,1202],[-190,1440]],gesto:[[240,1370],[-240,1370]],
 encoger:[[320,1235],[-320,1235]],saludo:[[330,1190],[-175,1470]],senalar:[[340,1050],[-175,1470]]};
const FACE={pensando:{s:0.1,bl:-14,br:6},feliz:{s:1,bl:-6,br:-6},meh:{s:-0.3,bl:-5,br:-5}};
const sm=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
const cl=x=>Math.max(0,Math.min(1,x));
const E=x=>1-Math.pow(1-cl(x),3);
const B=x=>{x=cl(x);const c=2;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
function ik(S,H,L1,L2){let dx=H[0]-S[0],dy=H[1]-S[1],d0=Math.hypot(dx,dy)||1,d=Math.max(Math.abs(L1-L2)+4,Math.min(d0,L1+L2-3));
 const ux=dx/d0,uy=dy/d0,a=(L1*L1-L2*L2+d*d)/(2*d),h=Math.sqrt(Math.max(0,L1*L1-a*a));
 const mx=S[0]+ux*a,my=S[1]+uy*a;let e1=[mx-uy*h,my+ux*h],e2=[mx+uy*h,my-ux*h];
 return {E:e1[1]>e2[1]?e1:e2,H:[S[0]+ux*d,S[1]+uy*d]}}
function arm(id,S,H){const r=ik(S,H,170,150),ang=Math.atan2(r.H[1]-r.E[1],r.H[0]-r.E[0])*180/Math.PI;
 $(id).innerHTML=`<polyline points="${S} ${r.E} ${r.H}" fill="none" stroke="#a63620" stroke-width="56" stroke-linecap="round" stroke-linejoin="round" opacity=".55" transform="translate(0,6)"/>
 <polyline points="${S} ${r.E} ${r.H}" fill="none" stroke="url(#gsh)" stroke-width="52" stroke-linecap="round" stroke-linejoin="round"/>
 <g transform="translate(${r.H[0]},${r.H[1]}) rotate(${ang})"><circle r="32" fill="url(#gsk)"/><ellipse cx="14" cy="-22" rx="11" ry="17" fill="${SK}" transform="rotate(30)"/></g>`}
function pose(name,t,env,side){const p=POSE[name]||POSE.neutral;let [x,y]=p[side];
 if(name==='gesto'){const ph=side?0:1.7;x+=Math.sin(t*4.2+ph)*30;y+=Math.sin(t*5.1+ph)*(20+75*env)}
 if(name==='saludo'&&side===0){x+=Math.sin(t*6)*18;y+=Math.sin(t*3)*12}
 if(name==='senalar'&&side===0){x+=Math.sin(t*4)*10;y+=Math.sin(t*2.6)*8}
 if(name==='encoger'){y+=Math.sin(t*2.4+side)*10}
 return [x,y]}
function find(S,t){let i=S.findIndex(s=>t<s.end);if(i<0)i=S.length-1;return i}
window.__drawChar=function(S,t){
 const i=find(S,t),s=S[i],pr=S[Math.max(0,i-1)];if(!s.pose){$('chs').style.display='none';return}$('chs').style.display='block';
 const f=Math.round(t*30),env=ENV[f]||0,envp=ENV[Math.max(0,f-3)]||0,tr=t-s.start,k=sm(tr/0.45);
 // entrada con rebote en cada escena + respiración + golpe de cabeza al hablar fuerte
 const hop=B(tr/0.5),sc=1+0.045*(1-hop)*-1+0.0,bob=Math.sin(t*2.2)*5+(1-hop)*80,sq=1+0.018*env;
 const first=i===0?B(tr/0.7):1;
 $('ch').setAttribute('transform',`translate(540,${bob+(1-first)*500}) translate(0,1600) scale(${(1+0.012*Math.sin(t*2.2))/sq},${sq*(1+0.012*Math.sin(t*2.2))}) translate(0,-1600)`);
 const tg=pose(s.pose,t,env,0),pg=i>0&&pr.pose?pose(pr.pose,t,env,0):tg,tl=pose(s.pose,t,env,1),pl=i>0&&pr.pose?pose(pr.pose,t,env,1):tl;
 const mix=(a,b)=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k];
 arm('armR',[142,1262],mix(pg,tg));arm('armL',[-142,1262],mix(pl,tl));
 const fc=FACE[s.cara||'feliz'];const open=env>0.12?Math.min(1,env*1.2):0;
 $('mo').setAttribute('ry',6+open*34);$('mo').setAttribute('opacity',open>0.12?1:0);$('mt').setAttribute('ry',open>0.3?open*13:0);
 $('mc').setAttribute('d',`M-36 1144 Q0 ${1144+fc.s*32+(open>0.12?0:4)} 36 1144`);
 const bl=(t%3.4)>3.27?0.05:1;
 ['eL','eR'].forEach(id=>$(id).setAttribute('ry',15*bl));
 const gx=Math.sin(t*0.9)*5+(s.mira||0)*8,gy=Math.cos(t*0.7)*2.5;$('pup').setAttribute('transform',`translate(${gx},${gy})`);
 const lid=(x0)=>`M${x0-20} 1070 L${x0+20} 1070 L${x0+20} ${1070+(1-bl)*40} L${x0-20} ${1070+(1-bl)*40}Z`;$('lidL').setAttribute('d',lid(-46));$('lidR').setAttribute('d',lid(46));
 const jump=Math.max(0,env-envp)*10;
 $('bL').setAttribute('transform',`translate(0,${-jump}) rotate(${fc.bl} -48 1050)`);$('bR').setAttribute('transform',`translate(0,${-jump}) rotate(${-fc.br} 48 1050)`);
 $('headg').setAttribute('transform',`translate(0,${Math.sin(t*2.2)*2+env*5}) rotate(${Math.sin(t*1.7)*2.4+(s.pose==='pensando'?-5:0)+env*1.5*Math.sin(t*9)} 0 1210)`);
 $('ex').innerHTML=EXTRA[s.extra]?EXTRA[s.extra](tr,t,s):'';
}
const F="Inter,DejaVu Sans,Arial";
const coin=(x,y,o)=>`<g opacity="${o}"><circle cx="${x}" cy="${y}" r="30" fill="#ffc933"/><circle cx="${x}" cy="${y}" r="21" fill="none" stroke="#e0a100" stroke-width="5"/><text x="${x}" y="${y+10}" font-size="28" font-weight="900" text-anchor="middle" fill="#b87b00" font-family="${F}">€</text></g>`;
const person=(x,y,c,sc,o)=>`<g transform="translate(${x},${y}) scale(${sc})" opacity="${o}" filter="url(#sd)"><circle cx="0" cy="0" r="30" fill="url(#gsk)"/><path d="M-30 -4 A30 30 0 0 1 30 -4 Q14 -22 0 -22 Q-16 -22 -30 -4Z" fill="${c[1]}"/><circle cx="-10" cy="2" r="3.2" fill="${INK}"/><circle cx="10" cy="2" r="3.2" fill="${INK}"/><path d="M-8 12 Q0 18 8 12" stroke="${INK}" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M-46 80 L-46 44 Q-46 32 -30 32 L30 32 Q46 32 46 44 L46 80Z" fill="${c[0]}"/></g>`;
const bubble=(x,y,w,h,lines,o,tail)=>`<g opacity="${o}" filter="url(#sd)"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="34" fill="#fff"/><path d="M${x+tail} ${y+h-2} l-26 46 l56 -46Z" fill="#fff"/>`+lines.map((l,i)=>`<text x="${x+w/2}" y="${y+h/2+13+(i-(lines.length-1)/2)*46}" font-size="40" font-weight="800" text-anchor="middle" fill="${INK}" font-family="${F}">${l}</text>`).join('')+`</g>`;
const EXTRA={
 gancho:(tr,t)=>{let o='';for(let k=0;k<7;k++){const ph=((t*0.5+k/7)%1);o+=coin(640+ph*320,1230-ph*400+440*ph*ph*ph,Math.max(0,1-ph*1.1))}
  const p=B(tr/0.5);o+=`<g opacity="${cl(p)}" transform="translate(770,820) scale(${Math.max(0.01,p)}) rotate(${Math.sin(t*3)*5})" filter="url(#sd)"><circle cx="0" cy="0" r="66" fill="#fff"/><circle cx="-72" cy="78" r="19" fill="#fff"/><circle cx="-104" cy="114" r="10" fill="#fff"/><text x="0" y="28" font-size="90" font-weight="900" text-anchor="middle" fill="${SH}" font-family="${F}">?</text></g>`;return o},
 diez:(tr)=>{const cs=[['#4f7cff','#2d2a3e'],['#2fbf9b','#6b3f2a'],['#ffb02e','#2d2a3e'],['#b26bff','#c2793a'],['#ff5d8f','#2d2a3e']];let o='';
  for(let n=0;n<10;n++){const a=B((tr-0.7-n*0.26)/0.35);if(a<=0)continue;const x=250+(n%5)*145,y=745+Math.floor(n/5)*108;o+=person(x,y,cs[n%5],0.52*Math.max(0.01,a),cl(a*2))}return o},
 hoja:(tr,t)=>{const p=B(tr/0.5);let g='';for(let r=0;r<5;r++)for(let c=0;c<4;c++)g+=`<rect x="${676+c*64}" y="${842+r*46}" width="${52+((r*7+c*3)%3)*4}" height="12" rx="6" fill="${r===0?'#fff':'#c9d0de'}"/>`;
  const dots=[0,1,2].map(i=>`<circle cx="${250+i*34}" cy="830" r="10" fill="#fff" opacity="${(tr>1+i*0.5)?1:0}"/>`).join('');
  return `<g opacity="${cl(p)}" transform="translate(0,${Math.sin(t*2)*5}) rotate(${Math.sin(t*1.5)*1.2} 800 930)" filter="url(#sd)"><rect x="652" y="790" width="290" height="290" rx="24" fill="#fff"/><rect x="652" y="790" width="290" height="52" rx="24" fill="#2fbf9b"/>${g}</g>`+dots},
 cliente:(tr,t)=>{const p=B((tr-0.2)/0.4),q=B((tr-2.2)/0.35);let o=person(850,1230,['#4f7cff','#2d2a3e'],1.2*Math.max(0.01,p),cl(p*2));
  o+=bubble(560,830,420,150,['¿Cuándo puedo','comprarlo?'],cl((tr-0.7)/0.2),300);
  o+=`<g opacity="${cl(q*2)}" transform="translate(850,1130) scale(${Math.max(0.01,q)})" filter="url(#sd)"><rect x="-150" y="-34" width="300" height="68" rx="34" fill="#2fbf9b"/><polyline points="-125,0 -108,16 -80,-14" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/><text x="14" y="12" font-size="34" font-weight="900" text-anchor="middle" fill="#fff" font-family="${F}">CLIENTE</text></g>`;return o},
 guardar:(tr,t)=>{const p=B(tr/0.5),pl=1+Math.sin(t*4)*0.06;return `<g opacity="${cl(p)}" transform="translate(830,900) scale(${pl*1.3*Math.max(0.01,p)})" filter="url(#sd)"><path d="M-60 -90 L60 -90 L60 90 L0 50 L-60 90Z" fill="#ffc933"/></g>
  <g opacity="${cl(p)}" transform="translate(250,880) scale(${Math.max(0.01,p)})" filter="url(#sd)"><rect x="-110" y="-100" width="220" height="200" rx="26" fill="#fff"/><rect x="-110" y="-100" width="220" height="56" rx="26" fill="${SH}"/><text x="0" y="52" font-size="100" font-weight="900" text-anchor="middle" fill="${INK}" font-family="${F}">10</text></g>`}
};
const o=window.setT;window.setT=function(t){o(t);window.__drawChar(S,t)};
})();
