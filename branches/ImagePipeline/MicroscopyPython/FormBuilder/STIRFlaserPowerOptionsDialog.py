
from _STIRFlaserPowerOptionsDialog import _STIRFlaserPowerOptionsDialog
import wx

class STIRFlaserPowerOptionsDialog(_STIRFlaserPowerOptionsDialog):
    """parent must be STIRFcontrolWindow! """
    def __init__(self, parent, microscope, pos = wx.DefaultPosition):
        _STIRFlaserPowerOptionsDialog.__init__(self, parent)
        self.microscope = microscope
        self.simLaserPowerNumber_textCtrl.SetValue( \
            self.Parent.simReps_textCtrl.GetValue())
        self.simLaserPowerNumber_textCtrl.Disable()
        lpParams = self.Parent.laserPowerParams
        self.simLaserPowerMin_textCtrl.SetValue(str(lpParams['minPower']))
        self.simLaserPowerMax_textCtrl.SetValue(str(lpParams['maxPower']))
        self.simLaserPowerTau_textCtrl.SetValue(str(lpParams['tau']))
        self.values = []
        self._onTextEnterCalculateValues()
        
    def onSimLaserPowerMinTextEnter(self, event):
        self._onTextEnterCalculateValues()
    
    def onSimLaserPowerMaxTextEnter(self, event):
        self._onTextEnterCalculateValues()
    
    def onSimLaserPowerTauTextEnter(self, event):
        self._onTextEnterCalculateValues()
        
    def _onTextEnterCalculateValues(self):
        min = float(self.simLaserPowerMin_textCtrl.GetValue())
        max = float(self.simLaserPowerMax_textCtrl.GetValue())
        tau = float(self.simLaserPowerTau_textCtrl.GetValue())
        nr = int(self.Parent.simReps_textCtrl.GetValue())
        self.values = self.microscope.calculateLaserPower(min, max, tau, nr)
        self.simLaserPowerValues_textCtrl.Clear()
        for val in self.values:
            self.simLaserPowerValues_textCtrl.AppendText( \
                                                '{0:.2f}'.format(val) + ', ')
        
        # storing the values
        self.Parent.laserPowerParams['minPower'] = min
        self.Parent.laserPowerParams['maxPower'] = max
        self.Parent.laserPowerParams['tau'] = tau
    
    def onSimLaserPowerOKButtonClick(self, event):
        self.Destroy()
    
