from MicroscopyPython import Definitions
from MicroscopyPython.Core import info
from _PositionerControlWindow import _PositionerControlWindow
from time import sleep
import MicroscopyPython as M
import numpy as N
import wx.lib.newevent
from math import *

(UpdateGuiEvent, EVT_UPDATE_GUI) = wx.lib.newevent.NewEvent()

class PositionerControlWindowScanMirror(_PositionerControlWindow):
	"""A window to control a positioner.
	
	This window interacts with a positioner in two directions. Widgets
	of the window can be used to change the state of the positioner
	and when the positioner state is changed by a script, the widgets
	of this window are changed accordingly."""
	def __init__(self, positioner, pos=(-1,-1), title = 'Position control Scan\
	 Mirror'):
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
		
		self.sliders = [self.dirSlider, self.radSlider]
		
		self.textCtrls = [self.dirTextCtrl, self.radTextCtrl]
		
	
		# After the following command the positioner knows which
		# window to update if the positioner's parameters are
		# changed from a script.
		self.positioner.controlWindow = self
	
		self.Bind(EVT_UPDATE_GUI, self.OnUpdate)
		
		self.update()
		self.Show()
	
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
		if 'moveAbsScanMirror' in args or not args:
			self.updateSliders()
			self.updateCoordinates()
#		if 'openClose' in args or not args:
#			self.updateOpenCloseCheckBox()			
			
	def updateSliders(self):
		ranges = self.positioner.coordinateRanges
		pos = self.positioner.position - ranges[0]
		pos = 1000 * pos / (ranges[1] - ranges[0])
		for dim in range(self.positioner.numberOfAxes):
			self.sliders[dim].SetValue(N.nan_to_num(pos).astype(N.int)[dim])
	
	def updateCoordinates(self):
		for dim in range(self.positioner.numberOfAxes): # dim is 0 or 1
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
		type = evt.GetEventType() # e.g. wx.EVT_SPINCTRL
		
		# Depending on the event type we need to read the
		# sliders or the text widgets.
		if type == wx.wxEVT_SCROLL_THUMBTRACK:
			dim = self.sliders.index(evt.GetEventObject()) # dim is 0 or 1
			# get old position from positioner:
			positionxy = self.positioner.position.copy()
			# convert position from [x, y] to [direction, radius]
			position = [degrees(atan((positionxy[1]/positionxy[0]))), \
					sqrt(pow(positionxy[0], 2)+pow(positionxy[1], 2))]
		
			# from slider position (0->1000, corresponds to complete coordinate
			# range) calculate new coordinate position
			value = self.sliders[dim].GetValue()
			if dim == 0:
				ranges = 360
			else:
				ranges = self.positioner.coordinateRanges # equals radius
# 			ranges = N.array(((0, 0),\
# 							 (360, radius)))
			value *= (ranges[1, dim] - ranges[0, dim]) / 1000.0
			value += ranges[0, dim]
			
			position[dim] = value
			
			self.positioner.moveAbsScanMirror(position)
			# The sliders are already up to date, so we
			# only need to update the text widgets.
 			self.updateCoordinates()
		
# 		elif type == wx.wxEVT_COMMAND_TEXT_ENTER:
# 			# The position variable will store the new position
# 			# of the positioner
# 			position = N.zeros(self.positioner.numberOfAxes)
# 			for dim in range(self.positioner.numberOfAxes):
# 				position[dim] = 1e-6 * \
# 					float(self.textCtrls[dim].GetLineText(0))
# 			self.positioner.moveAbsScanMirror(position)
# 			#info('positioner.moveAbs(' + repr(position) + ')')
# 			# The text widgets are already up to date, so
# 			# we only need to update the sliders.
# 			self.updateSliders()
		
		
	def getPositionValues(self):
		"""returns the values of the position text fields"""
		returnValue = []
		for indx in range(len(self.textCtrls)):
			returnValue.append(self.textCtrls[indx].GetValue())
		return returnValue
	
	def setPositionerKeyTable(self, window):
		setPositionerKeyTable(window, self)