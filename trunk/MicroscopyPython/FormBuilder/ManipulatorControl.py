#!/usr/bin/env python
# -*- coding: iso-8859-1 -*-

from _ManipulatorControl import _ManipulatorControl
import MicroscopyPython as M
import numpy as N
import wx #@UnusedImport
import wx.lib.newevent

(UpdateGuiEvent, EVT_UPDATE_GUI) = wx.lib.newevent.NewEvent()


class ManipulatorControl(_ManipulatorControl):
	def __init__(self, manipulator):
		_ManipulatorControl.__init__(self, parent=M.getShell())
		self.manipulator = manipulator
		self.manipulator.controlWindow = self
		self.doubleTrapParams = {}
		
		self.statusBar.SetStatusText("Press 'S' to stop trajectory, 'C' to continue")
		
		self._generateHologramWithMiddleClick = True
		self._posArray = N.zeros((3,0))
		
		# events
		win = self.manipulator.cameraManager.cameraWindow.win
		win.Bind(wx.EVT_MIDDLE_DOWN, self.OnMoveAbsOnMiddleClick)
		win.Bind(wx.EVT_KEY_DOWN, self.OnKeyDown)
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
		if 'Interaction' in args or not args:
			self.moveMirrorsWithLeftDragCheckBox.SetValue( \
				self.manipulator._moveTrapAccordingToDrag)
			self.generateHologramWithMiddleClickCheckBox.SetValue( \
				self._generateHologramWithMiddleClick)
		if 'Step distance' in args or not args:
			trajectory = self.manipulator.getCurrentTrajectory()
			if trajectory:
				dx = trajectory.getMaxDistanceBetweenPoints()
				text = ''
				for i in dx:
					text += '{0:.1f}, '.format(i * 1e6)
				self.stepDistanceText.SetValue(text)			
	
	def OnRotate( self, event ):
		steps = int(self.steps_textCtrl.GetLineText(0))
		center = (float(self.center_textCtrl0.GetLineText(0)) * 1e-6, \
			float(self.center_textCtrl1.GetLineText(0)) * 1e-6, \
			float(self.center_textCtrl2.GetLineText(0)) * 1e-6)
		plane_normal = (float(self.plane_normal_textCtrl0.GetLineText(0)), \
			float(self.plane_normal_textCtrl1.GetLineText(0)), \
			float(self.plane_normal_textCtrl2.GetLineText(0)))
		waitFor = float(self.waitFor_textCtrl.GetLineText(0))
		self.manipulator.rotate(None, steps, center, \
			plane_normal, waitFor)
		self.update('Step distance')
	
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
			# if cmd is pressed use present positions and add or remove a trap
			if event.CmdDown():
				self._posArray = self.manipulator.getLaserPositions(add=True)
				pixelTolerance = N.ones((2,1)) * 10
				oldWxPos = self.manipulator.camera.coordinatesToWxIndices( \
					self._posArray)
				dist = N.array(wxPos).reshape((2,1)) - oldWxPos
				mask = (N.abs(dist) < N.abs(pixelTolerance)).all(axis=0)
				if mask.any():
					pick = N.logical_not(mask)
					self._posArray = self._posArray[:,pick]
				else:
					self._posArray = N.hstack((self._posArray, pos))
			else: # append it to list
				self._posArray = N.hstack((self._posArray, pos))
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