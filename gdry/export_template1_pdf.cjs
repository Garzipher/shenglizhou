const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch({headless:true, executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  const page = await browser.newPage({ viewport:{width:1500,height:1200}, deviceScaleFactor:1 });
  await page.goto('http://127.0.0.1:8766/site/resume-gdry.html',{waitUntil:'networkidle'});
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({path:'site/variants/gdry/Zhou_Shengli_Resume_GDRY_Template1.pdf',format:'A4',printBackground:true,preferCSSPageSize:true});
  await browser.close();
})();
