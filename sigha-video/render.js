// real motion blur: SUB subframes over a 180-degree shutter, averaged later by ffmpeg
const {chromium}=require('playwright');const {spawn}=require('child_process');
const [,,file,T,W,I]=process.argv;const SUB=6,F=Math.round(T*30),a=Math.floor(F*I/W),z=Math.floor(F*(+I+1)/W);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+__dirname+'/'+file);await p.evaluate(()=>window.ready);
const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','180','-i','-','-vf',`tmix=frames=${SUB},select='eq(mod(n\\,${SUB})\\,${SUB-1})',setpts=N/30/TB`,'-r','30','-c:v','libx264','-preset','fast','-crf','10','-pix_fmt','yuv420p',`seg${I}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let i=a;i<z;i++)for(let k=0;k<SUB;k++){await p.evaluate(t=>render(t),i/30+k/SUB/60);const j=await p.screenshot({type:'jpeg',quality:93});if(!f.stdin.write(j))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();await new Promise(r=>f.on('close',r));await b.close()})()
