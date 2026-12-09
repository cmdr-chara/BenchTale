import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
drv.attach()

def fleeif():
    if drv.st().get('room_name')=='room_battle':
        for _ in range(16):
            if drv.st().get('room_name')!='room_battle':break
            drv.tap('z',0.2);time.sleep(0.3)
            drv.tap('x',0.1)
            drv.osk('right',0.05);drv.osk('right',0.05);drv.osk('right',0.05)
            drv.tap('z',0.15);time.sleep(0.2)
            drv.osk('down',0.06);drv.tap('z',0.15);time.sleep(0.4)

# through curtain at py342 then up corridor x290 to upper platform
fleeif()
drv.steer(290,342,maxit=70)
print('at gap',drv.pos(),flush=True)
fleeif()
drv.steer(290,250,maxit=60)
print('up corridor',drv.pos(),flush=True)
fleeif()
# probe westward penetration at northern rows
res={}
for row in range(110,245,10):
    fleeif()
    # get onto platform: go east first then align
    drv.steer(380,row,maxit=35)
    x,y=drv.pos()
    if x is None:print('lost at row',row);break
    drv.osk('left',2.0)
    b=drv.pos()
    res[row]=b[0]
    print('row',row,'westend',b,flush=True)
print('RESULTS',res)
