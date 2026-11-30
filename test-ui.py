# Optional offline browser test: pip install playwright; playwright install chromium
import subprocess,time,os,urllib.request,urllib.error,base64
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
shots=Path(os.environ.get('KISAN_SCREENSHOTS',str(root/'test-screenshots')));shots.mkdir(parents=True,exist_ok=True)
public=root/'public'
html=(public/'index.html').read_text().replace('<link rel="stylesheet" href="style.css">','<style>'+(public/'style.css').read_text()+'</style>').replace('<script src="app.js"></script>','<script>'+(public/'app.js').read_text()+'</script>')
for asset in ['logo.svg','farmer.svg']:
 html=html.replace('assets/'+asset,'data:image/svg+xml;base64,'+base64.b64encode((public/'assets'/asset).read_bytes()).decode())
# Provide a localStorage substitute only in this about:blank test context.
shim='<script>window.__store={};Object.defineProperty(window,"localStorage",{value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v}});</script>'
html=html.replace('<head>','<head>'+shim)
server=subprocess.Popen(['node','server.mjs'],cwd=root,env={**os.environ,'PORT':'8765','WISPR_API_KEY':''})
try:
 for _ in range(40):
  try:
   assert urllib.request.urlopen('http://localhost:8765/health').status==200;break
  except Exception: time.sleep(.1)
 assert b'Kisan Saathi' in urllib.request.urlopen('http://localhost:8765/').read()
 assert b'"wisprConfigured":false' in urllib.request.urlopen('http://localhost:8765/api/config').read()
 try: urllib.request.urlopen(urllib.request.Request('http://localhost:8765/api/transcribe',data=b'{}',headers={'Content-Type':'application/json'}))
 except urllib.error.HTTPError as e: assert e.code==503
 with sync_playwright() as p:
  opts={'args':['--no-sandbox']};
  if Path('/usr/bin/chromium').exists():opts['executable_path']='/usr/bin/chromium'
  browser=p.chromium.launch(**opts)
  page=browser.new_page(viewport={'width':1280,'height':850},reduced_motion='reduce')
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(html);page.select_option('#lang','en')
  page.screenshot(path=str(shots/'kisan-home.png'),full_page=True)
  page.click('#avatar');page.screenshot(path=str(shots/'kisan-registration.png'),full_page=True)
  def answer(val):
   page.fill('#answer',val);page.click('#check');page.locator('.confirmation').wait_for();page.click('#avatar')
  page.click('#check');assert 'could not catch' in page.locator('#status').inner_text();page.click('#check');assert 'still could not catch' in page.locator('#status').inner_text()
  for v in ['Demo Farmer','Demo Village','Warangal','Paddy, Maize']:answer(v)
  assert 'Farmer home' in page.locator('#pageTitle').inner_text()
  page.click('#sell');answer('Paddy');page.fill('#answer','0');page.click('#check');assert 'positive number' in page.locator('#status').inner_text();answer('5');answer('dry');answer('25')
  assert page.locator('.center').count()==3;page.click('#listenA');assert '6 km' in page.locator('#guideText').inner_text();page.screenshot(path=str(shots/'kisan-centres.png'),full_page=True)
  page.click('#pickA');page.click('#slot0');page.click('#review');page.click('#book');assert 'Booking saved' in page.locator('#pageTitle').inner_text();page.click('#track');assert 'Slot booked' in page.locator('.timeline').inner_text();page.click('#operator');page.click('#advance0');page.click('#homeLink');page.click('#avatar');page.click('#track');assert 'Delivered' in page.locator('.timeline .done').last.inner_text();assert 'delivered' in page.evaluate('window.__store["ks-bookings"]');assert not errors,errors
  mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=1,has_touch=True,reduced_motion='reduce');mobile.set_content(html);mobile.screenshot(path=str(shots/'kisan-mobile.png'),full_page=True);mobile.click('#avatar');mobile.select_option('#lang','hi');assert 'पंजीकरण' in mobile.locator('#pageTitle').inner_text();assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth');mobile.screenshot(path=str(shots/'kisan-mobile-registration.png'),full_page=True);browser.close()
  print('PASS: HTTP endpoints, registration, two retries, validation, 3 centres, booking, tracking, operator, storage writes, mobile and language switch')
finally:server.terminate();server.wait()
