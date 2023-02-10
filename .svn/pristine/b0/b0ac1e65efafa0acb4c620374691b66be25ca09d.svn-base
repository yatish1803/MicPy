#!/usr/bin/env python
# -*- coding: iso-8859-1 -*-

from _ManipulatorControl import _ManipulatorControl
import MicroscopyPython as M
import numpy as N
import wx

class ManipulatorControl(_ManipulatorControl):
	def __init__(self, manipulator, pos=(-1,-1)):
		_ManipulatorControl.__init__(self, parent=M.getShell())
		self.manipulator = manipulator
		self.manipulator.controlWindow = self
		self.doubleTrapParams = {}
		
		self.statusBar.SetStatusText("Press 'S' to stop trajectory, 'C' to continue")
		
		# events
		self.manipulator.cameraManager.cameraWindow.win.Bind(wx.EVT_MIDDLE_DOWN, \
			self.OnMoveAbsOnMiddleClick)
		self._generateHologramWithMiddleClick = False
		self._posArray = N.zeros((3,0))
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
			# get position defined by middle click
			wxPos = event.GetPosition().Get()
			pos = N.zeros((3,1))
			pos[0:2,0] = self.manipulator.camera.wxIndicesToCoordinates(wxPos)
			slmPos = self.manipulator.extractLaserPositions(pos, \
				self.manipulator.slm)
			# if cmd is pressed use present positions and add or remove a trap
			if event.CmdDown():
				self._posArray = self.manipulator.slm.getPositions()
				pixelTolerance = N.ones((2,1)) * 10
				oldWxPos = self.manipulator.camera.coordinatesToWxIndices( \
					self._posArray)
				dist = N.array(wxPos).reshape((2,1)) - oldWxPos
				mask = (N.abs(dist) < N.abs(pixelTolerance)).all(axis=0)
				if mask.any():
					pick = N.logical_not(mask)
					self._posArray = self._posArray[:,pick]
				else:
					self._posArray = N.hstack((self._posArray, slmPos))
			else: # append it to list
				self._posArray = N.hstack((self._posArray, slmPos))
			# or empty list and move if shift is not pressed
			if not event.ShiftDown():
				self.manipulator.moveAbs(self._posArray)
				self._posArray = N.zeros((3,0))			
	
	def OnGenerateHologramWithMiddleClick( self, event ):
		on = self.generateHologramWithMiddleClickCheckBox.GetValue()
		self._generateHologramWithMiddleClick = on
	
	def OnKeyDown(self, event):
		keycode = event.GetKeyCode()
		#print(keycode)
		if keycode == 83: # 's'
			self.manipulator.stopTrajectory()
			event.Skip()
		if keycode == 67: # 'c'
			self.manipulator.continueTrajectory()
			event.Skip()