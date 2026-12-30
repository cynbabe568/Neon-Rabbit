import threading,http.server
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),http.server.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for mobile,w,h in [(False,1280,800),(True,844,390)]:
  p=b.new_page(viewport=dict(width=w,height=h),has_touch=mobile)
  errors=[]
  p.on('pageerror',lambda err:errors.append(str(err)))
  p.add_init_script('window.requestAnimationFrame=f=>window.frame=f')
  p.goto(f'http://127.0.0.1:{server.server_port}/')
  E=p.evaluate
  p.wait_for_function('!!window.frame',polling=50)
  def run(n):
   E('n=>{for(let i=0;i<n;i++)frame(last+16)}',n)
  def center(id):
   box=p.locator(id).bounding_box();return box['x']+10,box['y']+10
  def tap(id):
   if mobile:p.touchscreen.tap(*center(id))
   else:p.locator(id).dispatch_event('click')
  def jump():
   if mobile:
    points=[dict(x=x,y=y,id=i) for i,(x,y) in enumerate([center('#right'),center('#jump')])]
    session.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=points))
    session.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
    right()
   else:p.keyboard.press('Space')
  def right():
   if mobile:
    box=p.locator('#right').bounding_box()
    session.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=box['x']+10,y=box['y']+10,id=0)]))
   else:p.keyboard.down('ArrowRight')
  session=p.context.new_cdp_session(p)
  assert E("lang==='zh' && document.title==='霓虹兔 · 霓虹车城'")
  tap('#en')
  assert E("document.title==='Neon Rabbit · Neon Car City' && document.querySelector('h1').textContent==='Neon Rabbit'")
  E("localStorage.neonRabbitBest='invalid'")
  p.reload()
  p.wait_for_function('ready',polling=50)
  assert E("lang==='en' && best===0")
  if not mobile:tap('#zh')
  run(1);tap('#go');run(1)
  assert E("state==='play'")
  tap('#zh' if mobile else '#en')
  assert E("state==='play' && t>0")
  tap('#en' if mobile else '#zh')
  if not mobile:
   for button in ['#sound','#restart','#pause','#pause']:
    p.locator(button).focus()
    tap(button)
    assert E("document.activeElement.tagName!=='BUTTON'")
    before=E('[state,mute]')
    p.keyboard.press('Space')
    assert E('[state,mute]')==before
   tap('#restart')
  p.screenshot(path='../play%d.png'%w)
  tap('#sound');tap('#pause');assert E("state==='pause'")
  tap('#go');right();run(36);assert E('x>200&&score>0')
  jump();run(14);jump();run(4);assert E('jumps===2')
  run(75);print(w,E('[x,y,hp,score]'))
  assert E('hp<3')
  if not mobile:p.keyboard.up("ArrowRight")
  else:session.send("Input.dispatchTouchEvent",dict(type="touchEnd",touchPoints=[]))
  tap('#restart');assert E('hp===3&&score===0')
  right()
  # Drive a continuous run with jumps timed from the edge of each roof.
  print(E("""()=>{
   let prev=-1,second=0,route=[]
   for(let i=0;i<1500&&state==='play';i++){
    let [a,b,w]=pads[save]
    if(!v&&[1,3,6,9].includes(save)&&x-a>125&&x-a<160)jump()
    if(save!==prev&&save<10&&x>=a+w-35&&y===b){
     prev=save;route.push([save,hp]);jump();second=[2,5,7,9].includes(save)?0:i+19
    }
    if(i===second&&second)jump()
    let before=[x,y,hp,save,v]
    if(i%12===0)draw();for(let k=0;k<2;k++)step(.008)
    if(hp!==before[2])route.push(before)
   }
   return [state,x,y,hp,score,route,items.filter(o=>o.box&&o.got).length]
  }"""))
  assert not errors,errors
  assert E("state==='win'&&best>0&&items.filter(o=>o.box&&o.got).length===4")
  if mobile:session.send("Input.dispatchTouchEvent",dict(type="touchEnd",touchPoints=[]))
  tap('#go');assert E("state==='play'&&x===70")
  p.close()

 for asset in ['city.png','sprites.png']:
  p=b.new_page()
  p.route('**/'+asset,lambda route:route.fulfill(body='invalid',content_type='image/png'))
  p.goto(f'http://127.0.0.1:{server.server_port}/')
  p.get_by_text('素材加载失败，请刷新').wait_for(timeout=3000)
  p.click('#en')
  assert 'failed to load' in p.inner_text('#info')
  p.close()
 print('Asset failure checks passed')
