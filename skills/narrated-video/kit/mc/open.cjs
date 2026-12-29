// Shared by sheet.cjs and export.cjs: the plan, the timetable and one scene opened in a headless browser.
const fs=require('node:fs'),path=require('node:path');
const cached=path.join(require('node:os').homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules');
const modules=process.env.NODE_TOOLS || (fs.existsSync(path.join(cached,'playwright')) && fs.existsSync(path.join(cached,'sharp')) ? cached : null);
const M=modules ? path.resolve(modules)+path.sep : '';
const {chromium}=require(M+'playwright');
function browserPath(){
  if(process.env.CHROME)return process.env.CHROME;
  const bundled=chromium.executablePath();
  if(fs.existsSync(bundled))return bundled;
  // A sandbox can redirect LOCALAPPDATA away from the user's Playwright cache.
  const root=path.join(require('node:os').homedir(),'AppData/Local/ms-playwright');
  if(process.platform==='win32' && fs.existsSync(root)){
    const versions=fs.readdirSync(root).filter(v=>/^chromium-\d+$/.test(v))
      .sort((a,b)=>b.localeCompare(a,'en',{numeric:true}));
    for(const version of versions)for(const folder of ['chrome-win64','chrome-win']){
      const exe=path.join(root,version,folder,'chrome.exe');
      if(fs.existsSync(exe))return exe;
    }
  }
  throw Error('Chromium not found. Set CHROME to the browser executable.');
}
const CHROME=browserPath();
const {execFileSync}=require('node:child_process');
const plan={fps:60,size:[1080,1920],background:'#000000',crf:17,port:9051,...JSON.parse(fs.readFileSync(path.join(__dirname,'plan.json'),'utf8'))};
const table=()=>JSON.parse(execFileSync('python',['-X','utf8','-c','import json,timing;print(json.dumps(timing.table()))'],{cwd:__dirname,encoding:'utf8'}));
async function open(scene,setup){
 if(!plan.scenes[scene])throw Error('no scene '+scene+' in plan.json');
 const errors=[],browser=await chromium.launch({executablePath:CHROME,headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
 try{
  const page=await browser.newPage();page.on('pageerror',e=>errors.push(e.message));page.on('requestfailed',r=>errors.push('failed '+r.url()));
  // Never let this page save a .meta file over the user's cues.
  await page.addInitScript(()=>{const send=WebSocket.prototype.send;WebSocket.prototype.send=function(d){if(typeof d==='string'&&d.includes('motion-canvas:meta'))return;return send.call(this,d);};});
  // A lost WebGL context leaves the 3D picture empty without any error, so count them.
  await page.addInitScript(()=>{window.lost=0;const get=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(...a){if(!this.watched&&/webgl/.test(a[0])){this.watched=true;this.addEventListener('webglcontextlost',()=>window.lost++);}return get.apply(this,a);};});
  if(setup)await setup(page);
  const q=new URLSearchParams({project:plan.project,scene:plan.scenes[scene].file,fps:plan.fps,w:plan.size[0],h:plan.size[1],background:plan.background,at:Date.now()});
  await page.goto(`http://localhost:${plan.port}/output/${path.basename(__dirname)}/page.html?${q}`);
  await page.waitForFunction(()=>window.renderAll,null,{timeout:60000}).catch(e=>{throw Error(e.message.split('\n')[0]+' '+JSON.stringify(errors));});
  const length=await page.evaluate(()=>window.ready);await page.waitForTimeout(3000);
  return {browser,page,errors,length};
 }catch(e){await browser.close();throw e;}
}
module.exports={M,plan,table,open};
