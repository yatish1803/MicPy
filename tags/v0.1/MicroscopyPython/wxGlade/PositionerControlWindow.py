from MicroscopyPython import Definitions
from MicroscopyPython.Utilities import log
from _PositionerControlWindow import _PositionerControlWindow
from time import sleep
import MicroscopyPython as M
import numpy as N
import wx
import wx.lib.newevent

(UpdateGuiEvent, EVT_UPDATE_GUI) = wx.lib.newevent.NewEvent()

def setPositionerKeyTable(window, controlWindow):
	"""Set the hotkeys for positioner movement.
	
	This function will set hotkeys for the wx.Frame window. The
	hotkeys are defined in Definitions.Positioners.keyMapping. It is
	possible to set the same hotkeys for different windows so
	that the positioner can be controlled even if the focus is not on
	the positionerControlWindow."""
	keyTable = []
	for movement, id in controlWindow.movementIds.items():
		keyTable.append((wx.ACCEL_NORMAL, Definitions.Positioners. \
			keyMapping[movement], id))
		func = lambda evt, movement = movement : \
			controlWindow.step(movement, evt)
		window.Bind(wx.EVT_MENU, func, id = id)
	
	wxKeyTable = wx.AcceleratorTable(keyTable)
	
	# workaround for wx-bug:
	# window needs a menu bar so that AcceleratorTable works
	# can be removed with wx > 2.8.9.2
	window.SetMenuBar(wx.MenuBar())

	window.SetAcceleratorTable(wxKeyTable)

