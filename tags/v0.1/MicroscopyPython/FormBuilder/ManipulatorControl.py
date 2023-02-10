#!/usr/bin/env python
# -*- coding: iso-8859-1 -*-

import wx
import numpy as N
from _ManipulatorControl import _ManipulatorControl

class ManipulatorControl(_ManipulatorControl):
	def __init__(self, parent, manipulator, pos = wx.DefaultPosition):
		_ManipulatorControl.__init__(self, parent)
		self.manipulator = manipulator
		self.manipulator.controlWindow = self
		self.doubleTrapParams = {}
		
		self.statusBar.SetStatusText("Press 'S' to stop trajectory, 'C' to continue")
		
		# events
		self.manipulator.cameraManager.cameraWindow.win.Bind(wx.EVT_MIDDLE_DOWN, \
			self.OnMoveAbsOnMiddleClick)
		self._generateHologramWithMiddleClick = False
		self._posList = []
		self.manipulator.cameraManager.cameraWindow.win.Bind(wx.EVT_KEY_DOWN, \
			self.OnKeyDown)
		
		self.SetPosition(pos)
		self.Show()
	
	def update(self, *args):
		if 'DoubleTrap' in args or args==[]:
			self.radius_textCtrl.SetValue(repr(self.doubleTrapParams['radius'] * 1e6))
			self.steps_textCtrl.SetValue(repr(self.doubleTrapParams['steps']))
			self.center_textCtrl0.SetValue(repr(self.doubleTrapParams['center'][0] * 1e6))
			self.center_textCtrl1.SetValue(repr(self.doubleTrapParams['center'][1] * 1e6))
			self.center_textCtrl2.SetValue(repr(self.doubleTrapParams['center'][2] * 1e6))
			self.plane_normal_textCtrl0.SetValue(repr(self.doubleTrapParams['plane_normal'][0]))
			self.plane_normal_textCtrl1.SetValue(repr(self.doubleTrapParams['plane_normal'][1]))
			self.plane_normal_textCtrl2.SetValue(repr(self.doubleTrapParams['plane_normal'][2]))
			self.scaling_textCtrl0.SetValue(repr(self.doubleTrapParams['scaling'][0]))
			self.scaling_textCtrl1.SetValue(repr(self.doubleTrapParams['scaling'][1]))
			self.scaling_textCtrl2.SetValue(repr(self.doubleTrapParams['scaling'][2]))
			self.waitFor_textCtrl.SetValue(repr(self.doubleTrapParams['waitFor']))
		
		if 'moveMirrorsWithLeftDrag' in args or args==[]:
			self.moveMirrorsWithLeftDragCheckBox.SetValue( \
				self.manipulator._moveTrapAccordingToDrag)
	
	def OnGenerateDoubleTrap( self, event ):
		radius = float(self.radius_textCtrl.GetLineText(0)) * 1e-6
		steps = int(self.steps_textCtrl.GetLineText(0))
		center = (float(self.center_textCtrl0.GetLineText(0)) * 1e-6, \
			float(self.center_textCtrl1.GetLineText(0)) * 1e-6, \
			float(self.center_textCtrl2.GetLineText(0)) * 1e-6)
		plane_normal = (float(self.plane_normal_textCtrl0.GetLineText(0)), \
			float(self.plane_normal_textCtrl1.GetLineText(0)), \
			float(self.plane_normal_textCtrl2.GetLineText(0)))
		scaling = (float(self.scaling_textCtrl0.GetLineText(0)), \
			float(self.scaling_textCtrl1.GetLineText(0)), \
			float(self.scaling_textCtrl2.GetLineText(0)))
		waitFor = float(self.waitFor_textCtrl.GetLineText(0))
		self.doubleTrapParams['radius'] = radius
		self.doubleTrapParams['steps'] = steps
		self.doubleTrapParams['center'] = center
		self.doubleTrapParams['plane_normal'] = plane_normal
		self.doubleTrapParams['scaling'] = scaling
		self.doubleTrapParams['waitFor'] = waitFor
		self.manipulator.rotateTrapPairOnSphere(radius, steps, center, \
			plane_normal, scaling, waitFor, angle_phi = N.pi)
		self.update('DoubleTrap')
	
	def OnMoveMirrorsWithLeftDrag( self, event ):
		on = self.moveMirrorsWithLeftDragCheckBox.GetValue()
		self.manipulator.moveTrapAccordingToDrag(on)
	
	# for compatibility with PFM
	def updateDragging(self, state):
		self.update('moveMirrorsWithLeftDrag')
	
	def OnMoveAbsOnMiddleClick(self, event):
		if self._generateHologramWithMiddleClick:
			wxPos = event.GetPosition().Get()
			pos = N.zeros((3,1))
			pos[0:2,0] = self.manipulator.camera.wxIndicesToCoordinates(wxPos)
			slmPos = self.manipulator.extractLaserPositions(pos, \
				self.manipulator.slm)
			self._posList.append(slmPos)
			if not event.ShiftDown():
				posArray = N.concatenate(self._posList, axis = 1)
				self.manipulator.moveAbs(posArray)
				self._posList = []
	
	def OnGenerateHologramWithMiddleClick( self, event ):
		on = self.generateHologramWithMiddleClickCheckBox.GetValue()
		self._generateHologramWithMiddleClick = on
	
	def OnKeyDown(self, event):
		keycode = event.GetKeyCode()
		#print(keycode)
		if keycode == 83: # 's'
			self.manipulator.stopTrajectory()
		if keycode == 67: # 'c'
			self.manipulator.continueTrajectory()
		event.Skip()