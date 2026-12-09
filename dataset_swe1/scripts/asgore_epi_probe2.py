import sys,time
sys.path.insert(0,'runs/devin_swe1')
from epi_ctl import nav,st,tap,zero,state_summary,hold
from PIL import ImageGrab
print('start',state_summary(),flush=True)
# retreat and loop around the flowerbeds through the south corridor
wps=[(145,130),(75,125),(40,155),(40,245),(90,260),(150,260),(150,215)]
for wp in wps:
    print('wp',wp,nav(*wp,timeout=10),state_summary(),flush=True)
# face up at Asgore's front and interact once
hold('up',.08);tap('z',.8)
print('after z',state_summary(),flush=True)
ImageGrab.grab().save('runs/devin_swe1/asgore_epi_probe2_end.png')
zero()
