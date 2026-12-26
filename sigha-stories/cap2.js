const {open,chromium}=require('./lib4.js');
(async()=>{const b=await chromium.launch();const p=await open(b);const S=async n=>{await p.waitForTimeout(1300);await p.screenshot({path:n+'.png'})};
await p.getByText('نضّد بحثـك الآن').click();await p.waitForTimeout(1200);await p.getByText('بحث تخرج، رسالة أو أطروحة').click();await p.waitForTimeout(1000);await p.getByText('ابدأ',{exact:true}).last().click();await p.waitForTimeout(1800);
await p.getByText('شكل النص والصفحـات',{exact:true}).last().click();await S('K0');
const plus=await p.evaluate(()=>[...document.querySelectorAll('*')].filter(e=>!e.children.length&&e.textContent.trim()=='+'&&e.offsetParent).map(e=>{const r=e.getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]}));console.log(JSON.stringify(plus));
for(let i=0;i<4;i++)await p.touchscreen.tap(...plus[1]);await S('K1');await b.close()})().catch(e=>{console.log(e.message);process.exit(1)})
