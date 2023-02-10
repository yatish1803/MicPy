from MicroscopyPython.wxGlade._LaserControlWindow import _LaserControlWindow
import MicroscopyPython as M
import wx.lib.newevent


(UpdateGuiEvent, EVT_UPDATE_GUI) = wx.lib.newevent.NewEvent()


class LaserControlWindow(_LaserControlWindow):
	def __init__(self, laser):
		_LaserControlWindow.__init__(self, parent=M.getShell())
		self.laser = laser
		self.laser.controlWindow = self
		self.Bind(EVT_UPDATE_GUI, self.OnUpdate)
		self.update()
		self.Show()
		
	def onLaserOnOff(self, evt):
		if self.onOffButton.GetValue():
			self.laser.setState("on")
		else:
			self.laser.setState("off")
		
	def onLaserPowerText(self, evt):
		power = float(self.powerTextCtrl.GetValue()) / 1000
		self.laser.setPower(power)
		
	def onLaserPowerSlider(self, evt):	
		value = self.powerSlider.GetValue()
		power = self.laser.maxPower * value / 1000.0
		self.laser.setPower(power)
	
	def update(self, *args):
		"""Updates those parts of the GUI specified in *args. 
			
			@param *args: arguments, that control, which part of the gui
			is updated! If no arguments are passed, every part is updated.
			
			Update is not called directly, but via an UpdateGuiEvent. This is 
			essential when update is called from another thread and the main 
			thread is waiting for this thread to join()."""
		wx.PostEvent(self, UpdateGuiEvent(args = args))
		
	def OnUpdate(self, event):
		args = event.args
		
		if 'setPower' in args or not args: 
			self.powerTextCtrl.SetValue('%.4g' % (self.laser.power * 1000))
			value = self.laser.power / self.laser.maxPower * 1000.0
			self.powerSlider.SetValue(value)
			label = '%.3g' % self.laser.outputVoltage
			self.outputVoltageLabel.SetLabel(label)
		
		if 'setState' in args or not args: 
			self.onOffButton.SetValue('on' == self.laser.state)
			self.onOffButton.SetLabel(self.laser.state)
			label = '%.3g' % self.laser.outputVoltage
			self.outputVoltageLabel.SetLabel(label)

class LaserControlWindowUSBPCI(LaserControlWindow):
	def __init__(self, laser):
		LaserControlWindow.__init__(self, laser)
		
	def OnUpdate(self, event):
		args = event.args
		
		if 'setPower' in args or not args: 
			self.powerTextCtrl.SetValue('%.4g' % (self.laser.power * 1000))
			value = self.laser.power / self.laser.maxPower * 1000.0
			self.powerSlider.SetValue(value)
			label = '%.3g' % self.laser.outputVoltage
			self.outputVoltageLabel.SetLabel(label)
		
		if 'setState' in args or not args:
			if self.laser.setState == 'on': 
				self.onOffButton.SetValue(True)
				self.onOffButton.SetLabel(self.laser.state)
				label = '%.3g' % self.laser.outputVoltage
				self.outputVoltageLabel.SetLabel(label)
			else:
				self.onOffButton.SetValue(False)
				self.onOffButton.SetLabel(self.laser.state)
				label = '0'
				self.outputVoltageLabel.SetLabel(label)