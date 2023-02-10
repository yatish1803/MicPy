from MicroscopyPython.FormBuilder._MiserbOrientationControl import _MiserbOrientationControl
import wx
import numpy as N
##########for closer precision the slider goes from 0 to 10000
##########100% corresponds to 10000

class MiserbOrientationControl(_MiserbOrientationControl):
	
	def __init__(self, parent, miserbOrientation, pos, title = 'MISERB Orientation Control'):
		
		_MiserbOrientationControl.__init__(self, parent)
		
		if (type(pos)==type(())) and len(pos) == 2:
			self.Move(pos)
		
		self.SetTitle(title)
		
		self.mo	= miserbOrientation
		
		self.update()
		self.Show()
			
			
	def onStoreRef(self, event):
		self.mo.storeRefPosition()
		
	def onStart(self, event):
		self.mo.startListeningToStage()
		
	def onStop(self, event):
		self.mo.stopListeningToStage()
		
	
	def update(self,*args):
		"""updates the GUI-Control-Units like slider, TextControl and CheckBox
			with the actual settings of the laserUnit"""
		
		if 'all' in args or args==():
			
			self.tc_refPos.SetValue("(%.1f, %.1f, %.1f)" \
									 %(self.mo.refPos[0], self.mo.refPos[1], self.mo.refPos[2]))
			
			self.tc_dy.SetValue("%.1f" %(self.mo.dy) )
			self.tc_dzLeft.SetValue("%.1f" %(self.mo.dzLeft) )
			self.tc_dzRight.SetValue("%.1f" %(self.mo.dzRight) )
			
			if self.mo.listening:
				self.t_state.SetLabel('Tracking ACTIVE')
				self.t_state.SetBackgroundColour((0,255,0))
				#self.t_state.SetForegroundColour((0,255,0))
			else:
				self.t_state.SetLabel('Tracking NOT active')
				self.t_state.SetBackgroundColour((218,208,200))
				
			self.t_state.Refresh()