
from _STIRFfocusParamsControlWindow import _STIRFfocusParamsControlWindow
from MicroscopyPython import Settings
import wx
import numpy as N

class STIRFfocusParamsControlWindow(_STIRFfocusParamsControlWindow):
    def __init__(self, parent, microscope, pos = wx.DefaultPosition):
        _STIRFfocusParamsControlWindow.__init__(self, parent)
        self.microscope = microscope
        self.microscope.focusParamsControlWindow = self
        self.microscope.updateGUI = True
        self.focusDefaults = Settings.Microscopes.STIRFMicroscope.focusParams
        
        self.SetPosition(pos)
        self.Show()
        self.update()
    
    def onResetDefault(self, event):
        self.positionRange_textCtrl.SetValue( \
                                str(self.focusDefaults.positionRange * 1.e6))
        self.threshold_textCtrl.SetValue(str(self.focusDefaults.threshold))
        self.refocusLaserPower_textCtrl.SetValue( \
                                str(self.focusDefaults.refocusLaserPower))
        self.refocusExpTime_textCtrl.SetValue( \
                                str(self.focusDefaults.refocusExpTime * 1.e3))
        self.autofocusZstep_textCtrl.SetValue( \
                                str(self.focusDefaults.autofocusZstep * 1.e9))
        self.autofocusZrange_textCtrl.SetValue( \
                                str(self.focusDefaults.autofocusZrange * 1.e9))
        self.autofocusLaserPower_textCtrl.SetValue( \
                                str(self.focusDefaults.autofocusLaserPower))
        self.autofocusExpTime_textCtrl.SetValue( \
                                str(self.focusDefaults.autofocusExpTime * 1.e3))
        self.autofocusOffset_textCtrl.SetValue( \
                                str(self.focusDefaults.autofocusOffset))
        self.onApply(None)
        
    def onResetCurrent(self, event):
        self.update()
    
    def onGetRefocusMaxValue(self, event):
        val = self.microscope.getRefocusMaxValue()
        self.refocusMaxValue_textCtrl.SetValue(str(val))        
    
    def onApply(self, event):
        self.microscope.focusParams['positionRange'] = \
            float(self.positionRange_textCtrl.GetValue()) * 1.e-6
        self.microscope.focusParams['threshold'] = \
            int(self.threshold_textCtrl.GetValue())
        self.microscope.focusParams['refocusLaserPower'] = \
            float(self.refocusLaserPower_textCtrl.GetValue())
        self.microscope.focusParams['refocusExpTime'] = \
            float(self.refocusExpTime_textCtrl.GetValue()) * 1.e-3
        self.microscope.focusParams['autofocusZstep'] = \
            float(self.autofocusZstep_textCtrl.GetValue()) * 1.e-9
        self.microscope.focusParams['autofocusZrange'] = \
            float(self.autofocusZrange_textCtrl.GetValue()) * 1.e-9
        self.microscope.focusParams['autofocusLaserPower'] = \
            float(self.autofocusLaserPower_textCtrl.GetValue())
        self.microscope.focusParams['autofocusExpTime'] = \
            float(self.autofocusExpTime_textCtrl.GetValue()) * 1.e-3
        self.microscope.focusParams['autofocusOffset'] = \
            int(self.autofocusOffset_textCtrl.GetValue())
    
        
    def update(self):
        self.positionRange_textCtrl.SetValue( \
                    str(self.microscope.focusParams['positionRange'] * 1.e6))
        self.threshold_textCtrl.SetValue( \
                    str(self.microscope.focusParams['threshold']))
        self.refocusLaserPower_textCtrl.SetValue( \
                    str(self.microscope.focusParams['refocusLaserPower']))
        self.refocusExpTime_textCtrl.SetValue( \
                    str(self.microscope.focusParams['refocusExpTime'] * 1.e3))
        self.autofocusZstep_textCtrl.SetValue( \
                    str(self.microscope.focusParams['autofocusZstep'] * 1.e9))
        self.autofocusZrange_textCtrl.SetValue( \
                    str(self.microscope.focusParams['autofocusZrange'] * 1.e9))
        self.autofocusLaserPower_textCtrl.SetValue( \
                    str(self.microscope.focusParams['autofocusLaserPower']))
        self.autofocusExpTime_textCtrl.SetValue( \
                    str(self.microscope.focusParams['autofocusExpTime'] * 1.e3))
        self.autofocusOffset_textCtrl.SetValue( \
                    str(self.microscope.focusParams['autofocusOffset']))