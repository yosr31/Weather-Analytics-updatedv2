const $=s=>document.querySelector(s);let currentResults=null;let lang='en';let starToggleButton=null;let backToTopButton=null;
const translations={ar:{overview:'نظرة عامة',dataset:'مجموعة البيانات',benchmark:'مختبر الأداء',results:'النتائج والتحليل',method:'المنهجية',local:'معالجة محلية · لا يتطلب API',eyebrow:'أنظمة التشغيل · الفصل الرابع',heading:'معالجة وتحليل بيانات الطقس',academic:'مشروع قياس أداء أكاديمي',heroTitle:'قِس قوة المعالجة المتوازية.',heroText:'مقارنة عادلة وقابلة للتكرار بين تحليل الطقس التسلسلي ومتعدد الخيوط باستخدام Java و C.',runNow:'ابدأ الاختبار',records:'عدد السجلات',validated:'صفوف الإدخال المعتمدة',engines:'التنفيذات',enginesSub:'تسلسلي ومتوازي',threads:'إعدادات الخيوط',threadsSub:'قابلة للتغيير',correctness:'صحة النتائج',correctSub:'التحقق بين اللغات',datasetTitle:'إدارة مجموعة البيانات',datasetDesc:'ارفع البيانات وافحصها وتحقق منها مرة واحدة. كل محرك يستخدم ملف CSV موحداً.',downloadCanonical:'تنزيل CSV المعتمد',uploadTitle:'أفلت ملف بيانات الطقس هنا',uploadDesc:'صيغة CSV · حتى 100 ميجابايت',browse:'اختيار ملف',validation:'تقرير التحقق',live:'مباشر',validRows:'صفوف سليمة',rejected:'مستبعدة',imputed:'قيم معوضة',preview:'معاينة البيانات',previewSub:'أول 10 سجلات بعد التوحيد',benchmarkTitle:'مختبر قياس الأداء',benchmarkDesc:'ترجمة وتشغيل البرامج الأربعة على نفس ملف الإدخال المعتمد.',sameInput:'مجموعة واحدة. أربعة تنفيذات.',sameInputDesc:'Java تسلسلي · Java متعدد الخيوط · C تسلسلي · C Pthreads. يتم التحقق من النتائج قبل عرض الأداء.',autoCompile:'ترجمة تلقائية',sameData:'نفس ملف الإدخال',repeat:'قياسات متكررة',threadCounts:'عدد الخيوط المتوازية',repetitions:'عدد مرات التكرار',execute:'تشغيل جميع الاختبارات',resultsTitle:'النتائج والتحليل',resultsDesc:'قياسات حقيقية من جهازك — لا توجد نتائج أداء مختلقة.',export:'تصدير النتائج',runtimeChart:'زمن التنفيذ حسب عدد الخيوط',speedChart:'التسريع المتوازي',detailedResults:'القياسات التفصيلية',amdahlTitle:'حدود التسريع النظرية',correctTitle:'تكافؤ النتائج',methodTitle:'كيف يعمل الاختبار',step1:'التحقق والتوحيد',step1d:'يتم تعويض القيم الرقمية المفقودة بالمتوسط، والإبلاغ عن الصفوف غير الصالحة واستبعادها.',step2:'تقسيم العمل',step2d:'يتم توزيع نطاقات متجاورة ومتقاربة الحجم على خيوط التنفيذ.',step3:'تجميع آمن',step3d:'لكل خيط مجمع خاص، ثم تدمج النتائج بعد انتهاء الخيوط.',step4:'المقارنة والتحقق',step4d:'المقاييس الصحيحة ذات الوحدات المصغرة تمنع اختلاف جمع الأعداد العشرية بين اللغات.',footer:'مصمم لقياس أكاديمي قابل لإعادة الإنتاج'} };
function t(key){return translations[lang]?.[key]||({overview:'Overview',dataset:'Dataset',benchmark:'Benchmark Lab',results:'Results & Analysis',method:'Methodology'}[key]||key)}
function toast(msg){const el=$('#toast');el.textContent=msg;el.classList.add('show');setTimeout(()=>el.classList.remove('show'),2800)}
function setText(key,value){const e=document.querySelector(`[data-i18n="${key}"]`);if(e)e.textContent=value}
function animateCount(element,value){
 const target=Number(value);
 if(!Number.isFinite(target)){element.textContent=value;return}
 if(matchMedia('(prefers-reduced-motion: reduce)').matches){element.textContent=target.toLocaleString();return}
 const started=performance.now(),duration=650;
 function frame(now){
  const progress=Math.min((now-started)/duration,1);
  const eased=1-Math.pow(1-progress,3);
  element.textContent=Math.round(target*eased).toLocaleString();
  if(progress<1)requestAnimationFrame(frame);
 }
 requestAnimationFrame(frame)
}
function initPageDynamics(){
 const progress=document.createElement('div'),bar=document.createElement('span');
 progress.className='scroll-progress';progress.setAttribute('aria-hidden','true');progress.append(bar);document.body.prepend(progress);
 backToTopButton=document.createElement('button');
 backToTopButton.className='back-to-top';backToTopButton.type='button';backToTopButton.textContent='↑';
 document.body.append(backToTopButton);
 backToTopButton.addEventListener('click',()=>window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'}));
 const updateProgress=()=>{
  const range=document.documentElement.scrollHeight-innerHeight;
  const amount=range>0?Math.min(scrollY/range,1):0;
  bar.style.transform=`scaleX(${amount})`;
  const visible=scrollY>420;
  backToTopButton.classList.toggle('is-visible',visible);
  backToTopButton.setAttribute('aria-hidden',String(!visible));
  backToTopButton.tabIndex=visible?0:-1;
 };
 addEventListener('scroll',updateProgress,{passive:true});addEventListener('resize',updateProgress);updateProgress();
 const hero=document.querySelector('.hero');if(hero)hero.id='overview';
 const links=[...document.querySelectorAll('.sidebar nav a')];
 const sections=links.map(link=>document.querySelector(link.getAttribute('href'))).filter(Boolean);
 if('IntersectionObserver'in window){
  const observer=new IntersectionObserver(entries=>{
   const current=entries.filter(entry=>entry.isIntersecting).sort((a,b)=>a.boundingClientRect.top-b.boundingClientRect.top)[0];
   if(!current)return;
   links.forEach(link=>{
    const active=link.getAttribute('href')===`#${current.target.id}`;
    link.classList.toggle('active',active);
    if(active)link.setAttribute('aria-current','page');else link.removeAttribute('aria-current');
   });
  },{rootMargin:'-18% 0px -68% 0px'});
  sections.forEach(section=>observer.observe(section));
  const revealObserver=new IntersectionObserver(entries=>entries.forEach(entry=>{
   if(entry.isIntersecting){entry.target.classList.add('is-visible');revealObserver.unobserve(entry.target)}
  }),{threshold:.08});
  document.querySelectorAll('.metric,.upload-card,.validation-card,.table-card,.benchmark-panel,.chart-card,.analysis-card,.method-grid article').forEach(element=>{
   element.classList.add('reveal');revealObserver.observe(element);
  });
 }
}
function updateActionLabels(){
 const arabic=lang==='ar';
 const starLabel=starsEnabled?(arabic?'إيقاف النجوم المتحركة':'Turn animated stars off'):(arabic?'تشغيل النجوم المتحركة':'Turn animated stars on');
 if(starToggleButton){starToggleButton.setAttribute('aria-label',starLabel);starToggleButton.title=starLabel}
 const topLabel=arabic?'العودة إلى الأعلى':'Back to top';
 if(backToTopButton){backToTopButton.setAttribute('aria-label',topLabel);backToTopButton.title=topLabel}
}
let starsEnabled=true;
function initStarfield(){
 const canvas=document.createElement('canvas'),context=canvas.getContext('2d');
 if(!context)return;
 canvas.id='starfield';canvas.setAttribute('aria-hidden','true');document.body.prepend(canvas);
 starToggleButton=document.createElement('button');
 starToggleButton.className='icon-btn star-toggle';starToggleButton.type='button';starToggleButton.textContent='✦';
 starToggleButton.setAttribute('aria-pressed','true');
 $('.top-actions').insertBefore(starToggleButton,$('#langBtn'));

 let width=0,height=0,stars=[],frame=0,lastTime=0,nextMeteor=0,meteor=null;
 const reducedMotion=matchMedia('(prefers-reduced-motion: reduce)');
 function resize(){
  width=innerWidth;height=innerHeight;
  const ratio=Math.min(devicePixelRatio||1,2);
  canvas.width=Math.round(width*ratio);canvas.height=Math.round(height*ratio);
  context.setTransform(ratio,0,0,ratio,0,0);
  const count=Math.min(150,Math.max(45,Math.round(width*height/10500)));
  stars=Array.from({length:count},()=>({
   x:Math.random()*width,y:Math.random()*height,radius:.35+Math.random()*1.25,
   phase:Math.random()*Math.PI*2,rate:.0007+Math.random()*.0015,
   drift:(Math.random()-.5)*.035,depth:.3+Math.random()*.7
  }));
  nextMeteor=performance.now()+5000+Math.random()*7000;meteor=null;
  if(starsEnabled){if(reducedMotion.matches)draw(0);else start()}
 }
 function draw(timestamp){
  if(!starsEnabled||document.hidden)return;
  const delta=lastTime?Math.min(timestamp-lastTime,40):16;lastTime=timestamp;
  context.clearRect(0,0,width,height);
  const dark=document.body.classList.contains('dark');
  for(const star of stars){
   star.phase+=delta*star.rate;
   star.x+=star.drift*delta;
   if(star.x<0)star.x=width;if(star.x>width)star.x=0;
   const alpha=reducedMotion.matches?0.32:0.12+(Math.sin(star.phase)+1)*0.22;
   context.globalAlpha=alpha;
   context.fillStyle=dark?'#d9f5ff':'#5288aa';
   context.beginPath();context.arc(star.x,star.y,star.radius*star.depth,0,Math.PI*2);context.fill();
  }
  context.globalAlpha=1;
  if(!reducedMotion.matches){
   if(!meteor&&timestamp>=nextMeteor)meteor={x:Math.random()*width*.65,y:Math.random()*height*.35,vx:260+Math.random()*150,vy:130+Math.random()*100,age:0};
   if(meteor){
    meteor.age+=delta;
    const tailX=meteor.x-meteor.vx*.18,tailY=meteor.y-meteor.vy*.18;
    const gradient=context.createLinearGradient(tailX,tailY,meteor.x,meteor.y);
    gradient.addColorStop(0,'rgba(120,210,230,0)');gradient.addColorStop(1,dark?'rgba(220,248,255,.9)':'rgba(55,135,180,.7)');
    context.strokeStyle=gradient;context.lineWidth=1.5;context.beginPath();context.moveTo(tailX,tailY);context.lineTo(meteor.x,meteor.y);context.stroke();
    meteor.x+=meteor.vx*delta/1000;meteor.y+=meteor.vy*delta/1000;
    if(meteor.age>650){meteor=null;nextMeteor=timestamp+7000+Math.random()*9000}
   }
  }
  if(!reducedMotion.matches)frame=requestAnimationFrame(draw);
 }
 function start(){
  cancelAnimationFrame(frame);lastTime=0;
  if(reducedMotion.matches)draw(0);else frame=requestAnimationFrame(draw);
 }
 function setEnabled(enabled){
  starsEnabled=enabled;starToggleButton.setAttribute('aria-pressed',String(enabled));
  document.body.classList.toggle('stars-off',!enabled);updateActionLabels();
  if(enabled)start();else{cancelAnimationFrame(frame);context.clearRect(0,0,width,height)}
 }
 starToggleButton.addEventListener('click',()=>setEnabled(!starsEnabled));
 document.addEventListener('visibilitychange',()=>{if(document.hidden)cancelAnimationFrame(frame);else if(starsEnabled)start()});
 addEventListener('resize',resize);
 reducedMotion.addEventListener?.('change',()=>{if(starsEnabled)start()});
 resize();updateActionLabels();
}
function updateThreadSummary(){
 const selected=[...document.querySelectorAll('.thread-options input:checked')].map(input=>input.value);
 $('#threadCount').textContent=selected.length?selected.join(' + '):'—';
}
initPageDynamics();
initStarfield();
document.querySelectorAll('[data-i18n]').forEach(e=>e.dataset.originalHtml=e.innerHTML);
$('#langBtn').onclick=()=>{
 lang=lang==='en'?'ar':'en';document.documentElement.lang=lang;document.body.dir=lang==='ar'?'rtl':'ltr';
 $('#langBtn').textContent=lang==='ar'?'English':'العربية';
 document.querySelectorAll('[data-i18n]').forEach(e=>{
  const key=e.dataset.i18n;
  if(lang==='ar')e.textContent=translations.ar[key]||e.textContent;
  else e.innerHTML=e.dataset.originalHtml;
 });
 updateActionLabels();
};
$('#themeBtn').onclick=()=>{document.body.classList.toggle('dark');$('#themeBtn').textContent=document.body.classList.contains('dark')?'☀':'☾'};
document.querySelectorAll('.thread-options input').forEach(input=>input.addEventListener('change',updateThreadSummary));updateThreadSummary();
async function api(url,opts){const r=await fetch(url,opts);let data;try{data=await r.json()}catch{data={detail:r.statusText}}if(!r.ok)throw Error(data.detail||'Request failed');return data}
async function refresh(){
 const status=await api('/api/status'),report=status.report||{};
 animateCount($('#recordCount'),report.valid_rows||0);
 animateCount($('#validRows'),report.valid_rows||0);
 animateCount($('#rejectedRows'),report.rejected_rows||0);
 animateCount($('#imputedRows'),report.imputed_values||0);
 $('#correctState').textContent=status.ready?'READY':'—';
 $('#validationMessage').textContent=`${(report.valid_rows||0).toLocaleString()} accepted · ${(report.rejected_rows||0).toLocaleString()} rejected · ${(report.imputed_values||0).toLocaleString()} missing values imputed.`;
 await preview()
}
async function preview(){const p=await api('/api/preview?limit=10');$('#tableTotal').textContent=`${p.total_rows.toLocaleString()} total rows`;$('thead',$('#previewTable')).innerHTML='<tr>'+p.columns.map(c=>`<th>${c}</th>`).join('')+'</tr>';$('tbody',$('#previewTable')).innerHTML=p.rows.map(row=>'<tr>'+p.columns.map(c=>`<td>${escapeHtml(row[c])}</td>`).join('')+'</tr>').join('')}
function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
$('#browseBtn').onclick=()=>$('#fileInput').click();$('#dropZone').ondragover=e=>{e.preventDefault();$('#dropZone').classList.add('drag')};$('#dropZone').ondragleave=()=>$('#dropZone').classList.remove('drag');$('#dropZone').ondrop=e=>{e.preventDefault();$('#dropZone').classList.remove('drag');if(e.dataTransfer.files[0])upload(e.dataTransfer.files[0])};$('#fileInput').onchange=e=>{if(e.target.files[0])upload(e.target.files[0])};
async function upload(file){
 const zone=$('#dropZone');zone.classList.add('is-loading');$('#uploadStatus').textContent='Validating '+file.name+'…';
 try{
  const form=new FormData();form.append('file',file);
  const report=await api('/api/upload',{method:'POST',body:form});
  $('#uploadStatus').textContent=`Loaded ${report.valid_rows.toLocaleString()} valid rows.`;
  await refresh();toast('Dataset validated successfully');
 }catch(error){$('#uploadStatus').textContent=error.message;toast(error.message)}
 finally{zone.classList.remove('is-loading');$('#fileInput').value=''}
}
$('#downloadCanonical').onclick=()=>location.href='/api/download/canonical';$('#downloadResults').onclick=()=>location.href='/api/download/results';
$('#runBtn').onclick=async()=>{
 const counts=[...document.querySelectorAll('.thread-options input:checked')].map(input=>Number(input.value));
 if(!counts.length){toast('Select at least one thread count.');return}
 const button=$('#runBtn');button.disabled=true;button.classList.add('is-running');
 button.innerHTML='<span>Running benchmarks…</span>';
 $('#runStatus').textContent='Compiling Java and C implementations, then executing benchmarks…';
 try{
  currentResults=await api('/api/benchmark',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({thread_counts:counts,repeats:Number($('#repeats').value)})});
  renderResults(currentResults);$('#runStatus').textContent='All implementations completed. Correctness: PASS.';
  $('#correctState').textContent='PASS';toast('Benchmark completed successfully');
 }catch(error){$('#runStatus').textContent='Error: '+error.message;$('#correctState').textContent='ERROR';toast(error.message)}
 finally{
  button.disabled=false;button.classList.remove('is-running');
  button.innerHTML='<span data-i18n="execute">▶ Execute all benchmarks</span>';
 }
};
function renderResults(data){$('#emptyResults').hidden=true;$('#resultsContent').hidden=false;const body=$('#resultsTable tbody');body.innerHTML=data.runs.map(r=>`<tr><td>${r.language}</td><td>${r.mode}</td><td>${r.threads}</td><td>${(r.time_ns/1e6).toFixed(3)}</td><td>${r.speedup?r.speedup.toFixed(3)+'×':'—'}</td><td>${r.efficiency_pct?r.efficiency_pct.toFixed(1)+'%':'—'}</td><td><b style="color:#19a982">PASS</b></td></tr>`).join('');drawCharts(data);const estimates=data.runs.filter(r=>r.mode==='Multithreaded'&&r.amdahl_serial_fraction_estimate!==null);const avg=estimates.length?estimates.reduce((a,r)=>a+r.amdahl_serial_fraction_estimate,0)/estimates.length:null;$('#amdahlText').textContent=avg===null?'The measured parallel runs did not exceed their sequential baselines, so an Amdahl serial-fraction estimate is not physically meaningful for this run. Increase the dataset size and repeat the experiment.':`Estimated serial fraction from measured speedups: ${(avg*100).toFixed(2)}%. Amdahl's model S(N)=1/(f+(1−f)/N) illustrates why serial work limits scaling. This estimate is empirical and sensitive to measurement noise.`;$('#correctText').textContent='PASS — all aggregate fields matched the sequential reference for every tested language and thread count. All implementations consumed the same normalized CSV.'}
function drawCharts(data){
 const colors={Java:'#5878e8',C:'#25b8a2'};
 chart($('#timeChart'),data.runs,r=>r.time_ns/1e6,'Runtime (ms)',colors,false);
 chart($('#speedChart'),data.runs.filter(run=>run.mode==='Multithreaded'),run=>run.speedup,'Speedup (×)',colors,true);
}
function chart(canvas,rows,valueFn,label,palette,isSpeed){
 const ratio=Math.min(window.devicePixelRatio||1,2),width=canvas.clientWidth,height=230;
 if(!width||!rows.length)return;
 const ctx=canvas.getContext('2d'),pixelWidth=Math.round(width*ratio),pixelHeight=Math.round(height*ratio);
 canvas.width=pixelWidth;canvas.height=pixelHeight;
 ctx.clearRect(0,0,pixelWidth,pixelHeight);
 const styles=getComputedStyle(document.body),muted=styles.getPropertyValue('--muted'),grid=styles.getPropertyValue('--line');
 const left=45*ratio,right=12*ratio,top=31*ratio,bottom=30*ratio;
 const plotWidth=pixelWidth-left-right,plotHeight=pixelHeight-top-bottom;
 const groups=[...new Set(rows.map(run=>run.threads))].sort((a,b)=>a-b);
 const maximum=Math.max(1,...rows.map(valueFn))*1.16;
 const slot=plotWidth/groups.length,barWidth=Math.min(26*ratio,slot*.25),bars=[];
 ctx.font=`${10*ratio}px DM Sans`;ctx.textBaseline='middle';ctx.fillStyle=muted;ctx.strokeStyle=grid;ctx.lineWidth=ratio;
 for(let tick=0;tick<=4;tick++){
  const value=maximum*(1-tick/4),y=top+plotHeight*tick/4;
  ctx.beginPath();ctx.moveTo(left,y);ctx.lineTo(left+plotWidth,y);ctx.stroke();
  ctx.textAlign='right';ctx.fillText(value.toFixed(isSpeed?1:0),left-8*ratio,y);
 }
 if(isSpeed&&maximum>1){
  const baseline=top+plotHeight*(1-1/maximum);
  ctx.save();ctx.setLineDash([4*ratio,4*ratio]);ctx.strokeStyle=muted;
  ctx.beginPath();ctx.moveTo(left,baseline);ctx.lineTo(left+plotWidth,baseline);ctx.stroke();ctx.restore();
 }
 groups.forEach((threads,index)=>{
  ['Java','C'].forEach((language,languageIndex)=>{
   const run=rows.find(item=>item.threads===threads&&item.language===language);
   if(!run)return;
   const value=valueFn(run),heightValue=plotHeight*(value/maximum);
   const center=left+slot*(index+.5),x=center+(languageIndex===0?-1:1)*barWidth*.62-barWidth/2;
   const y=top+plotHeight-heightValue;
   ctx.fillStyle=palette[language];ctx.beginPath();
   ctx.roundRect(x,y,barWidth,Math.max(2*ratio,heightValue),5*ratio);ctx.fill();
   bars.push({x,y,width:barWidth,height:heightValue,run,value});
  });
  const center=left+slot*(index+.5);ctx.textAlign='center';ctx.fillStyle=muted;
  ctx.fillText(threads===1?'seq':String(threads),center,pixelHeight-13*ratio);
 });
 ctx.textAlign='left';ctx.fillStyle=palette.Java;ctx.beginPath();ctx.arc(left,13*ratio,4*ratio,0,Math.PI*2);ctx.fill();
 ctx.fillStyle=muted;ctx.fillText('Java',left+9*ratio,13*ratio);
 ctx.fillStyle=palette.C;ctx.beginPath();ctx.arc(left+60*ratio,13*ratio,4*ratio,0,Math.PI*2);ctx.fill();
 ctx.fillStyle=muted;ctx.fillText('C',left+69*ratio,13*ratio);
 canvas.setAttribute('aria-label',`${label} chart comparing Java and C across thread counts.`);
 canvas.title=label;
 canvas.onpointermove=event=>{
  const rect=canvas.getBoundingClientRect(),x=(event.clientX-rect.left)*ratio,y=(event.clientY-rect.top)*ratio;
  const active=bars.find(bar=>x>=bar.x&&x<=bar.x+bar.width&&y>=bar.y&&y<=bar.y+bar.height);
  canvas.title=active?`${active.run.language} · ${active.run.threads===1?'sequential':`${active.run.threads} threads`} · ${label}: ${active.value.toFixed(2)}`:label;
  canvas.style.cursor=active?'pointer':'default';
 };
 canvas.onpointerleave=()=>{canvas.title=label;canvas.style.cursor='default'};
}
window.addEventListener('resize',()=>{if(currentResults)drawCharts(currentResults)});refresh().catch(e=>toast(e.message));
