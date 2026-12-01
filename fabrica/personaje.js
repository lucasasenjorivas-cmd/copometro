/* Personaje 2D + extras animados. Todo es función pura de t (determinista). */
(function(){
const SK='#f3c7a1',SKD='#dba67f',HAIR='#2d2a3e',SH='#ff6a4d',SHD='#d9482e',INK='#2b2233';
let ENV=[];window.initEnv=e=>{ENV=e};
const NS='http://www.w3.org/2000/svg';
const svg=document.createElement('div');
svg.innerHTML=`<svg id="chs" style="position:absolute;left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920">
<g id="ex"></g><g id="ch" transform="translate(540,0)">
<g id="body"><path d="M-175 1600 L-175 1295 Q-175 1215 -100 1205 L100 1205 Q175 1215 175 1295 L175 1600Z" fill="${SH}"/>
<path d="M-60 1205 L0 1262 L60 1205Z" fill="#fff" opacity=".9"/></g>
<g id="armL"></g><g id="armR"></g>
<g id="headg"><rect x="-38" y="1170" width="76" height="60" rx="20" fill="${SKD}"/>
<circle cx="-122" cy="1090" r="24" fill="${SKD}"/><circle cx="122" cy="1090" r="24" fill="${SKD}"/>
<circle cx="0" cy="1080" r="124" fill="${SK}"/>
<path d="M-128 1075 A128 128 0 0 1 128 1075 Q96 1010 20 1012 Q-70 1010 -128 1075Z" fill="${HAIR}"/>
<g id="eyes"><ellipse id="eL" cx="-46" cy="1088" rx="13" ry="16" fill="${INK}"/><ellipse id="eR" cx="46" cy="1088" rx="13" ry="16" fill="${INK}"/></g>
<line id="bL" x1="-72" y1="1050" x2="-24" y2="1050" stroke="${HAIR}" stroke-width="9" stroke-linecap="round"/>
<line id="bR" x1="24" y1="1050" x2="72" y2="1050" stroke="${HAIR}" stroke-width="9" stroke-linecap="round"/>
<circle cx="-78" cy="1128" r="17" fill="#ff9a8a" opacity=".45"/><circle cx="78" cy="1128" r="17" fill="#ff9a8a" opacity=".45"/>
<path id="mc" d="" fill="none" stroke="${INK}" stroke-width="8" stroke-linecap="round"/>
<ellipse id="mo" cx="0" cy="1148" rx="30" ry="6" fill="#6b2f33"/></g></g></svg>`;
document.body.insertBefore(svg.firstChild,document.getElementById('c'));
const $=id=>document.getElementById(id);
const POSE={neutral:[[175,1470],[-175,1470]],pensando:[[42,1200],[-190,1440]],gesto:[[240,1370],[-240,1370]],
 encoger:[[320,1235],[-320,1235]],saludo:[[330,1190],[-175,1470]],senalar:[[340,1050],[-175,1470]]};
const FACE={pensando:{s:0.1,bl:-14,br:6},feliz:{s:1,bl:-6,br:-6},meh:{s:-0.3,bl:-5,br:-5}};
const sm=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
function ik(S,H,L1,L2){let dx=H[0]-S[0],dy=H[1]-S[1],d0=Math.hypot(dx,dy)||1,d=Math.max(Math.abs(L1-L2)+4,Math.min(d0,L1+L2-3));
 const ux=dx/d0,uy=dy/d0,a=(L1*L1-L2*L2+d*d)/(2*d),h=Math.sqrt(Math.max(0,L1*L1-a*a));
 const mx=S[0]+ux*a,my=S[1]+uy*a;let e1=[mx-uy*h,my+ux*h],e2=[mx+uy*h,my-ux*h];
 const E=e1[1]>e2[1]?e1:e2;return {E:E,H:[S[0]+ux*d,S[1]+uy*d]}}
function arm(id,S,H){const r=ik(S,H,170,150);
 $(id).innerHTML=`<polyline points="${S} ${r.E} ${r.H}" fill="none" stroke="${SHD}" stroke-width="50" stroke-linecap="round" stroke-linejoin="round"/><circle cx="${r.H[0]}" cy="${r.H[1]}" r="31" fill="${SK}"/>`}
function pose(name,k,t,env,side){const p=POSE[name]||POSE.neutral;let [x,y]=p[side];
 if(name==='gesto'){const ph=side?0:1.7;x+=(side?-1:1)*0+Math.sin(t*4.2+ph)*28;y+=Math.sin(t*5.1+ph)*(20+70*env)}
 if(name==='saludo'&&side===0){x+=Math.sin(t*6)*16;y+=Math.sin(t*3)*10}
 if(name==='senalar'&&side===0){x+=Math.sin(t*4)*10}
 return [x,y]}
function find(S,t){let i=S.findIndex(s=>t<s.end);if(i<0)i=S.length-1;return i}
const E=(x)=>1-Math.pow(1-Math.max(0,Math.min(1,x)),3);
window.__drawChar=function(S,t){
 const i=find(S,t),s=S[i],pr=S[Math.max(0,i-1)];if(!s.pose){$('chs').style.display='none';return}$('chs').style.display='block';
 const f=Math.round(t*30),env=ENV[f]||0,tr=t-s.start,k=sm(tr/0.5);
 const bob=Math.sin(t*2.2)*4;$('ch').setAttribute('transform',`translate(540,${bob})`);
 const target=pose(s.pose,k,t,env,0),prevp=i>0&&pr.pose?pose(pr.pose,1,t,env,0):target;
 const tl=pose(s.pose,k,t,env,1),pl=i>0&&pr.pose?pose(pr.pose,1,t,env,1):tl;
 const mix=(a,b)=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k];
 arm('armR',[140,1262],mix(prevp,target));arm('armL',[-140,1262],mix(pl,tl));
 const fc=FACE[s.cara||'feliz'];const open=env>0.12?Math.min(1,env*1.15):0;
 $('mo').setAttribute('ry',6+open*32);$('mo').setAttribute('opacity',open>0.12?1:0);
 $('mc').setAttribute('d',`M-34 1142 Q0 ${1142+fc.s*30+ (open>0.12?0:4)} 34 1142`);
 const blink=(t%3.4)>3.28?0.1:1;$('eL').setAttribute('ry',16*blink);$('eR').setAttribute('ry',16*blink);
 $('bL').setAttribute('transform',`rotate(${fc.bl} -48 1050)`);$('bR').setAttribute('transform',`rotate(${-fc.br} 48 1050)`);
 $('headg').setAttribute('transform',`rotate(${Math.sin(t*1.7)*2+ (s.pose==='pensando'?-4:0)} 0 1200)`);
 // extras
 $('ex').innerHTML=EXTRA[s.extra]?EXTRA[s.extra](tr,t,s):'';
}
const coin=(x,y,o)=>`<g opacity="${o}"><circle cx="${x}" cy="${y}" r="30" fill="#ffc933"/><circle cx="${x}" cy="${y}" r="21" fill="none" stroke="#e0a100" stroke-width="5"/><text x="${x}" y="${y+10}" font-size="28" font-weight="900" text-anchor="middle" fill="#b87b00" font-family="DejaVu Sans,Arial">€</text></g>`;
const person=(x,y,c,sc,o)=>`<g transform="translate(${x},${y}) scale(${sc})" opacity="${o}"><circle cx="0" cy="0" r="30" fill="#f3c7a1"/><path d="M-30 -4 A30 30 0 0 1 30 -4 Q14 -22 0 -22 Q-16 -22 -30 -4Z" fill="${c[1]}"/><path d="M-46 80 L-46 44 Q-46 32 -30 32 L30 32 Q46 32 46 44 L46 80Z" fill="${c[0]}"/></g>`;
const bubble=(x,y,w,h,lines,o,tail)=>`<g opacity="${o}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="30" fill="#fff"/><path d="M${x+tail} ${y+h-2} l-26 44 l54 -44Z" fill="#fff"/>`+lines.map((l,i)=>`<text x="${x+w/2}" y="${y+h/2+12+(i-(lines.length-1)/2)*42}" font-size="36" font-weight="700" text-anchor="middle" fill="${INK}" font-family="DejaVu Sans,Arial">${l}</text>`).join('')+`</g>`;
const EXTRA={
 gancho:(tr,t)=>{let o='';for(let k=0;k<6;k++){const ph=((t*0.5+k/6)%1);o+=coin(640+ph*300,1230-ph*380+420*ph*ph*ph,Math.max(0,1-ph*1.1))}
  const p=E(tr/0.5);o+=`<g opacity="${p}" transform="translate(760,820) scale(${0.6+0.4*p})"><circle cx="0" cy="0" r="64" fill="#fff"/><circle cx="-70" cy="76" r="18" fill="#fff"/><circle cx="-100" cy="110" r="9" fill="#fff"/><text x="0" y="26" font-size="86" font-weight="900" text-anchor="middle" fill="${SH}" font-family="DejaVu Sans,Arial">?</text></g>`;return o},
 diez:(tr)=>{const cs=[['#4f7cff','#2d2a3e'],['#2fbf9b','#6b3f2a'],['#ffb02e','#2d2a3e'],['#b26bff','#c2793a'],['#ff5d8f','#2d2a3e']];let o='';
  for(let n=0;n<10;n++){const a=E((tr-0.7-n*0.26)/0.3);if(a<=0)continue;const x=250+(n%5)*145,y=745+Math.floor(n/5)*108;o+=person(x,y,cs[n%5],0.5*(0.5+0.5*a),a)}return o},
 hoja:(tr,t)=>{const p=E(tr/0.5);let g='';for(let r=0;r<5;r++)for(let c=0;c<4;c++)g+=`<rect x="${676+c*64}" y="${842+r*46}" width="${52+((r*7+c*3)%3)*4}" height="12" rx="6" fill="${r===0?'#fff':'#c9d0de'}"/>`;
  const dots=[0,1,2].map(i=>`<circle cx="${250+i*34}" cy="830" r="10" fill="#fff" opacity="${(tr>1+i*0.5)?1:0}"/>`).join('');
  return `<g opacity="${p}" transform="translate(0,${Math.sin(t*2)*4})"><rect x="652" y="790" width="290" height="290" rx="22" fill="#fff"/><rect x="652" y="790" width="290" height="52" rx="22" fill="#2fbf9b"/>${g}</g>`+dots},
 cliente:(tr,t)=>{const p=E((tr-0.2)/0.4),q=E((tr-2.2)/0.3);let o=person(850,1230,['#4f7cff','#2d2a3e'],1.2,p);
  o+=bubble(560,830,420,150,['¿Cuándo puedo','comprarlo?'],E((tr-0.7)/0.3),300);
  o+=`<g opacity="${q}" transform="translate(850,1130) scale(${0.5+0.5*q})"><rect x="-150" y="-34" width="300" height="68" rx="34" fill="#2fbf9b"/><polyline points="-125,0 -108,16 -80,-14" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/><text x="14" y="12" font-size="34" font-weight="900" text-anchor="middle" fill="#fff" font-family="DejaVu Sans,Arial">CLIENTE</text></g>`;return o},
 guardar:(tr,t)=>{const p=E(tr/0.5),pl=1+Math.sin(t*4)*0.05;return `<g opacity="${p}" transform="translate(830,900) scale(${pl*1.3})"><path d="M-60 -90 L60 -90 L60 90 L0 50 L-60 90Z" fill="#ffc933"/></g>
  <g opacity="${p}" transform="translate(250,880)"><rect x="-110" y="-100" width="220" height="200" rx="26" fill="#fff"/><rect x="-110" y="-100" width="220" height="56" rx="26" fill="${SH}"/><text x="0" y="52" font-size="96" font-weight="900" text-anchor="middle" fill="${INK}" font-family="DejaVu Sans,Arial">10</text></g>`}
};
const o=window.setT;window.setT=function(t){o(t);window.__drawChar(S,t)};
})();
