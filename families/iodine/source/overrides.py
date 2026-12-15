# Hand-review fixes after checking review sheets 01-08.
# Value: dict(fluent=, style=, xf=) ; xf in (None,'mirror','flipv','rot180'); None value = leave the slot empty (gap).
OVR = {
 'E73B': dict(fluent='Square', style='Filled'),            # CheckboxFill is a solid square
 'E755': None,                                              # RotationLock: no rotate+lock icon in the base set
 'E7C7': dict(fluent='StarHalf', style='Regular', xf='mirror'),  # HalfStarRight
 'E848': dict(fluent='TextQuote', style='Regular', xf='rot180'), # LeftQuote is the opening quote
 'E9B2': dict(fluent='TextQuote', style='Regular', xf='rot180'), # LeftDoubleQuote
 'E84A': dict(fluent='KeyboardShift', style='Regular', xf='flipv'), # DownShiftKey
 'ECCB': dict(fluent='RadioButton', style='Filled'),       # RadioBtnOn shows the selected dot
 'EC8F': dict(fluent='ArrowSort', style='Regular'),        # ScrollUpDown
 'EE94': None,                                              # Wheel: no wheel icon in the base set
 'EF31': None,                                              # TrafficLight: no traffic light in the base set
 'E98F': None,                                              # ConstructionCone: warning sign was a poor stand-in
}
for k in ('EDD9','EDDA','EDDB','EDDC','F08D','F08E','F08F','F090'): OVR[k]='FILLED'
# Second-pass slots that need a style or transform.
for k,b in (('E91F','Circle'),('EDB0','Circle'),('F63C','Circle')): OVR[k]=dict(fluent=b,style='Filled')
OVR['E764']=dict(fluent='KeyboardLayoutOneHandedLeft',style='Regular',xf='mirror')   # KeyboardRightHanded
OVR['F73E']=dict(fluent='KeyboardLayoutOneHandedLeft',style='Regular',xf='mirror')   # OneHandedRight20
OVR['F0F8']=dict(fluent='StarHalf',style='Regular',xf='mirror')                      # OutlineStarRightHalf
OVR['F0E8']=dict(fluent='StarHalf',style='Regular',xf='mirror')                      # OutlineHalfStarRight
for i in range(11): OVR['%04X'%(0xF5F2+i)]=dict(fluent='Battery%d'%i,style='Regular',xf='rot90')  # VerticalBattery0-10
