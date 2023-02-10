from MicroscopyPython.FormBuilder._rotatorControlWindow import _RotatorControlWindow
import MicroscopyPython as M
#import wx
#class for control of the rotator window
#all units are in degree

class RotatorControlWindow(_RotatorControlWindow):
	def __init__(self,rotator,pos,title = 'Rotator Control'):
		"""@param pos: 2-tuple of integers"""
		_RotatorControlWindow.__init__(self,\
			parent=M.getShell())
			
		#move to position
		if len(pos) == 2:
			self.Move(pos)
		
		self.SetTitle(title)
		
		self.rotator = rotator
		
		self.textCtrls = [self.tc_relAngle]
		
		self.textCtrls[0].SetValue(str(0))
		self.tc_relAngleValue = 0
		
		self.tc_angleChange.SetValue(str(5))
		self.tc_angleChangeValue = 5
		
		self.rotator.controlWindow = self
		
		# These movement ids are used to detect in which
		# direction the rotator should move when a certain key
		# is pressed. They are used by setPositionerKeyTable to
		# generate different events for different movements.
		
		#self.movementIds = {
		#	'plus' : wx.NewId(),
		#	'minus' : wx.NewId()}
		
		
		self.updateOpenCloseCheckBox()
		self.Show()
	
	def onOpenClose( self, event ):
		"""Event handler for the open checkbox.
		
		Calls self.rotator.open() or self.rotator.close()"""
		state = self.openCloseCheckBox.Get3StateValue()
		if state == 0:	# close
			self.rotator.close(updateGUI = False)
			#log('rotator.close()')
		elif state == 1:	# open
			self.rotator.open(updateGUI = False)
			#log('rotator.open()')
	
	def onRelAngleChange( self, event ):
		value = self.tc_relAngle.GetValue()
		try:
			#if text-control-value can be converted to a number
			#show and save it as a float 
			self.tc_relAngleValue = float(value)%360.0
			self.rotator.moveAbs([self.tc_relAngleValue])
			self.tc_relAngle.SetValue(str(self.tc_relAngleValue))
		except:
			self.tc_relAngle.SetValue(str(self.tc_relAngleValue))
			
	
	def onAngleChangeChange( self, event ):
		value = self.tc_angleChange.GetValue()
		try:
			#if text-control-value can be converted to a number
			#show and save it as a float 
			self.tc_angleChangeValue = float(value)
		except:
			self.tc_angleChange.SetValue(str(self.tc_angleChangeValue))
		
	def onMinus( self, event ):
		self.tc_relAngleValue -= self.tc_angleChangeValue
		self.rotator.moveRel([-self.tc_angleChangeValue])
		self.tc_relAngleValue %= 360.0
		self.tc_relAngle.SetValue(str(self.tc_relAngleValue))
		
		
	
	def onPlus( self, event ):
		self.tc_relAngleValue += self.tc_angleChangeValue
		self.rotator.moveRel([self.tc_angleChangeValue])
		self.tc_relAngleValue %= 360.0
		self.tc_relAngle.SetValue(str(self.tc_relAngleValue))
		
	def onZero( self, event ):
		self.rotator.zero()
		self.tc_relAngleValue = 0.0
		self.tc_relAngle.SetValue(str(self.tc_relAngleValue))
		
	def updateOpenCloseCheckBox(self):
		if self.rotator.opened:
			self.openCloseCheckBox.Set3StateValue(1)
		else:
			self.openCloseCheckBox.Set3StateValue(0)
	
	def updateCoordinates(self):
		self.tc_relAngleValue = self.rotator.position[0]
		self.tc_relAngle.SetValue(str(self.tc_relAngleValue))
	
	def update(self,*args):
		"""Updates the parts of the GUI specified in *args. 
			@param *args: arguments, that control, which part of the gui
			is updated! If no arguments are passed, every part is updated!
			Entries can be: 'checkBox' or 'textControls'"""
		
		if 'checkBox' in args or not args:
			self.updateOpenCloseCheckBox()
		if 'textControls' in args or 'Coordinates' in args \
			or 'setParams' in args or not args:
			self.updateCoordinates()
		
		
		