const {open,chromium}=require('./lib4.js');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await open(b);const S=async n=>{await p.waitForTimeout(1400);await p.screenshot({path:n+'.png'})};
const box=async(txt,minH,minW=330)=>p.evaluate(([t,h,w])=>{let e=[...document.querySelectorAll('*')].filter(x=>x.children.length==0&&x.textContent.trim()==t&&x.offsetParent).filter(x=>{const r=x.getBoundingClientRect();return r.top>=0&&r.top<innerHeight}).pop();while(e){const r=e.getBoundingClientRect();if(r.height>=h&&r.width>=w)return{x:r.x,y:r.y,width:r.width,height:r.height,rad:getComputedStyle(e).borderRadius};e=e.parentElement}},[txt,minH,minW]);
const info={};
await S('H');info.hero=await box('التنضيد التلقائي',120);
await p.getByText('نضّد بحثـك الآن').click();await p.waitForTimeout(1200);await p.getByText('بحث تخرج، رسالة أو أطروحة').click();await p.waitForTimeout(1000);await p.getByText('ابدأ',{exact:true}).last().click();await p.waitForTimeout(1800);
await p.getByText('الصفحـات التمهيدية',{exact:true}).last().click();await p.waitForTimeout(1500);await p.getByText('جرّب بحث نموذجي جاهز').click();await p.waitForTimeout(800);await p.getByText('تحميل القالب',{exact:true}).click();await p.waitForTimeout(2500);await p.goBack();await p.waitForTimeout(1500);
await p.evaluate(()=>{for(const e of document.querySelectorAll('*'))if(!e.children.length&&e.textContent.startsWith('دراسة تحليلية مقارنة'))e.textContent='أثر القراءة في لغة الطالب'});
await S('D');info.steps=await box('5 صفحات جاهزة',250);
await p.getByText('الفهـرست',{exact:true}).last().click();await S('T0');info.toc=await box('الخلفية النظرية',120,250);
const sw=await p.evaluate(()=>[...document.querySelectorAll('*')].map(e=>[e,e.getBoundingClientRect(),getComputedStyle(e).backgroundColor]).filter(([e,r])=>Math.abs(r.width-r.height)<1&&r.width>=28&&r.width<=50&&r.top>500).map(([e,r,c])=>[c,r.x+r.width/2,r.y+r.height/2]));console.log(JSON.stringify(sw));
const u=sw.filter(s=>!/, 0\)$/.test(s[0]));let i=1;for(const s of u.slice(0,6)){await p.touchscreen.tap(s[1],s[2]);await S('T'+i++)}
fs.writeFileSync('info.json',JSON.stringify(info));console.log(JSON.stringify(info));await b.close()})().catch(e=>{console.log(e.message);process.exit(1)})
