const $=id=>document.getElementById(id);
const names={free:'Unbounded DR',box:'Box inside DR',postclip:'Clip after DR',cp:'Independent CP',observed:'Observed crop',clean:'Clean reference'};
const state={source:'camera',corner:3,density:.1,seed:101,mode:'postclip',wipe:50,detail:false};
let study=null,current=null,timer=0,phase=0,loadVersion=0,imageVersion=0;
function stop(){clearInterval(timer);timer=0;const b=$('play');if(b)b.textContent='Explain the comparison';}
function hero(){
 const cells=Array.from({length:48},(_,i)=>{const r=Math.floor(i/8),c=i%8,v=80+((r*37+c*19)%150);return `<rect x="${30+c*37}" y="${30+r*33}" width="31" height="27" rx="2" fill="rgb(${v},${v},${v})"/>`;}).join('');
 $('hero-figure').innerHTML=`<svg viewBox="0 0 360 285" role="img" aria-label="A pixel field inside a valid intensity range. Decorative illustration, not study results."><defs><linearGradient id="pixel-wash"><stop stop-color="#fafbf8"/><stop offset="1" stop-color="#b8c3ca"/></linearGradient></defs><rect x="16" y="16" width="328" height="230" rx="12" fill="url(#pixel-wash)"/>${cells}<g fill="none" stroke="#435c74" stroke-width="2"><path d="M10 45V6H49 M311 6H350V45 M350 217V256H311 M49 256H10V217"/><path class="pixel-scan" d="M20 32H340"/></g><text x="180" y="279" text-anchor="middle" fill="#25313d" font-family="Verdana" font-size="14">A range is a constraint, not a filter.</text></svg><figcaption>A pixel illustration. Actual photographs appear in the desk.</figcaption>`;
}
function graph(series,label){
 const vals=series.flatMap(s=>s.y),lo=Math.min(...vals),hi=Math.max(...vals),pad=(hi-lo)*.08||1;
 const sx=x=>52+x/500*360,sy=y=>210-(y-lo+pad)/(hi-lo+2*pad)*170;
 return `<svg viewBox="0 0 450 255" role="img" aria-label="${label}"><path d="M52 28V210H420" stroke="#9ba7ad"/>${[lo,hi].map(v=>`<text x="49" y="${sy(v)+5}" text-anchor="end">${Math.abs(v)>=1000?(v/1000).toFixed(1)+'k':v.toFixed(1)}</text>`).join('')}<text x="52" y="239">0</text><text x="405" y="239">500</text>${series.map(s=>`<path stroke="${s.color}" ${s.dash?'stroke-dasharray="5 4"':''} d="${s.y.map((v,i)=>`${i?'L':'M'}${sx(i*5).toFixed(2)},${sy(v).toFixed(2)}`).join(' ')}"/>`).join('')}</svg>`;
}
function quality(row){
 const methods=['free','postclip','box','cp'],max=Math.max(...methods.map(m=>row.metrics[m].mse));
 return `<svg viewBox="0 0 450 255" role="img" aria-label="Final mean squared pixel error. Exact values in the metric table.">${methods.map((m,i)=>`<text x="5" y="${45+i*51}">${names[m]}</text><rect x="159" y="${27+i*51}" width="${230*row.metrics[m].mse/max}" height="24" fill="${m==='box'?'#805625':'#526c85'}"/><text x="${Math.min(400,170+230*row.metrics[m].mse/max)}" y="${45+i*51}">${row.metrics[m].mse.toFixed(4)}</text>`).join('')}</svg>`;
}
function show(){
 if(!study)return;
 current=study.cases.find(z=>z.source===state.source&&z.corner===state.corner&&z.density===state.density&&z.seed===state.seed);
 if(!current){$('status').textContent='No saved case matches these controls.';$('work').hidden=true;return;}
 for(const attr of ['source','density','seed','mode'])document.querySelectorAll(`[data-${attr}]`).forEach(b=>b.setAttribute('aria-pressed',String(String(state[attr])===b.dataset[attr])));
 $('filmstrip').innerHTML=[0,1,2,3].map(c=>{const r=study.cases.find(z=>z.source===state.source&&z.corner===c);return `<button data-corner="${c}" aria-pressed="${state.corner===c}"><img src="${r.images.clean}" alt=""><span>${['Top left','Top right','Bottom left','Bottom right'][c]}</span></button>`;}).join('');
 $('case-label').textContent=`${current.id} · 128 × 128 crop · fixed 500-iteration budget`;
 $('wipe-frame').style.visibility='hidden';$('image-status').textContent='Loading matched image pair…';$('left-label').textContent=names[state.mode];$('left-layer').src=current.images[state.mode]+'?v='+imageVersion;$('left-layer').alt=names[state.mode]+' at the same fixed display range';$('right-image').src=current.images.box+'?v='+imageVersion;checkImages();
 $('wipe-frame').classList.toggle('detail',state.detail);$('detail').setAttribute('aria-pressed',String(state.detail));$('detail').textContent=state.detail?'Return to full crop':'Inspect centre detail';updateWipe();
 const delta=current.metrics.postclip.mse-current.metrics.box.mse;
 $('verdict').textContent=Math.abs(delta)<=1e-12?'The two range treatments tie on pixel MSE in this case.':`In-solver boxing has ${delta>0?'lower':'higher'} MSE than clipping afterward in this case (${Math.abs(delta).toExponential(3)} difference).`;
 $('metrics').innerHTML=`<table><caption>Final matched reconstruction metrics</caption><thead><tr><th scope="col">Method</th><th scope="col">MSE</th><th scope="col">PSNR</th><th scope="col">Out of range</th></tr></thead><tbody>${['free','postclip','box','cp'].map(m=>`<tr><th scope="row">${names[m]}</th><td>${current.metrics[m].mse.toFixed(8)}</td><td>${current.metrics[m].psnr.toFixed(2)}</td><td>${(100*current.metrics[m].overshoot_fraction).toFixed(2)}%</td></tr>`).join('')}</tbody></table>`;
 $('display-note').textContent=`All display pixels use [0, 1]. The unbounded DR float result has ${(100*current.metrics.free.overshoot_fraction).toFixed(2)}% out-of-range pixels before display clipping. No per-image contrast normalization.`;
 $('objective-chart').innerHTML=graph([{y:current.histories.free,color:'#526c85'},{y:current.histories.box,color:'#805625'},{y:current.histories.cp,color:'#25313d',dash:true}],'Objective versus iteration: slate unbounded DR, brown boxed DR, dashed independent CP. Full histories available in exported data.');
 $('quality-chart').innerHTML=quality(current);$('status').textContent=`Checked saved evidence: ${study.cases.length} cases. Selected ${current.id}.`;
}
function updateWipe(){const value=Math.max(0,Math.min(100,state.wipe));$('wipe').value=value;$('wipe').setAttribute('aria-valuetext',`${value} percent left image`);$('wipe-label').textContent=value+'%';$('left-layer').style.clipPath=`inset(0 ${100-value}% 0 0)`;$('divider').style.left=value+'%';}
function explain(){const steps=[['observed','Start with the synthetically blurred and corrupted observation. Kernels are known in this experiment.'],['free','The unbounded solver can return pixels outside [0, 1]. The displayed image clips them, but the table keeps the float overshoot.'],['postclip','Post-clipping is the simple control. It cannot worsen MSE when the clean truth is in [0, 1].'],['clean','Compare both reconstructions with the clean reference. The evaluation measures this known truth; the solver never sees it.']];state.mode=steps[phase][0];show();$('explanation').textContent=`Step ${phase+1}/4. ${steps[phase][1]}`;}
async function load(){
 stop();const version=++loadVersion;$('work').hidden=true;$('retry').hidden=true;$('status').textContent='Loading checked reconstructions…';
 try{const [a,b]=await Promise.all([fetch('study.json'),fetch('study.sha256')]);if(!a.ok||!b.ok)throw Error('Evidence request failed');const bytes=await a.arrayBuffer();const expected=(await b.text()).trim();const actual=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');if(actual!==expected)throw Error('Evidence hash mismatch');const data=JSON.parse(new TextDecoder().decode(bytes));if(data.cases.length!==48)throw Error('Incomplete study');if(version!==loadVersion)return;study=data;$('work').hidden=false;$('primary').textContent=study.summary.headline;$('primary-detail').textContent=study.summary.short;$('full-finding').textContent=study.summary.long;hero();show();}
 catch(e){if(version!==loadVersion)return;$('status').textContent=`Saved evidence unavailable: ${e.message}. Comparisons remain hidden.`;$('retry').hidden=false;}
}
const noteKey='range-room-review-v1';
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;
 for(const [attr,key] of [['source','source'],['corner','corner'],['density','density'],['seed','seed'],['mode','mode']])if(b.dataset[attr]!==undefined){stop();state[key]=['corner','density','seed'].includes(key)?Number(b.dataset[attr]):b.dataset[attr];show();return;}
 if(b.id==='retry'){load();return;}if(!study)return;if(b.id==='reload-images'){imageVersion++;show();return;}
 if(b.id==='detail'){state.detail=!state.detail;show();}
 if(b.id==='reset'){stop();Object.assign(state,{source:'camera',corner:3,density:.1,seed:101,mode:'postclip',wipe:50,detail:false});show();}
 if(b.id==='next'){stop();phase=(phase+1)%4;explain();}
 if(b.id==='pause'){stop();$('explanation').textContent='Explanation paused. Next explanation step remains available.';}
 if(b.id==='play'){stop();phase=0;explain();if(matchMedia('(prefers-reduced-motion: reduce)').matches){$('explanation').textContent+=' Reduced motion is enabled; use Next explanation step.';return;}timer=setInterval(()=>{if(phase===3){stop();return;}phase++;explain();},850);}
 if(b.id==='save'){try{localStorage.setItem(noteKey,JSON.stringify({state,note:$('note').value}));$('note-status').textContent='Case and note saved on this browser.';}catch{$('note-status').textContent='Local storage unavailable. Export instead.';}}
 if(b.id==='clear'){$('note').value='';$('note-status').textContent='Draft cleared. Saved review is unchanged.';}
 if(b.id==='restore'){try{const z=JSON.parse(localStorage.getItem(noteKey));if(!z){$('note-status').textContent='No saved review.';return;}if(!study.cases.some(c=>c.source===z.state.source&&c.corner===z.state.corner&&c.density===z.state.density&&c.seed===z.state.seed))throw Error('Unknown case');Object.assign(state,z.state);stop();show();$('note').value=String(z.note||'');$('note-status').textContent='Saved case and note restored.';}catch{$('note-status').textContent='Saved review could not be read.';}}
 if(b.id==='export'){const data={study:'Range Room',origin:'saved controlled-corruption experiment',case:current,view:{...state},note:$('note').value,limitations:study.summary.long};const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='range-room-review.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);$('note-status').textContent='Review export requested.';}
});
document.addEventListener('input',e=>{if(e.target.id==='wipe'){state.wipe=Number(e.target.value);updateWipe();}});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
document.addEventListener('study:restore',()=>{stop();hero();show();});
new IntersectionObserver(entries=>{if(!entries[0].isIntersecting)stop();}).observe($('desk'));
function checkImages(){
 const pair=[$('left-layer'),$('right-image')];
 if(pair.every(x=>x.complete&&x.naturalWidth>0)){$('wipe-frame').style.visibility='visible';$('image-status').textContent='Matched image pair loaded.';}
}
document.addEventListener('load',e=>{if(['left-layer','right-image'].includes(e.target.id))checkImages();},true);
document.addEventListener('error',e=>{if(['left-layer','right-image'].includes(e.target.id)){$('wipe-frame').style.visibility='hidden';$('image-status').textContent='Image pair unavailable. Use Reload image pair; metrics remain saved evidence.';}},true);
hero();load();