class PositionerControlWindow(_PositionerControlWindow):
	"""A window to control a positioner.
	
	This window interacts with a positioner in two directions. Widgets
	of the window can be used to change the state of the positioner
	and when the positioner state is changed by a script, the widgets
	of this window are changed accordingly."""
	def __init__(self, positioner, pos, title = 'Position control'):
		"""Constructor.
		
		positioner: the positioner to be controlled
		pos: screen position in pixel"""
		_PositionerControlWindow.__init__(self, \
			parent = M.getShell(), pos = pos)
		
		self.SetTitle(title)
		
		self.positioner = positioner
		
		# These movement ids are used to detect in which
		# direction the positioner should move when a certain key
		# is pressed. They are used by setPositionerKeyTable to
		# generate different events for different movements.
		self.movementIds = {
			'right' : wx.NewId(),
			'left' : wx.NewId(),
			'front' : wx.NewId(),
			'back' : wx.NewId(),
			'up' : wx.NewId(),
			'down' : wx.NewId()}
		
		self.sliders = [self.xSlider, self.ySlider, self.zSlider]
		
		self.textCtrls = [self.xTextCtrl, self.yTextCtrl, \
			self.zTextCtrl]
		
		if self.positioner.numberOfAxes > 3:
			self.numberOfAxes = 3
		else:
			self.numberOfAxes = self.positioner.numberOfAxes
			
		for dim in range(self.numberOfAxes):
			self.sliders[dim].Enable()
			self.textCtrls[dim].Enable()
			if self.positioner.sliderInversion[dim]:
				style = self.sliders[dim].GetWindowStyle()
				self.sliders[dim].SetWindowStyle(style | wx.SL_INVERSE)
		
		# The following lists are used to decide which 
		# stepsize should be used for which movement.
		self.lateral = ['right', 'left', 'front', 'back']
		self.axial = ['up', 'down']
		
		# These are the stepsizes defined in the
		# lateralRadioBox and the axialRadioBox.
		self.stepSizes = [10e-9, 100e-9]
		
		# After the following command the positioner knows which
		# window to update if the positioner's parameters are
		# changed from a script.
		self.positioner.controlWindow = self
		
		setPositionerKeyTable(self, self)
		
		self.updateOpenCloseCheckBox()
		
		self.centerButton.Bind(wx.EVT_MIDDLE_DOWN, self.onSlowCenter)
		self.centerButton.Bind(wx.EVT_MIDDLE_UP, self.onStopSlowCenter)
		toolTip = wx.ToolTip('Press and hold middle mouse button\n' + \
			'for slow movement to center')
		self.centerButton.SetToolTip(toolTip)
		
		self.onChangeStepSize()
		
		self.Bind(EVT_UPDATE_GUI, self.OnUpdate)
		
		self.update()
		self.Show()
	
	def onChangeStepSize(self, evt = None):
		mode = self.lateralRadioBox.GetSelection()
		if mode == 2:	# user defined stepsize
			self.lateralStepSize = 1e-9 * float(self. \
				lateralTextCtrl.GetLineText(0))
		else:
			self.lateralStepSize = self.stepSizes[mode]
		
		mode = self.axialRadioBox.GetSelection()
		if mode == 2: 	# user defined stepsize
			self.axialStepSize = 1e-9 * float(self. \
				axialTextCtrl.GetLineText(0))
		else:
			self.axialStepSize = self.stepSizes[mode]
		
	def step(self, movement, evt):
		"""Event handler for key events.
		
		This method is called when one of the special keys
		in M.Definitions.Positions.keyMapping is pressed. The
		function setPositionerKeyTable makes sure that the correct
		movement is passed."""
		
		# At first let's see if we have a lateral or an axial
		# movement. We have to chose the stepsize
		# accordingly.
		if movement in self.lateral:
			stepSize = self.lateralStepSize
		
		if movement in self.axial:
			stepSize = self.axialStepSize
		
		# Now we have to find the displacement in x, y, z
		# that corresponds to the desired movement.
		direction = self.positioner.directions[movement]
		
		# The displacement is a combination of the stepsize
		# and the direction.
		displacement = stepSize * direction
		
		# Now we make the movement and let the positioner update
		# the sliders and the text displays.
		self.positioner.moveRel(displacement, updateGUI = True)
		
		# If we want these actions to be logged, we can
		# uncomment the following line. This will fill up the
		# logwindow quite fast, though.
		#~ log('positioner.moveRel(' + \
			#~ repr(displacement) + ')')
			
	def update(self, *args):
		"""Updates those parts of the GUI specified in *args. 
			
			@param *args: arguments, that control, which part of the gui
			is updated! If no arguments are passed, every part is updated.
			
			Update is not called directly, but via an UpdateGuiEvent. This is 
			essential when update is called from another thread and the main 
			thread is waiting for this thread to join()."""
		wx.PostEvent(self, UpdateGuiEvent(args = args))
	
	def OnUpdate(self, evt):
		args = evt.args 
		if 'slider' in args or not args:
			self.updateSliders()
		if 'textControls' in args or 'Coordinates' in args \
			or 'setParams' in args or not args:
			self.updateCoordinates()
		if 'moveAbs' in args or not args:
			self.updateSliders()
			self.updateCoordinates()
		if 'openClose' in args or not args:
			self.updateOpenCloseCheckBox()			
			
	def updateSliders(self):
		ranges = self.positioner.coordinateRanges
		pos = self.positioner.position - ranges[0]
		pos = 1000 * pos / (ranges[1] - ranges[0])
		for dim in range(self.numberOfAxes):
			self.sliders[dim].SetValue(N.nan_to_num(pos).astype(N.int)[dim])
	
	def updateCoordinates(self):
		for dim in range(self.numberOfAxes):
			self.textCtrls[dim].Clear()
			self.textCtrls[dim].write(repr(N.round( \
				1e6 * self.positioner.position[dim], 5))[:7])
	
	def onSetPosition(self, evt):
		"""Event handler for slider and text events.
		
		This method is called when a slider is moved or the
		Enter key is pressed. The positioner is moved accordingly
		and the widgets that are *not* the sender of the
		event are updated."""
		
		# We need the type to see if a slider was moved or
		# the Enter key was pressed.
		type = evt.GetEventType()
		
		# Depending on the event type we need to read the
		# sliders or the text widgets.
		if type == wx.wxEVT_SCROLL_THUMBTRACK:
			dim = self.sliders.index(evt.GetEventObject())
			# get old position from positioner:
			position = self.positioner.position.copy()
			
			value = self.sliders[dim].GetValue()
			ranges = self.positioner.coordinateRanges
			value *= (ranges[1, dim] - ranges[0, dim]) / 1000.0
			value += ranges[0, dim]
			
			position[dim] = value
			
			self.positioner.moveAbs(position)
			# The sliders are already up to date, so we
			# only need to update the text widgets.
			self.updateCoordinates()
		
		elif type == wx.wxEVT_COMMAND_TEXT_ENTER:
			# The position variable will store the new position
			# of the positioner
			position = N.zeros(self.positioner.numberOfAxes)
			for dim in range(self.numberOfAxes):
				position[dim] = 1e-6 * \
					float(self.textCtrls[dim].GetLineText(0))
			self.positioner.moveAbs(position)
			log('positioner.moveAbs(' + \
				repr(position) + ')')
			# The text widgets are already up to date, so
			# we only need to update the sliders.
			self.updateSliders()
	
	def onCenter(self, evt):
		"""Event handler for the center button.
		
		Calls self.positioner.center()"""
		self.positioner.center()
		log('positioner.center()')
	
	def onSlowCenter(self, evt):
		self.slowToCenter = True
		
		# self.slowToCenter will be to False by self.onStopSlowCenter
		while self.slowToCenter:
			self.positioner.stepToCenter(self.lateralStepSize)
			sleep(0.05)
			wx.Yield()
	
	def onStopSlowCenter(self, evt):
		self.slowToCenter = False
		
	def onOpenClose(self, evt):
		"""Event handler for the open checkbox.
		
		Calls self.positioner.open() or self.positioner.close()"""
		state = self.openCloseCheckBox.Get3StateValue()
		if state == 0:	# close
			self.positioner.close(updateGUI = False)
			log('positioner.close()')
		elif state == 1:	# open
			self.positioner.open(updateGUI = False)
			log('positioner.open()')
	
	def updateOpenCloseCheckBox(self):
		if self.positioner.opened:
			self.openCloseCheckBox.Set3StateValue(1)
		else:
			self.openCloseCheckBox.Set3StateValue(0)
	
	def getPositionValues(self):
		"""returns the values of the position text fields"""
		returnValue = []
		for indx in range(len(self.textCtrls)):
			returnValue.append(self.textCtrls[indx].GetValue())
		return returnValue