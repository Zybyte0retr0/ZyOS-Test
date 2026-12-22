// Mesmos perfis, cores e interpolação de zyos-core/kernel/ui.c.
// O canvas só é redesenhado quando as três cores mudam.
function paintWaves(canvas, palette) {
  const knots = [
    [0,0,0,0,0,0,0,0,0], [387,344,297,264,206,120,68,92,174],
    [432,400,346,315,281,194,100,92,138], [484,458,405,360,319,275,154,117,140],
    [501,488,465,419,350,290,267,211,164], [534,545,517,447,403,364,286,274,242],
    [604,601,558,492,471,422,382,307,285], [654,665,618,568,555,468,412,411,394],
    [722,724,706,657,598,586,534,487,487], [748,748,748,748,748,748,748,748,748]
  ];
  const mix = (a,b,t) => ((((a&0xff00ff)*(256-t)+(b&0xff00ff)*t)>>>8)&0xff00ff)
                      | ((((a&0xff00)*(256-t)+(b&0xff00)*t)>>>8)&0xff00);
  const blend = (a,b,t) => mix(a,b,t*16);
  const [deep,a,b] = [palette.background,palette.primary,palette.secondary]
                      .map(s=>parseInt(s.slice(1),16));
  const coal = blend(deep,0x5e697f,4), steel = blend(deep,0xa5b0c1,6);
  const fire = blend(a,b,7), shade = blend(deep,b,4);
  const stops = [0,12,70,157,256];
  const bands = [
    [deep,deep,blend(coal,deep,10),blend(deep,a,2),blend(deep,a,5)],
    [blend(a,0xffffff,6),a,blend(a,fire,7),blend(deep,fire,7),shade],
    [blend(coal,a,8),blend(coal,a,1),coal,deep,deep],
    [blend(steel,deep,3),coal,blend(coal,deep,7),deep,blend(deep,b,3)],
    [a,fire,b,blend(deep,b,10),blend(deep,b,2)],
    [blend(steel,fire,4),coal,blend(coal,deep,9),deep,blend(deep,b,5)],
    [blend(b,0xffffff,4),b,blend(deep,b,8),shade,deep],
    [steel,blend(steel,coal,11),coal,deep,deep],
    [blend(steel,b,4),coal,blend(coal,deep,7),deep,deep]
  ].map(row=>Uint32Array.from({length:256},(_,n)=>{
    const j = n<12?0:n<70?1:n<157?2:3;
    return mix(row[j],row[j+1],Math.floor((n-stops[j])*256/(stops[j+1]-stops[j])));
  }));
  const ctx = canvas.getContext('2d');
  const frame = ctx.createImageData(1024,712), data = frame.data;
  for(let x=0; x<1024; x++){
    const light=x<260?9+Math.floor(x/10):x<700?35+Math.floor((x-260)/2):255-Math.floor((x-700)/6);
    const i=x>>7, u=x%128, trunc=Math.trunc;
    let previous=0, c=deep;
    for(let k=0;k<bands.length;k++) {
      const row=knots[k+1], p=row[i?i-1:0], q=row[i], r=row[i+1], s=row[i<7?i+2:8];
      const curve=64*q+trunc(u*((r-p)*64+trunc(u*((2*p-5*q+4*r-s)*64+trunc((3*q-3*r+s-p)*u/2))/128))/256);
      const next=Math.max(curve,previous+64), y=previous>>6, end=next>>6;
      let amount=light;
      if(k===1 && x>=640) amount=trunc(light*(1024-x)/384);
      if(k===4) amount=Math.min(255,light+trunc(x/6));
      if(k===7) amount=light>>1;
      const step=trunc(65535/(end-y)), band=bands[k];
      for(let j=y; j<end && j<712; j++) {
        let v=mix(deep,band[((j-y)*step)>>8],amount);
        if(j===y && k) v=mix(v,c,(previous&63)*4);
        c=v;
        const idx=(j*1024+x)*4;
        data[idx]=v>>16; data[idx+1]=(v>>8)&255; data[idx+2]=v&255; data[idx+3]=255;
      }
      previous=next;
    }
  }
  ctx.putImageData(frame,0,0);
}

// Escalas vetoriais do painel de inicialização, desenhadas uma vez por sessão.
function dial() {
  const ring = document.getElementById('rings');
  const node=(name,values)=>{
    const n=document.createElementNS('http://www.w3.org/2000/svg',name);
    for (const [key,value] of Object.entries(values)) n.setAttribute(key,value);
    ring.append(n);
    return n;
  };
  function circle(r,stroke,width=1,dash='none',angle=-90) {
    return node('circle',{r,stroke,'stroke-width':width,pathLength:360,
                          'stroke-dasharray':dash,transform:'rotate('+angle+')'});
  }
  const rail='#264a60', ice='#6be7ff';
  for(const r of [151,166,187,214]) circle(r,rail);
  for(const side of [1,-1]) {
    let path='M254 0h214';
    for(let k=0;k<22;k++) path+='M'+(254+k*10)+' '+(k%5?-1:-4)+'v'+(k%5?3:8);
    node('path',{d:path,stroke:'#547788',transform:'scale('+side+' 1)'});
    node('path',{d:'M254 0h36m4 -6l6 6 -6 6',stroke:ice,transform:'scale('+side+' 1)'});
  }
  circle(157,'#328198',2,'27 3');
  circle(195,'#527e96',4,'.25 2.75');
  circle(199,ice,12,'.4 14.6');
  circle(220,'#559caf',2,'25 29 25 11',-85);
  circle(228,'#326a7c',2,'25 65',-57);
  circle(214,'#ffce32',5,'7 83',-93.5);
  circle(177,rail,6,'6.5 1');
  const track=circle(144,ice,2.5,'40 80');
  const arcs=[];
  for(let i=0;i<3;i++) {
    arcs.push([
      circle(177,'#ffb42c',6,'6.5 1 '.repeat(15)+'6.5 241',120*i-89.5),
      circle(171,'#ff8126',1.2,'120 240',120*i-90),
      circle(185,'#ffdd66',1.6,'5 25 5 25 5 25 5 265',120*i-90)
    ]);
  }
  return step=>{
    arcs.forEach((set,k)=>set.forEach(n=>n.style.visibility=k<step?'visible':'hidden'));
    track.setAttribute('transform','rotate('+(-81+28*(step-1))+')');
    document.getElementById('progress').textContent=Math.round(100*step/3)+'%';
    document.querySelectorAll('#boot li').forEach((li,i)=>li.classList.toggle('done',i<step));
  };
}
