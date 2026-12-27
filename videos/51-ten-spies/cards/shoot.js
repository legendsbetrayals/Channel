// node shoot.js still|film OUTDIR [cards]   film: 24 fps JPEG frames
const {chromium}=require('playwright');(async()=>{const [,,mode,out,sel]=process.argv;const b=await chromium.launch();const g=await b.newPage({viewport:{width:1920,height:1080}});
await g.goto('file://'+__dirname+'/card.html');const ids=sel?sel.split(',').map(Number):[...Array(11).keys()];
for(const i of ids){await g.evaluate(i=>load(i),i);const ts=mode=='still'?[3.4]:mode=='test'?[.35,.7,1.6,3.4]:[...Array(i==10?120:96).keys()].map(f=>f/24);
for(let f=0;f<ts.length;f++){await g.evaluate(t=>draw(t),ts[f]);await g.screenshot({path:`${out}/${String(i).padStart(2,'0')}_${String(f).padStart(3,'0')}.jpg`,type:'jpeg',quality:94})}}
await b.close()})()
