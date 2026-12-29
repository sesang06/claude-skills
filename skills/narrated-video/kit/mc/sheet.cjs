// Contact sheet of one scene at given film seconds, before exporting anything.
// node sheet.cjs <scene> <out.jpg> <t,t,... | from:to:step> [columns]
const {M,plan,table,open}=require('./open.cjs'),sharp=require(M+'sharp');
const [scene,out,list,cols='5']=process.argv.slice(2);
let times;if(list.includes(':')){const [a,b,s]=list.split(':').map(Number);times=[];for(let t=a;t<=b+1e-6;t+=s)times.push(+t.toFixed(3));}else times=list.split(',').map(Number);
(async()=>{
 const start=table()[scene].start,{browser,page,errors,length}=await open(scene);
 try{
  // The picture comes at half size. plan.band = [top, bottom] in px: the part that belongs to the scene.
  const w=plan.size[0]/2,h=plan.size[1]/2,[a,b]=(plan.band||[0,plan.size[1]]).map(v=>Math.round(v/2));
  const W=360,H=Math.round(W*(b-a)/w),C=Number(cols),tiles=[];let outside=0,worst=0;
  for(const t of times){
   const d=Buffer.from(await page.evaluate(async s=>{await window.seek(s);return stage.finalBuffer.toDataURL('image/png').split(',')[1];},t-start),'base64');
   if(plan.band)for(const [top,height] of [[0,a-1],[b+1,h-b-1]]){const s=await sharp(await sharp(d).extract({left:0,top,width:w,height}).removeAlpha().png().toBuffer()).stats();const m=Math.max(...s.channels.map(c=>c.max));if(m>2){outside++;worst=Math.max(worst,m);}}
   tiles.push(await sharp(d).extract({left:0,top:a,width:w,height:b-a}).resize(W,H).composite([{input:Buffer.from(`<svg width="${W}" height="${H}"><rect width="58" height="20" fill="#222"/><text x="3" y="15" font-size="15" fill="yellow">${t}</text><rect x=".5" y=".5" width="${W-1}" height="${H-1}" fill="none" stroke="#333"/></svg>`),left:0,top:0}]).png().toBuffer());
  }
  errors.push(...await page.evaluate(()=>window.errors()));
  await sharp({create:{width:W*C,height:H*Math.ceil(tiles.length/C),channels:3,background:'#000'}}).composite(tiles.map((input,i)=>({input,left:i%C*W,top:Math.floor(i/C)*H}))).jpeg({quality:86}).toFile(out);
  console.log(scene,'length',length.toFixed(3),'tiles',tiles.length,plan.band?`outside band ${outside} (max ${worst})`:'',JSON.stringify(errors));
  if(errors.length)process.exitCode=1;
 }finally{await browser.close();}
})().catch(e=>{console.error(scene,String(e).slice(0,400));process.exit(1);});
