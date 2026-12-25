/* The body figures: line drawings made from a few numbers, so every body type and the muscle map share one drawing. Loaded before coach.js */
const figure=(()=>{
const f1=v=>Math.round(v*10)/10,mix=(a,b,t)=>a+(b-a)*t;
/* a smooth line through points */
const curve=(p,closed)=>{const n=p.length,g=i=>closed?p[(i+n)%n]:p[Math.max(0,Math.min(n-1,i))];let d=`M${f1(p[0][0])} ${f1(p[0][1])}`;for(let i=0;i<(closed?n:n-1);i++){const[a,b,c,e]=[g(i-1),g(i),g(i+1),g(i+2)];d+=`C${f1(b[0]+(c[0]-a[0])/6)} ${f1(b[1]+(c[1]-a[1])/6)} ${f1(c[0]-(e[0]-b[0])/6)} ${f1(c[1]-(e[1]-b[1])/6)} ${f1(c[0])} ${f1(c[1])}`}return d+(closed?'Z':'')};
/* reads a value from a table of [position, value], smoothly */
const at=(t,y)=>{if(y<=t[0][0])return t[0][1];for(let i=1;i<t.length;i++)if(y<=t[i][0]){const s=(y-t[i-1][0])/(t[i][0]-t[i-1][0]);return mix(t[i-1][1],t[i][1],s*s*(3-2*s))}return t.at(-1)[1]};
const flip=p=>p.map(([x,y])=>[-x,y]);
/* sh shoulders, ch chest, wa waist, hi hips, ar arms, th thighs, ca calves, fat, cut (how clearly muscles show), bust */
const BASE_M={sh:1,ch:1,wa:1,hi:1,ar:1,th:1,ca:1,fat:0,cut:.6,bust:0},BASE_F={sh:.84,ch:.83,wa:.82,hi:1.03,ar:.76,th:.98,ca:.92,fat:0,cut:.35,bust:.5};
return(sex,look={},{back=false,tone=null,label=''}={})=>{
 const w=sex==='f',b={...(w?BASE_F:BASE_M),...look},{fat,cut}=b,S=50*b.sh,C=41*b.ch+4*fat,N=(w?9.5:12.5)*(.8+.2*b.sh)+3*fat;
 /* legs first, because the hips follow them */
 const LO=[[205,34],[222,37.5],[245,38],[270,34.5],[290,29],[300,28],[312,29.2],[328,31.6],[345,29],[365,23.6],[378,22]],LI=[[205,1],[222,1.5],[245,3.4],[270,7],[290,10.6],[300,11.3],[312,10.6],[328,9.6],[345,12.2],[365,14.6],[378,14.6]];
 const leg=y=>{const o=at(LO,y),i=at(LI,y),k=y<290?mix(b.th,b.th,1):y<306?mix(b.th,b.ca,(y-290)/16)*.5+.5:b.ca,j=y>365?.5+.5*k:k,h=(o-i)/2*j;let c=(o+i)/2+(b.hi-1)*(y<290?15:9);c=Math.max(c,h+(y<250?1:2.5));return[c-h,c+h]};
 const HIP=Math.max(leg(222)[1],36*b.hi),W=[[100,C*.99],[118,C],[134,C*.975],[152,mix(C*.9,33*b.wa,.45)],[176,30*b.wa],[190,mix(30*b.wa,HIP,.45*(1-Math.min(.8,fat*.7)))],[206,mix(30*b.wa,HIP,.86*(1-Math.min(.6,fat*.5)))],[222,HIP]],T=(u,y)=>[u*at(W,y),y];
 const neck=[[N,34],[N,46],[N+1,58],[N+(S-N)*.24,67.5+(1-b.sh)*3],[S*.62,74],[S*.88,79]];
 const torso=[...neck,...[100,118,134,152,164,176,190,206,222].map(y=>T(1,y)),[HIP*.5,226],[0,219]],full=[...torso,...flip(torso).reverse().slice(1)];
 /* arms hang beside the body and move out when it is wide */
 const aw=k=>k*b.ar,J=[S-5.5,93],E=[Math.max(J[0]+8,at(W,158)+aw(11)+3),158],H=[Math.max(E[0]+6,HIP*1.012+aw(5)+8),212];
 const AO=[[-.22,1],[-.17,6.5],[-.09,10.2],[0,12.4],[.2,13.8],[.42,10.4],[.62,10],[.85,8.8],[1,8.6],[1.2,10.8],[1.4,10],[1.7,6.8],[2,4.8]],AI=[[-.22,3],[-.17,5],[-.09,7],[0,9],[.2,10],[.42,10],[.62,10.6],[.85,9],[1,8.4],[1.2,8.8],[1.4,8.2],[1.7,6],[2,4.6]];
 const arm=(t,u)=>{const[a,z,s]=t<=1?[J,E,t]:[E,H,t-1],dx=z[0]-a[0],dy=z[1]-a[1],l=Math.hypot(dx,dy),k=t>1.75?.5+.5*b.ar:t<.3?.35+.65*b.ar:b.ar,g=u>0?at(AO,t):at(AI,t);return[a[0]+dx*s+dy/l*u*g*k,a[1]+dy*s-dx/l*u*g*k]};
 const ts=[-.22,-.17,-.09,0,.2,.42,.62,.85,1,1.2,1.4,1.7,2],hd=(x,y)=>[H[0]+x*(.5+.5*b.ar)*(y<1?1:1.04)+y*.12,H[1]+y];
 const hand=back?[hd(4.7,0),hd(6.6,9),hd(6.4,18),hd(4,27),hd(-.5,28),hd(-4,21),hd(-5.6,11),hd(-4.6,0)]:[hd(4.7,0),hd(6.6,9),hd(6.2,18),hd(3.8,27),hd(-.4,28),hd(-3.2,21),hd(-5,18.5),hd(-8,17),hd(-7.4,9),hd(-4.6,0)];
 const armP=[...ts.map(t=>arm(t,1)),...ts.slice().reverse().map(t=>arm(t,-1))];
 const ly=[219,245,270,290,300,312,328,345,365,378],L=(u,y)=>{const[i,o]=leg(y);return[mix((i+o)/2,u>0?o:i,Math.abs(u)),y]},[ai,ao]=leg(378);
 const legP=[...ly.map(y=>L(1,y)),[ao+.6,386],[ao+5.5,395],[ao+4,400.5],[(ai+ao)/2+1,402],[ai-2.6,400],[ai-1.6,391],[ai-.2,384],...ly.slice().reverse().map(y=>L(-1,y))];
 const hw=1+.09*fat-(w?.05:0),hp=[[0,0],[12,3.4],[18.2,14],[18.4,27],[15.4+2*fat,40],[8.5+2.5*fat,49.5],[0,52.4]].map(([x,y])=>[x*hw,y]),head=[...hp,...flip(hp).reverse().slice(1,-1)];
 const ear=[[18.2*hw,23],[21.3*hw,22.4],[21*hw,29],[18*hw,33]];
 const shapes=[curve(legP,1),curve(flip(legP),1),curve([...armP],1),curve(flip(armP),1),curve(hand,1),curve(flip(hand),1),curve(full,1),curve(head,1),...(w?[]:[curve(ear,1),curve(flip(ear),1)])];
 /* muscles: [name, points for one side]. Torso and legs use a share of the width, so they follow every body */
 const A=(u,t)=>arm(t,u),low=w?3:0;
 const front=[
  ['back',[[N*.95,58],[N+1.4,63],[N+(S-N)*.26,69.5],[S*.62,77],[S*.4,78.5],[N*.8,72]]],
  ['shoulders',[A(.1,-.16),A(.8,-.1),A(.9,.1),A(.84,.3),A(.3,.44),A(-.15,.26),A(-.72,.06),A(-.5,-.1)]],
  ['chest',[T(.045,88),T(.4,85),T(.82,90),T(.99,103),T(.9,118+low),T(.6,127+low),T(.24,126+low),T(.045,119+low)]],
  ['biceps',[A(.12,.36),A(.6,.5),A(.62,.7),A(.2,.9),A(-.42,.86),A(-.8,.66),A(-.72,.44),A(-.3,.32)]],
  ['forearms',[A(.3,.95),A(.85,1.1),A(.86,1.3),A(.6,1.62),A(.2,1.8),A(.1,1.4),A(0,1.12)]],['forearms',[A(-.2,1.06),A(-.05,1.4),A(0,1.78),A(-.55,1.7),A(-.84,1.36),A(-.8,1.14)]],
  ...[[131,143],[145,157],[159,172]].map(([a,z])=>['abs',[T(.05,a+low/2),T(.2,a-1+low/2),T(.38,a+1.5+low/2),T(.4,(a+z)/2),T(.36,z-1),T(.2,z),T(.05,z)]]),['abs',[T(.05,175),T(.34,174.5),T(.37,184),T(.26,200),T(.05,212)]],
  ['abs',[T(.56,140),T(.84,146),T(.9,160),T(.93,176),T(.82,192),T(.52,199),T(.46,180),T(.5,158)]],
  ['quads',[L(-.04,226),L(.4,232),L(.44,255),L(.3,278),L(.02,288),L(-.26,276),L(-.34,250)]],['quads',[L(.62,230),L(.92,238),L(.93,260),L(.8,280),L(.46,291),L(.42,277),L(.55,256)]],['quads',[L(-.42,256),L(-.84,268),L(-.94,282),L(-.62,293),L(-.2,287),L(-.32,274)]],
  ['calves',[L(.45,308),L(.9,314),L(.93,330),L(.66,350),L(.4,360),L(.34,334)]],['calves',[L(-.5,308),L(-.92,318),L(-.9,336),L(-.6,350),L(-.42,330)]]];
 const rear=[
  ['back',[[0,46],[N*.8,54],[N+(S-N)*.26,69.5],[S*.7,78.5],T(.62,92),T(.3,106),T(.05,132),[0,133]]],
  ['shoulders',[A(.1,-.16),A(.8,-.1),A(.9,.1),A(.84,.3),A(.3,.44),A(-.15,.3),A(-.8,.1),A(-.5,-.1)]],
  ['back',[T(.68,95),T(.9,100),T(.94,112),T(.62,118),T(.34,110)]],
  ['back',[T(.32,114),T(.62,121),T(.97,116),T(.96,134),T(.84,152),T(.54,172),T(.2,184),T(.08,160),T(.09,134)]],
  ['triceps',[A(.42,.36),A(.84,.5),A(.8,.72),A(.5,.88),A(.2,.8),A(.14,.5)]],['triceps',[A(.02,.4),A(.04,.76),A(-.3,.9),A(-.8,.74),A(-.86,.5),A(-.5,.3)]],
  ['forearms',[A(.3,1.02),A(.85,1.14),A(.86,1.3),A(.6,1.62),A(.15,1.8),A(.08,1.4)]],['forearms',[A(-.1,1.08),A(-.02,1.4),A(0,1.78),A(-.55,1.7),A(-.84,1.36),A(-.75,1.16)]],
  ['glutes',[T(.05,196),T(.4,190),T(.8,198),T(.94,214),L(.72,234),L(.1,240),L(-.7,235),T(.04,222)]],
  ['hamstrings',[L(.1,246),L(.72,243),L(.86,262),L(.72,284),L(.5,296),L(.2,274)]],['hamstrings',[L(0,248),L(.08,274),L(-.36,296),L(-.72,284),L(-.86,262),L(-.62,246)]],
  ['calves',[L(.08,308),L(.6,306),L(.92,322),L(.8,342),L(.3,350),L(.08,336)]],['calves',[L(-.06,308),L(-.06,340),L(-.4,354),L(-.86,342),L(-.92,322),L(-.55,306)]]];
 const M=back?rear:front,on=tone||(()=>cut),fills=M.map(([k,p])=>{const s=!tone&&k==='abs'?Math.max(0,Math.min(1,(cut-.12)/.4)):1,o=on(k)*s;const d=curve(p,1)+curve(flip(p),1);return`<path d="${d}" fill="${o>0?'#0abab5':'none'}" fill-opacity="${f1(o*10)/10}" stroke-opacity="${tone?.55:cut<.05?0:f1(Math.min(1,.06+cut*.8)*s*10)/10}"/>`}).join('');
 /* the few lines a body has whatever its shape */
 const both=p=>curve(p)+curve(flip(p)),ln=[];
 if(!back){ln.push(both([[3,80],[S*.3,77.5],[S*.62,76]]));if(!w)ln.push(both([T(.12,125),T(.45,128+3*fat),T(.82,120+3*fat)]));ln.push(`M0 ${184+4*fat}v2.6`);ln.push(both([L(-.45,291),L(-.1,287),L(.34,291)]),both([L(-.4,304),L(0,307),L(.3,304)]));if(fat>.7)ln.push(both([T(.66,150),T(.84,155),T(.99,153)]))}
 else{ln.push(`M0 100V188`);ln.push(both([T(.05,226),T(.36,236),T(.82,230)]),both([L(-.5,300),L(.5,300)]));if(fat>.5)ln.push(both([T(.55,166),T(.8,170),T(.99,168)]))}
 /* clothes and hair */
 const pl=w?0:14,side=w?202:200,shorts=[T(1.01,side),T(1.01,212),[HIP*1.012,222],L(1.03,(w?224:233)+pl),L(.1,(w?229:235.5)+pl),L(-1.03,(w?229:233)+pl),[0,Math.max(w?229:221,side+7+16*fat)]],sh=[...shorts,...flip(shorts).reverse().slice(1)],waist=curve([T(-1.01,side),T(-.5,side+4+12*fat),T(0,side+5+16*fat),T(.5,side+4+12*fat),T(1.01,side)]);
 const cloth=waist+sh.slice(1).map((p,i,a)=>`L${f1(p[0])} ${f1(p[1])}`).join('')+'Z',bu=b.bust;
 const top=w?(back?curve([T(-1.01,112),T(-.55,108),T(-.42,82),T(-.3,82),T(-.2,102),T(.2,102),T(.3,82),T(.42,82),T(.55,108),T(1.01,112)])+`L${T(1.01,126).map(f1)}`+curve([T(1.01,126),T(0,129),T(-1.01,126)]).replace('M','L')+'Z':curve([T(-1.02,111),T(-.72,104),T(-.6,80),T(-.48,79),T(-.34,97),T(0,105),T(.34,97),T(.48,79),T(.6,80),T(.72,104),T(1.02,111)])+`L${T(1.01+.05*bu,122).map(f1)}`+curve([T(1.01+.05*bu,122),T(.9,130+5*bu),T(.45,133+6*bu),T(0,129+2*bu),T(-.45,133+6*bu),T(-.9,130+5*bu),T(-1.01-.05*bu,122)]).replace('M','L')+'Z'):'';
 const hair=w?(back?curve([[0,-1.6],[13.5,2.4],[19.4,14],[18.6,30],[12,41],[0,44],[-12,41],[-18.6,30],[-19.4,14],[-13.5,2.4]],1):curve([[-18.8,26],[-19.8,13],[-13.5,2],[0,-1.8],[13.5,2],[19.8,13],[18.8,26],[14.5,13.5],[1,8.5],[-13,14]],1)):back?curve([[0,-1.4],[13,2.4],[19,14],[18.4,28],[12,37],[0,39],[-12,37],[-18.4,28],[-19,14],[-13,2.4]],1):curve([[-18.6,22],[-19.4,12],[-13,1.6],[0,-1.6],[13,1.6],[19.4,12],[18.6,22],[15.6,13],[6,10.5],[-8,10],[-15.6,13.5]],1),bun=w?`<circle cx="0" cy="${back?-3:-4.5}" r="7.5"/>`:'';
 return`<svg class="fig-b" viewBox="-100 -14 200 420" ${label?`role="img" aria-label="${label}"`:'aria-hidden="true"'}><g fill="none" stroke="#dfe5e4" stroke-width="3.2" stroke-linejoin="round">${shapes.map(d=>`<path d="${d}"/>`).join('')}</g><g fill="#232929">${shapes.map(d=>`<path d="${d}"/>`).join('')}</g><g stroke="#dfe5e4" stroke-width="1.1" stroke-linejoin="round" stroke-linecap="round">${fills}<path d="${ln.join('')}" fill="none" stroke-opacity=".6"/><g fill="#101414" fill-opacity="${tone?.35:1}" stroke-width="1.4"><path d="${cloth}"/>${top?`<path d="${top}"/>`:''}</g><g fill="#3a4242" stroke-width="1.4">${bun}<path d="${hair}"/></g></g></svg>`}
})();
