const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs=require('fs');
(async()=>{
  const args=process.argv.slice(2);
  const mode=args[0]; // 'still' times... or 'video' out dur fps
  const b=await chromium.launch();
  const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  await p.goto('file://'+__dirname+'/index.html');
  await p.evaluate(()=>document.fonts.ready);
  const cnt=d=>fs.existsSync(__dirname+'/assets/'+d)?fs.readdirSync(__dirname+'/assets/'+d).length:0;
  await p.evaluate(([a,c])=>window.setClipCounts(a,c),[cnt('clipA'),cnt('clipB')]);
  if(mode==='still'){
    for(const t of args.slice(1)){await p.evaluate(t=>window.render(t),+t);await p.waitForTimeout(50);
      await p.screenshot({path:`${process.env.OUT}/still_${t}.jpg`,type:'jpeg',quality:80});}
  } else {
    const out=args[1],dur=+args[2],fps=30;
    const ff=spawn('ffmpeg',['-y','-f','image2pipe','-framerate',''+fps,'-c:v','mjpeg','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium',out],{stdio:['pipe','ignore','inherit']});
    const N=Math.round(dur*fps);
    for(let i=0;i<N;i++){await p.evaluate(t=>window.render(t),i/fps);
      const buf=await p.screenshot({type:'jpeg',quality:93});
      if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
      if(i%60===0)console.error('frame',i,'/',N);}
    ff.stdin.end();await new Promise(r=>ff.on('close',r));
  }
  await b.close();
})();
