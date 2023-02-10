
from _STIRFstopImagingDialog import _STIRFstopImagingDialog
import wx

class STIRFstopImagingDialog(_STIRFstopImagingDialog):

	def __init__(self, parent, pos = wx.DefaultPosition):
		_STIRFstopImagingDialog.__init__(self, parent)
		self.option = 'dismiss'
	
	def onDismissButtonClick(self, event):
		self.option = 'dismiss'
		self.Destroy()
	
	def onSaveButtonClick(self, event):
		self.option = 'save'
		self.Destroy()
	

