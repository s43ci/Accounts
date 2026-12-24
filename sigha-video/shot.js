const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log(e.message));
await p.goto('file://'+__dirname+'/'+process.argv[2]);await p.evaluate(()=>window.ready);
let i=0;for(const t of process.argv.slice(3)){await p.evaluate(t=>render(t),+t);await p.screenshot({path:`${process.env.K||"k"}${String(i++).padStart(2,'0')}.jpg`,type:'jpeg',quality:88})}await b.close()})()
