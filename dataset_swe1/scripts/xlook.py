import sys
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xlook.log')
x.log('at',x.pos(),x.room())
x.save('xlook')
