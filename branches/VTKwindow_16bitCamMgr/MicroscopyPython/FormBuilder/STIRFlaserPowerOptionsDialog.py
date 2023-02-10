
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
		self.simLaserPowerMin_textCtrl.SetValue(str(lpParams['minPower']*1000))
		self.simLaserPowerMax_textCtrl.SetValue(str(lpParams['maxPower']*1000))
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
		min = float(self.simLaserPowerMin_textCtrl.GetValue())*1.e-3
		max = float(self.simLaserPowerMax_textCtrl.GetValue())*1.e-3
		tau = float(self.simLaserPowerTau_textCtrl.GetValue())
		nr = int(self.Parent.simReps_textCtrl.GetValue())
		self.values = self.microscope.calculateLaserPower(min, max, tau, nr)
		self.simLaserPowerValues_textCtrl.Clear()
		for val in self.values:
			self.simLaserPowerValues_textCtrl.AppendText( \
											'{0:.2f}'.format(val*1000) + ', ')
		
		# storing the values
		self.Parent.laserPowerParams['minPower'] = min
		self.Parent.laserPowerParams['maxPower'] = max
		self.Parent.laserPowerParams['tau'] = tau
	
	def onSimLaserPowerOKButtonClick(self, event):
		self._onTextEnterCalculateValues()
		self.Destroy()
	
