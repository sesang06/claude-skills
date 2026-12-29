// Exports scenes one after another as MP4 (video only, background included) and verifies each.
// node export.cjs <folder> [scene...]      -> <folder>/mc-<scene>.mp4; an existing file is never replaced
const {plan,table,open}=require('./open.cjs');
const {spawn,execFileSync}=require('node:child_process'),fs=require('node:fs'),path=require('node:path');
const [dir,...names]=process.argv.slice(2);
// Frames come as JPEG (full range, BT.601) and leave as ordinary BT.709 video.
const film=['-vf','scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-preset','fast','-crf',String(plan.crf),'-g',String(plan.fps/2),'-bf','2','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart'];
async function one(scene,span){
 const file=path.join(dir,`mc-${scene}.mp4`),started=Date.now();
 if(fs.existsSync(file))throw Error('already there: '+file);
 let frames=0,stderr='',enc,done;
 const {browser,page,errors}=await open(scene,page=>page.exposeFunction('writeFrame',async data=>{
  if(!enc.stdin.write(Buffer.from(data,'base64')))await new Promise(r=>enc.stdin.once('drain',r));
  if(++frames%300===0)console.log('PROGRESS',scene,frames,Math.round((Date.now()-started)/1000)+'s');
 }));
 try{
  enc=spawn('ffmpeg',['-hide_banner','-loglevel','error','-f','image2pipe','-framerate',String(plan.fps),'-c:v','mjpeg','-i','-',...film,file],{windowsHide:true});
  enc.stderr.on('data',d=>stderr+=d);
  done=new Promise((r,j)=>{enc.on('error',j);enc.on('close',c=>c?j(Error(stderr)):r());});
  done.catch(()=>{});enc.stdin.on('error',()=>{}); // the page's own error comes first
  const r=await page.evaluate(()=>window.renderAll());enc.stdin.end();await done;
  const lost=await page.evaluate(()=>window.lost);if(lost)errors.push(lost+' WebGL contexts lost');
  errors.push(...r.errors);
  const v=JSON.parse(execFileSync('ffprobe',['-v','error','-count_packets','-show_streams','-of','json',file],{encoding:'utf8',windowsHide:true})).streams[0];
  // The scene's own length has to follow the timetable, or everything after it slides.
  const planned=Math.round((span.end-span.start)*plan.fps);if(Math.abs(planned-frames)>2)errors.push(`timetable has ${planned} frames`);
  const ok=!errors.length&&r.result===0&&v.width===plan.size[0]&&v.height===plan.size[1]&&frames===r.expected&&Number(v.nb_read_packets)===frames;
  console.log(ok?'VERIFIED':'MISMATCH',JSON.stringify({scene,frames,expected:r.expected,planned,packets:v.nb_read_packets,mb:+(fs.statSync(file).size/1e6).toFixed(1),seconds:Math.round((Date.now()-started)/1000),errors}));
  if(!ok)process.exitCode=1;
 }finally{try{enc.stdin.end();}catch{}await browser.close();}
}
(async()=>{const t=table();fs.mkdirSync(dir,{recursive:true});for(const s of names.length?names:Object.keys(plan.scenes))await one(s,t[s]);})().catch(e=>{console.error(e);process.exit(1);});
