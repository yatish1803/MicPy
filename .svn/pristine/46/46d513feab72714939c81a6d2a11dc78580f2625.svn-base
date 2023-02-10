#!/usr/bin/env python
# -*- coding: iso-8859-1 -*-

from MicroscopyPython.FormBuilder._AndorClaraControl import _AndorClaraControl
import MicroscopyPython as M
import numpy as N
import wx.lib.newevent
(UpdateGuiEvent, EVT_UPDATE_GUI) = wx.lib.newevent.NewEvent()

class AndorClaraControl(_AndorClaraControl):
	def __init__(self, cameraManager):
		"""The idea is to use this window only additionally to a cameraManager,
		i.e. not without."""
		
		_AndorClaraControl.__init__(self, parent = M.getShell())
		
		self.cameraManager = cameraManager
		self.camera = cameraManager.camera
		self.camera.andorControlWindow = self
		
		self.Show()
		
		self.m_textCtrl3.Value = str(self.camera.targetChipTemp)
		
		if self.camera.bitDepth == '14':
			self.m_radioBtn3.Value = True
		else:
			self.m_radioBtn4.Value = True
		
		d = {1.0 : self.m_radioBtn5, 1.5 : self.m_radioBtn6, 2.0 : self.m_radioBtn7}
		d[self.camera.preAmpGain].Value = True
		
		self.disablePreAmpOptions()		
		
		self.cameraManager.insertTodoItem('updateAndorClaraChipTemp', None,\
			self.updateCurrentTemp)
		self.cameraManager.switchOnTodoItems(('updateAndorClaraChipTemp'))
		
		if self.camera.coolerOn:
			self.m_toggleBtn1.Value = True
		
		self.Fit()
	
	def updateCurrentTemp(self):
		self.m_staticText7.SetLabel(str(self.camera.getChipTemp()))
	
	def onSetTemp( self, event ):
		self.camera.setChipTemp(int(self.m_textCtrl3.Value))
	
	def onCoolerOn( self, event ):
		if self.m_toggleBtn1.Value:
			self.camera.switchCoolerOn()
		else:
			self.camera.switchCoolerOff()
		event.Skip()
	
	def onFanOff( self, event ):
		if self.m_toggleBtn2.Value:
			self.camera.setVibrationFreeCoolingMode(True)
		else:
			self.camera.setVibrationFreeCoolingMode(False)
		event.Skip()
	
	def onBitDepth( self, event ):
		buttons = [self.m_radioBtn3, self.m_radioBtn4]
		button = event.GetEventObject()
		dict = {0 : '14', 1 : '16'}
		if button in buttons:
			self.camera.setBitDepth(dict[buttons.index(button)])
			self.disablePreAmpOptions()
			self.cameraManager.setState('off')
			self.camera.setPreAmpGain(1)
			self.cameraManager.setState('on')
			self.m_radioBtn5.Value = True
	
	def onPreAmpGain( self, event ):
		buttons = [self.m_radioBtn5, self.m_radioBtn6, self.m_radioBtn7]
		button = event.GetEventObject()
		dict = {0 : 1.0, 1 : 1.5, 2 : 2.0}
		if button in buttons:
			self.cameraManager.setState('off')
			self.camera.setPreAmpGain(dict[buttons.index(button)])
			self.cameraManager.setState('on')
	
	def disablePreAmpOptions(self):
		if self.camera.bitDepth == '14':
			self.m_radioBtn6.Enable()
			self.m_radioBtn7.Disable()
		else:
			self.m_radioBtn6.Disable()
			self.m_radioBtn7.Enable()