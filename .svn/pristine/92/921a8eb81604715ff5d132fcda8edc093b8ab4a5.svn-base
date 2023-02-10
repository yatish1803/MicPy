import wx
import os
from _LoggerControl import _LoggerControl
import MicroscopyPython as M


class LoggerControlDropTarget(wx.FileDropTarget):
	def __init__(self, loggerControl):
		wx.FileDropTarget.__init__(self)
		self.loggerControl = loggerControl
		self.logger = loggerControl.logger
	
	def OnDropFiles(self, x, y, filenames):
		scripts = []
		for fname in filenames:
			name, _ = os.path.splitext(os.path.basename(fname))
			scripts.append(name)
		self.loggerControl.scriptList.Clear()
		self.loggerControl.scriptList.InsertItems(scripts, 0)
		self.logger.easyLog(scripts=scripts)


class LoggerControl(_LoggerControl):
	def __init__(self, logger):
		_LoggerControl.__init__(self, parent=M.getShell())
		self.logger = logger
		
		self.scriptList.SetDropTarget(LoggerControlDropTarget(self))
		
		self.Show()
	
	def OnNewMeasurement(self, evt):
		num = int(self.numberTextCtrl.GetValue())
		name = self.nameTextCtrl.GetValue()
		self.logger.newMeasurement(num, name)
	
	def OnNextMeasurementButton(self, evt):
		self.logger.nextMeasurement()
		self.numberTextCtrl.SetValue(str(self.logger.measurementNumber))
	
	def OnEasyLog(self, evt):
		self.logger.easyLog()