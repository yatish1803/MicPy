
from _STIRFControlWindow import _STIRFControlWindow
from STIRFlaserPowerOptionsDialog import STIRFlaserPowerOptionsDialog 
from STIRFstopImagingDialog import STIRFstopImagingDialog
import wx
import numpy as N

class STIRFControlWindow(_STIRFControlWindow):
	def __init__(self, parent, microscope, pos = wx.DefaultPosition):
		_STIRFControlWindow.__init__(self, parent)
		self.microscope = microscope
		self.microscope.controlWindow = self
		self.microscope.updateGUI = True
		self.microscope.hologramController.controlWindow = self
		self.microscope.hologramController.updateGUI = True
		self.laserPowerDialog = None
		
		# *** initial filling ***
		
		# holograms
		if self.microscope.hologramController:
			holos = self.microscope.hologramController.holograms.keys()
			holos.sort()
			self.holograms_listBox.AppendItems(holos)
			self.activeHologram_textCtrl.SetValue( \
				self.microscope.hologramController.activeHologramName)
			
		### TIRF-SIM ###
		# regions of camera manager
		self.simRegion_choice.AppendItems( \
			self.microscope.cameraManager.regions.keys())
		self.simRegion_choice.SetSelection(0)
		# laser power
		self.simLaserPower_textCtrl.SetValue( \
			str(self.microscope.laser.maxPower*1000))
		self.simLaserPowerSingle_radioBtn.SetValue(True)
		self.laserPowerValues = None
		self.laserPowerParams = {
			'minPower' : 0.003,
			'maxPower' : self.microscope.laser.maxPower,
			'tau'	  : 0.1}
		# exposure time
		self.simExposureTime_textCtrl.SetValue( \
			str(self.microscope.camera.expTime * 1.e3))
		
		### TIRDF ### 
		self.tirdfAutofocus_checkBox.Disable()
		# regions of camera manager
		self.tirdfRegion_choice.AppendItems( \
		 self.microscope.cameraManager.regions.keys())
		self.tirdfRegion_choice.SetSelection(0)
		self.onTirdfAngle_choice(None)
		
		self.onImagingMode_choice(None)
		self.onTIRFangle_choice(None)
		self.onRegion_choice(None)
		self.SetPosition(pos)
		self.Show()
		self.update()

	# ******************* #	
	# ***** general ***** #
	# ******************* #
	
	def onHologramListBoxDClick(self, event):
		holoName = self.holograms_listBox.GetStringSelection()
		self.microscope.hologramController.displayHologram(holoName)
		
	def onRemoveButtonClick(self, event):
		holoName = self.holograms_listBox.GetStringSelection()
		self.microscope.hologramController.removeHologram(holoName)
		
	def onCalibrateFocusSystemButtonClick(self, event):
		self.microscope.calibrateFocusSystem()
		
	def onSetFocusButtonClick(self, event):
		self.microscope.setFocusReferenceValue()
		
	def onSwitchEpiFButtonClick(self, event):
		if self.microscope.epiFluoMotor.data[0,0] == 0:
			self.microscope.switchEpiFluorescence()
		else:
			self.microscope.switchEpiFluorescence(False)
		self.update('EpiF')
	
	# ******************** #
	# ***** TIRF-SIM ***** #
	# ******************** # 
		
	def onImagingMode_choice(self, event):
		imMode = self.imagingMode_choice.GetStringSelection()
		if imMode == 'STIRF':
			self.simTIRFimages_textCtrl.Enable()
			self.directionIncidence_choice.Disable()
		elif imMode == 'TIRF':
			self.simTIRFimages_textCtrl.Disable()
			self.directionIncidence_choice.Enable()
			
	def onRegion_choice(self, event):
		regionName = self.simRegion_choice.GetStringSelection()
		cmRegions = self.microscope.cameraManager.controlWindow.regionsListBox.GetStrings()
		for i in xrange(len(cmRegions)):
			if regionName == cmRegions[i].split(':')[0]:
				break
		self.microscope.cameraManager.controlWindow.regionsListBox.SetSelection(i)
			
	def onTIRFangle_choice(self, event):
		angle = int(self.TIRFangle_choice.GetStringSelection())
		dp = 488.0 / \
		 (2 * N.pi * N.sqrt(1.52**2 * (N.sin(angle * N.pi / 180.))**2 - 1.33**2))
		self.penetrationDepth_staticText.SetLabel('d_p = ' + \
												  '{0:.1f}'.format(dp) + ' nm')
		
	def onSimStart(self, event):
		imMode = self.imagingMode_choice.GetStringSelection()
		region = self.simRegion_choice.GetStringSelection()
		display = self.display_checkbox.GetValue()
		TIRFangle = int(self.TIRFangle_choice.GetStringSelection())
		directionIncidence = \
			int(self.directionIncidence_choice.GetStringSelection())
		autofocus = self.simAutofocus_checkBox.GetValue()
		refocus = self.simRefocus_checkBox.GetValue()
		rotPol = self.simAdjustPol_choice.GetStringSelection()
		reps = int(self.simReps_textCtrl.GetValue())
		repBreakTime = float(self.simRepBreakTime_textCtrl.GetValue())
		nrOfBackgroundImages = int(self.simBackgroundImages_textCtrl.GetValue())
		if self.simLaserPowerSingle_radioBtn.GetValue() == True:
			self.laserPowerValues = \
							float(self.simLaserPower_textCtrl.GetValue())*1e-3
		elif self.simLaserPowerList_radioBtn.GetValue() == True:
			assert len(self.laserPowerValues) == reps
		else:
			print ('something is going wrong...')
		expTime = float(self.simExposureTime_textCtrl.GetValue())
		nrOfTIRFimages = int(self.simTIRFimages_textCtrl.GetValue())
		zStackStart = float(self.zStart_textCtrl.GetValue())
		zStackPlanes = int(self.zPlanes_textCtrl.GetValue())
		zStackStep = int(self.zStep_textCtrl.GetValue())
		comment = self.simComment_textCtrl.GetValue()
		
		if imMode == 'STIRF':
			self.microscope.STIRFimaging(regionName = region, \
			 TIRFangle = TIRFangle, \
			 repetitions=reps, repBreakTime = repBreakTime, \
			 rotPol = rotPol, nrOfBackgroundImages = nrOfBackgroundImages, \
			 laserPower = self.laserPowerValues, expTime = expTime, TIRFimages = \
			 nrOfTIRFimages, autofocus = autofocus, refocus = refocus, \
			 comment = comment, zStackStart = zStackStart, \
			 zStackPlanes = zStackPlanes, zStackStep = zStackStep, \
			 display = display)
		elif imMode == 'TIRF':
			self.microscope.TIRFimaging(direction = directionIncidence, \
			 TIRFangle = TIRFangle, \
			 regionName = region, repetitions = reps,\
			 repBreakTime = repBreakTime, rotPol = rotPol, \
			 nrOfBackgroundImages = nrOfBackgroundImages, \
			 laserPower = self.laserPowerValues, expTime = expTime, \
			 autofocus = autofocus, refocus = refocus, comment = comment, \
			 zStackStart = zStackStart, zStackPlanes = zStackPlanes,\
			 zStackStep = zStackStep, display = display)
		
		self.simStart_button.Disable()
		
	def onSimStop(self, event):
		if self.microscope.synchEvents['measuring'].isSet() == False:
			return
		self.microscope.timer.Stop()
		self.microscope.imagingSetup['imagingStopped'] = True
		self.stopImagingDialog = STIRFstopImagingDialog(self)
		self.stopImagingDialog.ShowModal()
		option = self.stopImagingDialog.option
		
		self.microscope.stopImaging(option)
		
	def onSimRegionsUpdateButton(self, event):
		self.update('simRegion')
		
	def onSimLaserPowerSingleRadioButton(self, event):
		val = self.simLaserPowerSingle_radioBtn.GetValue()
		self.simLaserPowerList_radioBtn.SetValue(N.invert(val))
		self._controlLaserPower()
	
	def onSimLaserPowerListRadioButton(self, event):
		val = self.simLaserPowerList_radioBtn.GetValue()
		self.simLaserPowerSingle_radioBtn.SetValue(N.invert(val))
		self._controlLaserPower()
		
	def _controlLaserPower(self):
		if self.simLaserPowerSingle_radioBtn.GetValue() == True:
			self.simLaserPower_textCtrl.Enable()
			self.simLaserPowerOptions_button.Disable()
		else:
			self.simLaserPower_textCtrl.Disable()
			self.simLaserPowerOptions_button.Enable()
		
	def onSimLaserPowerOptionsButton(self, event):
		self.laserPowerDialog = STIRFlaserPowerOptionsDialog(self, \
															 self.microscope)
		self.laserPowerDialog.ShowModal()
		self.laserPowerValues = self.laserPowerDialog.values
	
	
	# ****************** #
	# ***** TIR-DF ***** #
	# ****************** # 
	
	def onTirdfRegion_choice(self, event):
		regionName = self.tirdfRegion_choice.GetStringSelection()
		if self.tirdfCamera_choice.GetStringSelection() == 'Ham':
			cm = self.microscope.cameraManager
		elif  self.tirdfCamera_choice.GetStringSelection() == 'Pros':
			cm = self.microscope.cmP
		cmRegions = cm.controlWindow.regionsListBox.GetStrings()
		for i in xrange(len(cmRegions)):
			if regionName == cmRegions[i].split(':')[0]:
				break
		cm.controlWindow.regionsListBox.SetSelection(i)
	
	def onTirdfRegionsUpdateButton(self, event):
		self.update('tirdfRegion')
	
	def onTirdfAngle_choice(self, event):
		angle = int(self.tirdfAngle_choice.GetStringSelection())
		dp = 488.0 / \
		 (2 * N.pi * N.sqrt(1.52**2 * (N.sin(angle * N.pi / 180.))**2 - 1.33**2))
		self.tirdfPenetrationDepth_staticText.SetLabel('d_p = ' + \
												  '{0:.1f}'.format(dp) + ' nm')
	
	def onTirdfStop(self, event):
		if self.microscope.synchEvents['measuring'].isSet() == False:
			return
		self.microscope.timer.Stop()
		self.microscope.imagingSetup['imagingStopped'] = True
		self.stopImagingDialog = STIRFstopImagingDialog(self)
		self.stopImagingDialog.ShowModal()
		option = self.stopImagingDialog.option
		
		self.microscope.stopImaging(option)
	
	def onTirdfStart( self, event ):
		cam = self.tirdfCamera_choice.GetStringSelection()
		region = self.tirdfRegion_choice.GetStringSelection()
		display = self.tirdfDisplay_checkbox.GetValue()
		TIRangle = int(self.tirdfAngle_choice.GetStringSelection())
		nrOfDirections = \
			int(self.tirdfNumberOfDirections_choice.GetStringSelection())
		autofocus = self.tirdfAutofocus_checkBox.GetValue()
		refocus = self.tirdfRefocus_checkBox.GetValue()
		rotPol = self.tirdfAdjustPol_choice.GetStringSelection()
		reps = int(self.tirdfReps_textCtrl.GetValue())
		repBreakTime = float(self.tirdfRepBreakTime_textCtrl.GetValue())
		nrOfBackgroundImages = int(self.tirdfBackgroundImages_textCtrl.GetValue())
		laserPower = float(self.tirdfLaserPower_textCtrl.GetValue())*1e-3
		expTime = float(self.tirdfExposureTime_textCtrl.GetValue())
		comment = self.tirdfComment_textCtrl.GetValue()
		
		self.microscope.TIRDFimaging(camName = cam, TIRangle = TIRangle, \
		 nrOfDirections = nrOfDirections, regionName = region, \
		 repetitions=reps, repBreakTime = repBreakTime,  rotPol = rotPol, \
		 nrOfBackgroundImages = nrOfBackgroundImages, laserPower = laserPower, \
		 expTime = expTime, TIRFimages = 0, autofocus = autofocus, \
		 refocus = refocus, comment = comment, zStackStart = 0, \
		 zStackPlanes = 0, zStackStep = 0, display = display)
			
		self.tirdfStart_button.Disable()
		
	# *********************** #	
	# **** updating GUI ***** #
	# *********************** #	
		
	def update(self, *args):
		if 'Holograms' in args or args==[]:
			self.holograms_listBox.Clear()
			holos = self.microscope.hologramController.holograms.keys()
			holos.sort()
			self.holograms_listBox.AppendItems(holos)
			self.activeHologram_textCtrl.SetValue( \
				self.microscope.hologramController.activeHologramName)
		if 'EpiF' in args or args == []:
			if self.microscope.epiFluoMotor.data[0,0] == 0:
				self.statusEpiFText.SetLabel('status: OFF')
			elif self.microscope.epiFluoMotor.data[0,0] == 1:
				self.statusEpiFText.SetLabel('status: On')
		if 'simRegion' in args or args == []:
			currentRegion = self.simRegion_choice.GetStringSelection()
			self.simRegion_choice.Clear()
			regions = self.microscope.cameraManager.regions.keys()
			regions.sort()
			self.simRegion_choice.AppendItems(regions)
			self.simRegion_choice.SetStringSelection(currentRegion)
		if 'tirdfRegion' in args or args == []:
			currentRegion = self.tirdfRegion_choice.GetStringSelection()
			self.tirdfRegion_choice.Clear()
			if self.tirdfCamera_choice.GetStringSelection() == 'Ham':
				regions = self.microscope.cameraManager.regions.keys()
			elif self.tirdfCamera_choice.GetStringSelection() == 'Pros':
				regions = self.microscope.cmP.regions.keys()
			regions.sort()
			self.tirdfRegion_choice.AppendItems(regions)
			self.tirdfRegion_choice.SetStringSelection(currentRegion)
		if 'SIM' in args or 'TIRF' in args or args == []:
			self.update('simRegion')
			self.simRegion_choice.SetStringSelection( \
				self.microscope.imagingSetup['regionName'])
			self.simAdjustPol_choice.SetStringSelection( \
				self.microscope.imagingSetup['rotPol'])
			self.simReps_textCtrl.SetValue( \
				str(self.microscope.imagingSetup['repetitionsCopy']))
			self.simRepBreakTime_textCtrl.SetValue( \
				str(self.microscope.imagingSetup['repBreakTime']))
			self.simBackgroundImages_textCtrl.SetValue( \
				str(self.microscope.imagingSetup['nrOfBackgroundImages']))
			self.simExposureTime_textCtrl.SetValue( \
				str(self.microscope.imagingSetup['exposureTime']))
			self.simTIRFimages_textCtrl.SetValue( \
				str(self.microscope.imagingSetup['TIRFimages']))
			self.simComment_textCtrl.SetValue( \
				self.microscope.imagingSetup['comment'])
			if self.microscope.synchEvents['measuring'].isSet():
				self.simStart_button.Disable()
			else:
				self.simStart_button.Enable()
			if type(self.microscope.imagingSetup['laserPower']) == type([]):
				text = '{0:.1f}'.format( \
				 N.round(self.microscope.imagingSetup['laserPower'][0]*1000,1)) + \
				 ', .., ' + '{0:.1f}'.format( \
				 N.round(self.microscope.imagingSetup['laserPower'][-1]*1000,1))
			else:
				text = '{0:.1f}'.format(N.round( \
							self.microscope.imagingSetup['laserPower']*1000,1))
			self.simLaserPower_textCtrl.SetValue(text)
		if 'TIR-DF' in args or args == []:
			self.update('tirdfRegion')
			self.tirdfRegion_choice.SetStringSelection(\
			 self.microscope.imagingSetup['regionName'])
			self.tirdfAdjustPol_choice.SetStringSelection( \
			 self.microscope.imagingSetup['rotPol'])
			self.tirdfReps_textCtrl.SetValue( \
			 str(self.microscope.imagingSetup['repetitionsCopy']))
			self.tirdfRepBreakTime_textCtrl.SetValue( \
			 str(self.microscope.imagingSetup['repBreakTime']))
			self.tirdfBackgroundImages_textCtrl.SetValue( \
			 str(self.microscope.imagingSetup['nrOfBackgroundImages']))
			self.tirdfExposureTime_textCtrl.SetValue( \
			 str(self.microscope.imagingSetup['exposureTime']))
			self.tirdfComment_textCtrl.SetValue( \
			 self.microscope.imagingSetup['comment'])
			if self.microscope.synchEvents['measuring'].isSet():
				self.tirdfStart_button.Disable()
			else:
				self.tirdfStart_button.Enable()
			text = '{0:.1f}'.format(N.round( \
							self.microscope.imagingSetup['laserPower']*1000,1))
			self.tirdfLaserPower_textCtrl.SetValue(text)
		
	