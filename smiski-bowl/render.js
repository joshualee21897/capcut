const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1400,height:900},deviceScaleFactor:2});
await p.goto('file://'+process.cwd()+'/bowl.svg');await p.screenshot({path:'glow-sprout-bowl.png'});await b.close();})();
