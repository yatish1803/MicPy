from MicroscopyPython import MiSerBHologram
from MicroscopyPython.FormBuilder._MiserbMainGuiWindow import \
	_MiserbMainGuiWindow
from time import strftime, gmtime
import numpy as N
import wx


#TODO: Callbacks for vertical and horizontal checkboxes
class MiserbMainGuiWindow(_MiserbMainGuiWindow):
	def __init__(self,mi,pos,title = 'MiserbMainGui', mirrorGui = 0, 
				mirror = 0, stageGui = 0, stage = 0, laserControl = 0):
		"""
		@param laserControl: laserControlgui
		"""
		_MiserbMainGuiWindow.__init__(self,None)
		
		if (type(pos)==type(())) and len(pos) == 2:
			self.Move(pos)
		self.SetTitle(title)
		self._Enable	= _MiserbMainGuiWindow.Enable
		self._Disable	= _MiserbMainGuiWindow.Disable
		
		self.mirror 			= mirror
		self.mirrorGui			= mirrorGui
		self.stage 				= stage
		self.stageGui 			= stageGui
		self.laserControl 		= laserControl
		
		
		self.mi 				= mi
		self._cams, self._camNames, self._cm = self.mi.getCamsAndCamNamesAndCamMgrs()
		self._numberOfCams		= len(self._cams)
		
		
		self.closed = False
		
		
		########################################################################
		#buttons to disable while measuring:
		#Cris 21.03.2011: Change to not only accept buttons but text controls as well
		self._btDisable = [self.bt_takeStartPosition,\
							self.bt_takeEndPosition,\
							self.bt_takeStartPoint_vert,\
							self.bt_takeEndPoint_vert,\
							self.bt_takeStartPoint_hor,\
							self.bt_takeEndPoint_hor,
							self.bt_startMeasurement,\
							self.bt_setOutputFolder,\
							self.bt_setPPInputFolder,\
							self.bt_setPPOutputFolder,\
							self.bt_ppStartPostProcess,\
							self.bt_close,\
							self.bt_open,\
							self.tc_BeamDistance_hor,\
							self.tc_BeamDistance_vert,\
							self.tc_ConfocalNumberOfSteps,\
							self.tc_ConfocalStepwidth_hor,\
							self.tc_ConfocalStepwidth_vert,\
							self.tc_endPoint_x_hor,\
							self.tc_endPoint_x_vert,\
							self.tc_endPoint_y_hor,\
							self.tc_endPoint_y_vert,\
							self.tc_NoOfBeams,\
							self.tc_startPoint_x_hor,\
							self.tc_startPoint_x_vert,\
							self.tc_startPoint_y_hor,\
							self.tc_startPoint_y_vert,\
							self.cb_confocal,\
							self.cb_average,\
							self.tc_timerQuantity,\
							self.tc_timerTimeBetweenMeasurements,\
							self.tc_numberOfPositionSteps,\
							self.tc_x0,\
							self.tc_xe,\
							self.tc_y0,\
							self.tc_ye,\
							self.tc_z0,\
							self.tc_ze,\
							
							]
		
		########################################################################
		#Camera Managers:
		self.setCamControl()
		
		########################################################################
		#Position Control:
		self.numberOfStepsStage = 1.0
		self.tc_numberOfPositionSteps.SetValue(str(self.numberOfStepsStage))
		
		if self.stage:
			self.numberOfAxesOfStage = self.stage.numberOfAxes
		else:
			self.numberOfAxesOfStage = 0
		
		#self.tc_numberOfStepValue = 10
		self.tcs_startPosition 			= [self.tc_x0,self.tc_y0,self.tc_z0]
		self.tcs_endPosition 			= [self.tc_xe,self.tc_ye,self.tc_ze]
		self.tcs_startPositionValues 	= [0.0,0.0,0.0]
		self.tcs_endPositionValues 		= [1.0,0.0,0.0]
		
		if self.numberOfAxesOfStage <= len(self.tcs_startPosition):
			for indx in range(self.numberOfAxesOfStage):
				self.tcs_startPosition[indx].Enable()
				self.tcs_endPosition[indx].Enable()
				self.tcs_startPosition[indx].SetValue(str(self.tcs_startPositionValues[indx]))
				self.tcs_endPosition[indx].SetValue(str(self.tcs_endPositionValues[indx]))
		
		########################################################################
		#mirror Control:
		
		if self.mirror:
			self.numberOfAxesOfMirror = self.mirror.numberOfAxes
		else:
			self.numberOfAxesOfMirror = 0
		
		
		#Parameters for Vertical Scan
		self.tcs_startPoints_vert = [self.tc_startPoint_x_vert,self.tc_startPoint_y_vert]
		self.tcs_endPoints_vert	= [self.tc_endPoint_x_vert,  self.tc_endPoint_y_vert]
		
		self.tcs_startPointValues_vert 	= [0,0]
		self.tcs_endPointValues_vert 	= [1,1]
		
		#Confocal Parameters
		self.ConfStepwidth_vert = 0
		self.BeamGap_vert = 0
		
		#Parameters for Horizontal Scan
		self.tcs_startPoints_hor = [self.tc_startPoint_x_hor,self.tc_startPoint_y_hor]
		self.tcs_endPoints_hor	= [self.tc_endPoint_x_hor,  self.tc_endPoint_y_hor]
		
		self.tcs_startPointValues_hor 	= [0,0]
		self.tcs_endPointValues_hor 	= [1,1]
		
			#Confocal Parameters
		self.ConfStepwidth_hor = 0
		self.BeamGap_hor = 0
		
		
		self.ImgsPerPlane = 1
		self.BeamsPerImage = 1	#No of Beams per Image
		
		self.cb_sample_vertical.SetValue(True)
		self.cb_sample_horizontal.SetValue(False)
		
		self._updateConfParametersByBeamNumbers()
		
		self.tc_ConfocalNumberOfSteps.SetValue(str(self.ImgsPerPlane))
		self.tc_NoOfBeams.SetValue(str(self.BeamsPerImage))
		
		if self.numberOfAxesOfMirror <= len(self.tcs_startPoints_vert):
			for indx in range(self.numberOfAxesOfMirror):
				self.tcs_startPoints_vert[indx].Enable()
				self.tcs_endPoints_vert[indx].Enable()
				self.tcs_startPoints_vert[indx].SetValue(str(self.tcs_startPointValues_vert[indx]))
				self.tcs_endPoints_vert[indx].SetValue(str(self.tcs_endPointValues_vert[indx]))
				self.tcs_startPoints_hor[indx].Enable()
				self.tcs_endPoints_hor[indx].Enable()
				self.tcs_startPoints_hor[indx].SetValue(str(self.tcs_startPointValues_hor[indx]))
				self.tcs_endPoints_hor[indx].SetValue(str(self.tcs_endPointValues_hor[indx]))
		
		########################################################################
		#Laser Control:
		if self.laserControl:
			
			
			#self.laserControl.laserUnit
			
			self._numberOfLaser  		= self.laserControl.laserUnit.settings.numberOfLaser
			self._laserColors			= self.laserControl.laserUnit.settings.lineNames.keys()
			self._laserColors.sort()	# Adaptation necessary after changing names of laser lines
										#(see settings -> devices -> laser -> BioMISERB -> AOTFncCtrl)
			
			###brauch ich das: ???
			self._multiLaserOperation	= self.laserControl.laserUnit.settings.multiLaserOperation
	
			self._laserPower		= N.array([0,0,0],dtype=N.float)
			
			self._setLaserCamSizer()
			self._initLaserCamSizer()
			
		###########################################################################
		#Measurement Modes
		self.cb_average.SetValue(False)
		self.cb_confocal.SetValue(True)
		
		#######################################################################
		#timer:
		self.TimeBetweenMeasurements = 0
		self.TimeBetweenMeasurementsString = "0h 0m 0s"
		self.TimerQuantityReruns = 0
		
		self.tc_timerQuantity.SetValue(str(self.TimerQuantityReruns))
		self.tc_timerTimeBetweenMeasurements.SetValue(self.TimeBetweenMeasurementsString)
			
		###########################################################################
		#Storage and PostProcessing:
		#set name of actual outputPath
		self.tc_outputPath.SetValue(str(self.mi.storeCtrl.getPath()))
		self.measureOutputFolder = self.mi.storeCtrl.getPath()
		
		###########################################################################
		#Show this Window
		self.Show()
		
		
		
	def Disable(self):
		for bt in self._btDisable:
			bt.Disable()
			
	def Enable(self):
		for bt in self._btDisable:
			bt.Enable()
			
	def setCamControl(self):
		
		self.st_Cams 	= []
		self.cb_Cams	= []
		self.cb_funcs	= []
		
		for cam in self._cams:
			if cam:
				index = self._cams.index(cam)
				staticText = wx.StaticText( self.m_panel1, wx.ID_ANY, unicode(self._camNames[index]), wx.DefaultPosition, wx.DefaultSize, 0 )
				self.st_Cams.append(staticText)
				staticText.Wrap( -1 )
				self.cmSizer.Add( staticText, 0, wx.ALL, 5 )
				
				#checkBox = wx.CheckBox( self.m_panel1, wx.ID_ANY, u"Manager On/Off", wx.DefaultPosition, wx.DefaultSize, wx.CHK_2STATE )
				self.cb_Cams.append(wx.CheckBox( self.m_panel1, wx.ID_ANY, u"Manager On/Off", wx.DefaultPosition, wx.DefaultSize, wx.CHK_2STATE ))
				
				index_cb = len(self.cb_Cams)-1
				self.cmSizer.Add( self.cb_Cams[index_cb], 0, wx.ALL, 5 ) 
				
				if self._cm and self._cm[index]:
					self.cb_Cams[index_cb].SetValue(wx.CHK_CHECKED)
				else:
					self.cb_Cams[index_cb].SetValue(wx.CHK_UNCHECKED)
				
				#checkBoxFunc = (lambda event: self._CamMgrOpenClose(event, index,self.cb_Cams[index_cb]))
				def makeCamMgrOpenCloseFunc(self, camindex,checkBox):
					return (lambda event: self._CamMgrOpenClose(event, camindex, checkBox))
				
				self.cb_funcs.append(makeCamMgrOpenCloseFunc(self, index,self.cb_Cams[index_cb]))	
				index_cbFuncs = len(self.cb_funcs)-1
				self.cb_Cams[index_cb].Bind( wx.EVT_CHECKBOX, self.cb_funcs[index_cbFuncs])
				
				#Disable CamMgr Button as soon as measurement is started
				self._btDisable.append(self.cb_Cams[index_cb])
				
				
		self.cmSizer.Fit(self)
		self.bSizer2.Fit(self)
		self.Layout()
		
		#self.Fit(self)
	
	def _calcNumberOfStepsMirror(self,stepWidth,mirrorPosA,mirrorPosB):
		"""function to calculate the number of steps between PosA and 
			PosB with a given stepWidth
			All units have to be the same! (um XOR m XOR km...)
			
			@param stepWidth: absolute gap between two laserPostions
			@param mirrorPosA: first mirror/laser Position 
			@type mirrorPosA: a xD-Coordinates in a List
			@param mirrorPosB: second mirror/laser Position 
			@type mirrorPosB: a xD-Coordinates in a List"""
		
		return int(0.5 + N.power(N.power(N.array(mirrorPosA)\
			 - N.array(mirrorPosB),2.0)[0:self.numberOfAxesOfMirror:]\
			.sum(),0.5)/(stepWidth))+1
	
	def _calcMirrorStepWidth(self,numberOfSteps,mirrorPosA,mirrorPosB):
		"""function to calculate the stepwidth  with a given PosA and 
			PosB and the number of steps
			All units have to be the same! (um XOR m XOR km...)
			
			@param numberOfSteps: numberOfSteps, that the Laser/Mirror should 
				do between PosA and PosB
			@type numberOfSteps: integer
			@param mirrorPosA: first mirror/laser Position 
			@type mirrorPosA: a xD-Coordinates in a List
			@param mirrorPosB: second mirror/laser Position 
			@type mirrorPosB: a xD-Coordinates in a List"""
		
		if numberOfSteps > 1:
			return N.power(N.power(N.array(mirrorPosA)\
				- N.array(mirrorPosB),2.0)[0:self.numberOfAxesOfMirror:]\
				.sum(),0.5)/(numberOfSteps-1)
		else:
			return 0
		
		
	def _CamMgrOpenClose(self,event, camIndex,checkBox):
		self.checkBox = checkBox
		if checkBox.GetValue():
			self.mi.initCamManager(camIndex)
			self.mi.startCamManager(camIndex)
		else:
			self.mi.closeCamManager(camIndex)
			self.mi.deInitCamManager(camIndex)
	
	
	def _changeValueIfFloat(self,oldValue,newValue):
		"""returns new Value as Float, if Possible"""
		try:
			return float(newValue)
		except:
			return oldValue
		
		
	def _setStartPosition(self,indx):
		value = self.tcs_startPosition[indx].GetValue()
		self.tcs_startPositionValues[indx] = self._changeValueIfFloat(self.tcs_startPositionValues[indx],value)
		self.tcs_startPosition[indx].SetValue(str(self.tcs_startPositionValues[indx]))
		
		self.mi.setStagePositions( (N.array([self.tcs_startPositionValues,self.tcs_endPositionValues])/1e6).tolist() )
	
	def _setEndPosition(self,indx):
		value = self.tcs_endPosition[indx].GetValue()
		self.tcs_endPositionValues[indx] = self._changeValueIfFloat(self.tcs_endPositionValues[indx],value)
		self.tcs_endPosition[indx].SetValue(str(self.tcs_endPositionValues[indx]))
		
		self.mi.setStagePositions( (N.array([self.tcs_startPositionValues,self.tcs_endPositionValues])/1e6).tolist() )
	
	def _setStartPoint_vert(self,indx):
		value = self.tcs_startPoints_vert[indx].GetValue()
		self.tcs_startPointValues_vert[indx] = self._changeValueIfFloat(self.tcs_startPointValues_vert[indx],value)
		self.tcs_startPoints_vert[indx].SetValue(str(self.tcs_startPointValues_vert[indx]))
		
		self._updateConfParametersByBeamDistances_vert()
		
		self.mi.setMirrorPositions_Vertical((N.array([self.tcs_startPointValues_vert,self.tcs_endPointValues_vert])/1e6).tolist())
		self._updateConfParametersOnController()
		
	def _setEndPoint_vert(self,indx):
		value = self.tcs_endPoints_vert[indx].GetValue()
		self.tcs_endPointValues_vert[indx] = self._changeValueIfFloat(self.tcs_endPointValues_vert[indx],value)
		self.tcs_endPoints_vert[indx].SetValue(str(self.tcs_endPointValues_vert[indx]))
		
		self._updateConfParametersByBeamDistances_vert()
		
		self.mi.setMirrorPositions_Vertical((N.array([self.tcs_startPointValues_vert,self.tcs_endPointValues_vert])/1e6).tolist())
		self._updateConfParametersOnController()
		
	def _setStartPoint_hor(self,indx):
		value = self.tcs_startPoints_hor[indx].GetValue()
		self.tcs_startPointValues_hor[indx] = self._changeValueIfFloat(self.tcs_startPointValues_hor[indx],value)
		self.tcs_startPoints_hor[indx].SetValue(str(self.tcs_startPointValues_hor[indx]))
		
		self._updateConfParametersByBeamDistances_hor()
		
		self.mi.setMirrorPositions_Horizontal((N.array([self.tcs_startPointValues_hor,self.tcs_endPointValues_hor])/1e6).tolist())
		self._updateConfParametersOnController()
		
	def _setEndPoint_hor(self,indx):
		value = self.tcs_endPoints_hor[indx].GetValue()
		self.tcs_endPointValues_hor[indx] = self._changeValueIfFloat(self.tcs_endPointValues_hor[indx],value)
		self.tcs_endPoints_hor[indx].SetValue(str(self.tcs_endPointValues_hor[indx]))
		
		self._updateConfParametersByBeamDistances_hor()
		
		self.mi.setMirrorPositions_Horizontal((N.array([self.tcs_startPointValues_hor,self.tcs_endPointValues_hor])/1e6).tolist())
		self._updateConfParametersOnController()
	
	#TODO: Update _updateXXX Functions for upadating and computing both vertical and horizontal parameters			
	def _updateConfParametersByBeamDistances_vert(self):
		"""
		Computes the number of images per plane and refines the confocal stepwidth and the beam gap
		in order to span the scanamplitude with an integer number of beams
		aims to keep the confocal stepwidth alive and chooses the number of beams per image as large as possible
		"""
		
		ScanAmp = N.linalg.norm(N.asarray(self.tcs_endPointValues_vert)-N.asarray(self.tcs_startPointValues_vert))
		
		TotalNoOfBeams = N.ceil(ScanAmp / float(self.ConfStepwidth_vert))
		
		#Compute max NoOfBeams that fit into the scanregion and adapt distance between beams to
		#fit the NoOfBeams and ScanRegion
		self.BeamsPerImage = N.floor(ScanAmp / float(self.BeamGap_vert))
		if self.BeamsPerImage < 1:
			self.BeamsPerImage = 1
		self.BeamGap_vert = ScanAmp / self.BeamsPerImage
		
		self.ImgsPerPlane = N.round(TotalNoOfBeams / self.BeamsPerImage)
		TotalNoOfBeams = self.ImgsPerPlane * self.BeamsPerImage
		self.ConfStepwidth_vert = ScanAmp / TotalNoOfBeams
		
		self.tc_BeamDistance_vert.SetValue(str(self.BeamGap_vert))
		self.tc_ConfocalStepwidth_vert.SetValue(str(self.ConfStepwidth_vert))
		self.tc_ConfocalNumberOfSteps.SetValue(str(self.ImgsPerPlane))
		self.tc_NoOfBeams.SetValue(str(self.BeamsPerImage))
		#for updating the horizontal scan parameters 
		self._updateConfParametersByBeamNumbers()
		
	def _updateConfParametersByBeamDistances_hor(self):
		"""
		Computes the number of images per plane and refines the confocal stepwidth and the beam gap
		in order to span the scanamplitude with an integer number of beams
		aims to keep the confocal stepwidth alive and chooses the number of beams per image as large as possible
		"""
		
		ScanAmp = N.linalg.norm(N.asarray(self.tcs_endPointValues_hor)-N.asarray(self.tcs_startPointValues_hor))
		
		TotalNoOfBeams = N.ceil(ScanAmp / float(self.ConfStepwidth_hor))
		
		#Compute max NoOfBeams that fit into the scanregion and adapt distance between beams to
		#fit the NoOfBeams and ScanRegion
		self.BeamsPerImage = N.floor(ScanAmp / float(self.BeamGap_hor))
		if self.BeamsPerImage < 1:
			self.BeamsPerImage = 1
		self.BeamGap_hor = ScanAmp / self.BeamsPerImage
		
		self.ImgsPerPlane = N.round(TotalNoOfBeams / self.BeamsPerImage)
		TotalNoOfBeams = self.ImgsPerPlane * self.BeamsPerImage
		self.ConfStepwidth_hor = ScanAmp / TotalNoOfBeams
		
		self.tc_BeamDistance_hor.SetValue(str(self.BeamGap_hor))
		self.tc_ConfocalStepwidth_hor.SetValue(str(self.ConfStepwidth_hor))
		self.tc_ConfocalNumberOfSteps.SetValue(str(self.ImgsPerPlane))
		self.tc_NoOfBeams.SetValue(str(self.BeamsPerImage))
		#for updating the vertical scan parameters 
		self._updateConfParametersByBeamNumbers()
			
	def _updateConfParametersByBeamNumbers(self):
		"""
		Computes the distances between the beams by distributing them evenly according to the NUMBER of
		beams specified 
		"""
		
		#First for the vertical sample orientation
		ScanAmp = N.linalg.norm(N.asarray(self.tcs_endPointValues_vert)-N.asarray(self.tcs_startPointValues_vert))
		
		TotalNoOfBeams = self.ImgsPerPlane * self.BeamsPerImage
		
		self.BeamGap_vert = ScanAmp / float(self.BeamsPerImage) 
		
		self.ConfStepwidth_vert = ScanAmp / TotalNoOfBeams
		
		self.tc_BeamDistance_vert.SetValue(str(self.BeamGap_vert))
		self.tc_ConfocalStepwidth_vert.SetValue(str(self.ConfStepwidth_vert))
		
		#Now for the horizontal sample orientation
		ScanAmp = N.linalg.norm(N.asarray(self.tcs_endPointValues_hor)-N.asarray(self.tcs_startPointValues_hor))
		
		TotalNoOfBeams = self.ImgsPerPlane * self.BeamsPerImage
		
		self.BeamGap_hor = ScanAmp / float(self.BeamsPerImage) 
		
		self.ConfStepwidth_hor = ScanAmp / TotalNoOfBeams
		
		self.tc_BeamDistance_hor.SetValue(str(self.BeamGap_hor))
		self.tc_ConfocalStepwidth_hor.SetValue(str(self.ConfStepwidth_hor))
		
		
	def _updateConfParametersOnController(self):
		self.mi.setBeamsPerImage(self.BeamsPerImage)
		self.mi.setImgsPerPlane(self.ImgsPerPlane)
		
		
		
	def onX0( self, event ):
		self._setStartPosition(0)
	
	
	def onXe( self, event ):
		self._setEndPosition(0)
	
	
	def onY0( self, event ):
		self._setStartPosition(1)
	
	
	def onYe( self, event ):
		self._setEndPosition(1)
	
	
	def onZ0( self, event ):
		self._setStartPosition(2)
	
	
	def onZe( self, event ):
		self._setEndPosition(2)
	
	
	
	def onTakeStartPosition( self, event ):
		"""takes as StartPosition actual Stage Position"""
		if self.stageGui:
			startValues = self.stageGui.getPositionValues()
			if len(startValues)>= self.numberOfAxesOfStage:
				for indx in range(self.numberOfAxesOfStage):
					self.tcs_startPositionValues[indx] = self._changeValueIfFloat(self.tcs_startPositionValues[indx],startValues[indx])
					self.tcs_startPosition[indx].SetValue(str(self.tcs_startPositionValues[indx]))
					
			self.mi.setStagePositions( (N.array([self.tcs_startPositionValues,self.tcs_endPositionValues])/1e6).tolist() )
	
	def onTakeEndPosition( self, event ):
		"""takes as StartPoint actual Stage Position"""
		if self.stageGui:
			startValues = self.stageGui.getPositionValues()
			if len(startValues)>= self.numberOfAxesOfStage:
				for indx in range(self.numberOfAxesOfStage):
					self.tcs_endPositionValues[indx] = self._changeValueIfFloat(self.tcs_endPositionValues[indx],startValues[indx])
					self.tcs_endPosition[indx].SetValue(str(self.tcs_endPositionValues[indx]))
					
			self.mi.setStagePositions( (N.array([self.tcs_startPositionValues,self.tcs_endPositionValues])/1e6).tolist() )
	
	def onNumberOfPositionSteps( self, event ):
		Values = self.tc_numberOfPositionSteps.GetValue()
		self.numberOfStepsStage = self._changeValueIfFloat(self.numberOfStepsStage,Values)
		self.tc_numberOfPositionSteps.SetValue(str(self.numberOfStepsStage))
		
		self.mi.setStageSteps(self.numberOfStepsStage)


	def onSampleOrientation_vert(self, event):
		Sample_Vertical = self.cb_sample_vertical.GetValue()
		print "test_vert"
		if Sample_Vertical:
			self.mi.setSampleOrientation('vertical')
		else:
			self.mi.setSampleOrientation('horizontal')
		
	def onSampleOrientation_hor(self, event):
		Sample_Horizontal = self.cb_sample_vertical.GetValue()
		print "test_hor"
		if Sample_Horizontal:
			self.mi.setSampleOrientation('horizontal')
		else:
			self.mi.setSampleOrientation('vertical')


	def onStartPoint_x_vert( self, event ):
		self._setStartPoint_vert(0)
	
	def onStartPoint_y_vert( self, event ):
		self._setStartPoint_vert(1)
	
	def onEndPoint_x_vert( self, event ):
		self._setEndPoint_vert(0)
		
	def onEndPoint_y_vert( self, event ):
		self._setEndPoint_vert(1)
	
	
	def onStartPoint_x_hor( self, event ):
		self._setStartPoint_hor(0)
	
	def onStartPoint_y_hor( self, event ):
		self._setStartPoint_hor(1)
	
	def onEndPoint_x_hor( self, event ):
		self._setEndPoint_hor(0)
		
	def onEndPoint_y_hor( self, event ):
		self._setEndPoint_hor(1)
	
	
	def onTakeStartPoint_vert( self, event ):
		"""takes as StartPosition actual Mirror Position"""
		if self.mirrorGui:
			mirrorValues = self.mirrorGui.getPositionValues()
			if len(mirrorValues)>= self.numberOfAxesOfMirror:
				for indx in range(self.numberOfAxesOfMirror):
					self.tcs_startPointValues_vert[indx] = self._changeValueIfFloat(self.tcs_startPointValues_vert[indx],mirrorValues[indx])
					self.tcs_startPoints_vert[indx].SetValue(str(self.tcs_startPointValues_vert[indx]))
		self._updateConfParametersByBeamDistances_vert()
		
		self.mi.setMirrorPositions_Vertical((N.array([self.tcs_startPointValues_vert,self.tcs_endPointValues_vert])/1e6).tolist())
		self._updateConfParametersOnController()
		
	def onTakeEndPoint_vert( self, event ):
		"""takes as StartPosition actual Mirror Position"""
		if self.mirrorGui:
			mirrorValues = self.mirrorGui.getPositionValues()
			if len(mirrorValues)>= self.numberOfAxesOfMirror:
				for indx in range(self.numberOfAxesOfMirror):
					self.tcs_endPointValues_vert[indx] = self._changeValueIfFloat(self.tcs_endPointValues_vert[indx],mirrorValues[indx])
					self.tcs_endPoints_vert[indx].SetValue(str(self.tcs_endPointValues_vert[indx]))
		self._updateConfParametersByBeamDistances_vert()
		
		self.mi.setMirrorPositions_Vertical((N.array([self.tcs_startPointValues_vert,self.tcs_endPointValues_vert])/1e6).tolist())
		self._updateConfParametersOnController()
	
	
	def onTakeStartPoint_hor( self, event ):
		"""takes as StartPosition actual Mirror Position"""
		if self.mirrorGui:
			mirrorValues = self.mirrorGui.getPositionValues()
			if len(mirrorValues)>= self.numberOfAxesOfMirror:
				for indx in range(self.numberOfAxesOfMirror):
					self.tcs_startPointValues_hor[indx] = self._changeValueIfFloat(self.tcs_startPointValues_hor[indx],mirrorValues[indx])
					self.tcs_startPoints_hor[indx].SetValue(str(self.tcs_startPointValues_hor[indx]))
		self._updateConfParametersByBeamDistances_hor()
		
		self.mi.setMirrorPositions_Horizontal((N.array([self.tcs_startPointValues_hor,self.tcs_endPointValues_hor])/1e6).tolist())
		self._updateConfParametersOnController()
		
	def onTakeEndPoint_hor( self, event ):
		"""takes as StartPosition actual Mirror Position"""
		if self.mirrorGui:
			mirrorValues = self.mirrorGui.getPositionValues()
			if len(mirrorValues)>= self.numberOfAxesOfMirror:
				for indx in range(self.numberOfAxesOfMirror):
					self.tcs_endPointValues_hor[indx] = self._changeValueIfFloat(self.tcs_endPointValues_hor[indx],mirrorValues[indx])
					self.tcs_endPoints_hor[indx].SetValue(str(self.tcs_endPointValues_hor[indx]))
		self._updateConfParametersByBeamDistances_hor()
		
		self.mi.setMirrorPositions_Horizontal((N.array([self.tcs_startPointValues_hor,self.tcs_endPointValues_hor])/1e6).tolist())
		self._updateConfParametersOnController()
		
		
	def onBeamDistance_vert( self, event ):
		Value = self._changeValueIfFloat(self.BeamGap_vert, self.tc_BeamDistance_vert.GetValue())
		if Value > 0 and not Value == self.BeamGap_vert:
			self.BeamGap_vert = Value
			self._updateConfParametersByBeamDistances_vert()
		self.tc_BeamDistance_vert.SetValue(str(self.BeamGap_vert))
		
		self._updateConfParametersOnController()
		
	def onConfocalStepwidth_vert( self, event ):
		Value = self._changeValueIfFloat(self.ConfStepwidth_vert,self.tc_ConfocalStepwidth_vert.GetValue())
		if Value > 0 and not Value == self.ConfStepwidth_vert:
			self.ConfStepwidth_vert = Value
			self._updateConfParametersByBeamDistances_vert()
		self.tc_ConfocalStepwidth_vert.SetValue(str(self.ConfStepwidth_vert))
		
		self._updateConfParametersOnController()
	
	
	def onBeamDistance_hor( self, event ):
		Value = self._changeValueIfFloat(self.BeamGap_hor, self.tc_BeamDistance_hor.GetValue())
		if Value > 0 and not Value == self.BeamGap_hor:
			self.BeamGap_hor = Value
			self._updateConfParametersByBeamDistances_hor()
		self.tc_BeamDistance_hor.SetValue(str(self.BeamGap_hor))
		
		self._updateConfParametersOnController()
		
	def onConfocalStepwidth_hor( self, event ):
		Value = self._changeValueIfFloat(self.ConfStepwidth_hor,self.tc_ConfocalStepwidth_hor.GetValue())
		if Value > 0 and not Value == self.ConfStepwidth_hor:
			self.ConfStepwidth_hor = Value
			self._updateConfParametersByBeamDistances_hor()
		self.tc_ConfocalStepwidth_hor.SetValue(str(self.ConfStepwidth_hor))
		
		self._updateConfParametersOnController()
		
	
	def onNoOfBeams( self, event ):
		Value = int(self._changeValueIfFloat(self.BeamsPerImage,self.tc_NoOfBeams.GetValue()))
		if Value >= 1 and not self.BeamsPerImage == Value:
			self.BeamsPerImage = Value
			self._updateConfParametersByBeamNumbers()
		self.tc_NoOfBeams.SetValue(str(self.BeamsPerImage))
		
		self._updateConfParametersOnController()
		
	def onConfocalNumberOfSteps(self,event):
		Value = int(self._changeValueIfFloat(self.ImgsPerPlane,self.tc_ConfocalNumberOfSteps.GetValue()))
		if Value >= 1 and not self.ImgsPerPlane == Value:
			self.ImgsPerPlane = Value
			self._updateConfParametersByBeamNumbers()
		self.tc_ConfocalNumberOfSteps.SetValue(str(self.ImgsPerPlane))
		
		self._updateConfParametersOnController()
	
	
	def onModeConfocal(self, event):
		Value = self.cb_confocal.GetValue()
		self.mi.setModeConfocal(Value)
	
	def onModeAverage(self, event):
		Value = self.cb_average.GetValue()
		self.mi.setModeAverage(Value)
	
	
	def on488nm( self, event ):
		event.Skip()
	def on568nm( self, event ):
		event.Skip()
	def onStartMeasurement( self, event ):
		"""reads all settings from the textControls of MiserbMainGui,
		executes the mi.measure function with these and only these
		settings!!"""
		
		############ExposureTimes	- TsExp:
		TsExp		= []
		
		#CGK: Correspondence of ExpTime and Cameras????? 
		for i in range(self._numberOfCams):
			if self._CamSizer_cbCam[i].GetValue():
				TsExp.append(self._CamSizer_tcTexpValue[i])
			else:
				TsExp.append(0)
				
		if (N.asarray(TsExp) == 0).all():
			print "Please Select at least one camera"
			return
		
		self.mi.measure(path = self.measureOutputFolder,\
			timer_numberOfReruns = self.TimerQuantityReruns, timer_secondsBetweenReruns = self.TimeBetweenMeasurements)
	
	def onStopMeasurement( self, event ):
		self.mi.stopMeasurement()
	
	def onClose( self, event ):
		if not self.closed:
			self.closed = True
			self.mi.close()
		
		#self.Parent.close()
	
	def onOpen( self, event ):
		event.Skip()
		
		
	def _makeLaserOpenCloseFunc(self, laserIndex, checkBox):
		"""this function wraps the active laser checkbox callback function for the LaserCheckBox"""
		#why wrapping necessary??
		return (lambda event: self._onLaserCheckBox(event,laserIndex, checkBox))
	
	def _onLaserCheckBox(self, event, laserIndex, checkBox):
		self.mi.setLaserOn(laserIndex, checkBox.GetValue())
	
	
	def _makeGetLaserPowerTCFunc(self,laserIndex,textControl):
		"""this function wraps the laserPower Callback function for the LaserPower Text Controls"""
		#why wrapping necessary??
		return (lambda event: self._LaserPowerTCFunc(event,laserIndex, textControl))
	
	def _LaserPowerTCFunc(self,event,laserIndex,textControl):
		"""textControl function for laser power"""
		#####compute value of textBox, 
		#####check if its a number an within the allowed region
		#####the value is still the direct laserControl Value in Voltage or DB
		#####should be changed to percent!!!
		lr = laserIndex
		value = self._changeValueIfFloat(self._LaserSizer_tcPowerValue[lr],\
										textControl.GetValue())
		
		if value >= self.laserControl.laserUnit.settings.minPower[laserIndex] and\
			value <= self.laserControl.laserUnit.settings.maxPower[laserIndex]:
			
			self._LaserSizer_tcPowerValue[lr] = value
			self.mi.setLaserPowers(lr, value)
			self.mi.setLaserColors(lr, self._laserColors[lr])
			
		textControl.\
				SetValue("%005.2f" %self._LaserSizer_tcPowerValue[lr])
	
	
	def _makeCamIncludeMeasFunc(self, camIndex, checkBox):
		return (lambda event: self.onTexpCheckBox(event, camIndex, checkBox))
	
	def onTexpCheckBox(self, event, camIndex, checkBox):
		self.mi.setCameraOn(camIndex, checkBox.GetValue())
	
	def _makeGetLaserTexpTCFunc(self,camIndex,textControl):
		"""this function wraps the ExpTime Callback function for the ExpTime Text Controls"""
		#why wrapping necessary??
		return (lambda event: self._TexpTCFunc(event,camIndex, textControl))
	
	def _TexpTCFunc(self,event,camIndex,textControl):
		"""textControl function for Texp"""
		#####compute value of textBox, 
		#####check if its a number an within the allowed region
		#####the value is still the direct laserControl Value in Voltage or DB
		#####should be changed tso percent!!!
		cr = camIndex
		value = self._changeValueIfFloat(self._CamSizer_tcTexpValue[cr],\
										textControl.GetValue())
		
		self._CamSizer_tcTexpValue[cr] = value/1000.0

		self.mi.setExposureTimes( cr, self._CamSizer_tcTexpValue[cr] )
		
		#textControl.\
		#		SetValue("%005.2f" %(value))
	
	def on_tc_outputPath(self,event):
		self.measureOutputFolder = self.mi.storeCtrl.setPath(self.tc_outputPath.GetValue())
		self.tc_outputPath.SetValue(str(self.measureOutputFolder))
	
	
	def _setLaserCamSizer(self):
		"""sets laserControl Gui Elements!"""
		self._LaserSizer_cbColor		=	[]		#checkboxes, Laser Lines
		self._LaserSizer_stColor		=	[]		#staticText, Laser Line Identifiers
		self._LaserSizer_tcPower		=	[]		#textControl, LaserPowers
		self._LaserSizer_tcPowerValue	=	[]		#values of Laser Power Text Controls
		self._LaserSizer_btTakePower	=	0 		#there is only one Button
		
		self._CamSizer_cbCam			=	[]		#checkboxes, Active Cameras
		self._CamSizer_stCam			= 	[]		#staticText,  Cam Identifiers
		self._CamSizer_tcTexp			=	[]		#textControl, Exposure Times
		self._CamSizer_tcTexpValue		=	[]		#values of Exposure Times
		self._CamSizer_btTakeTexp		=	0		#there is only one Button
		
		
		"""placing of the laserSettings-Controls"""
		for lr in range(self._numberOfLaser):
			
			staticText	= wx.StaticText( self.m_panel1, wx.ID_ANY,\
						 unicode(self._laserColors[lr]),\
						wx.DefaultPosition, wx.DefaultSize, 0 )
			staticText.Wrap( -1 )
			checkBox 	= wx.CheckBox( self.m_panel1, wx.ID_ANY, \
								unicode("active"), wx.DefaultPosition,\
								 wx.DefaultSize, wx.CHK_2STATE )	
			textControlP= wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString,\
						wx.DefaultPosition, wx.DefaultSize,wx.TE_PROCESS_ENTER )
			
			
			#gSizer1.Add( self.bt_start, 0, wx.ALL, 5 )
			
			self.laserSizer.Add(staticText,0,wx.ALL,5)
			self.laserSizer.Add( checkBox, 0, wx.ALL, 5 )
			self.laserSizer.Add( textControlP, 0, wx.ALL, 5 )
			
			self._LaserSizer_tcPower.append(textControlP)
			self._LaserSizer_stColor.append(staticText)
			self._LaserSizer_cbColor.append(checkBox)
			
			
			#####standard values:
			self._LaserSizer_tcPowerValue.append(\
				self.laserControl.laserUnit.settings.minPower[lr])
			#####added CameraManager On/Off checkBox to the elementsArray which is Disabled during measurement
			self._btDisable.append(checkBox)
			self._btDisable.append(textControlP)
			
			"""self._LaserSizer_tcPowerValue.append(\
				self.laserControl.laserUnit.settings.minPower[lr])"""
			########################+ button take cam settings?
		
		
		self._LaserSizer_btTakePower	=	wx.Button( self.m_panel1,\
							 wx.ID_ANY, u"take Power",\
							 wx.DefaultPosition, wx.DefaultSize, 0 )
		self.laserSizer.AddSpacer((0,0),1,wx.EXPAND,5)
		self.laserSizer.AddSpacer((0,0),1,wx.EXPAND,5)
		self.laserSizer.Add( self._LaserSizer_btTakePower, 0, wx.ALL, 5 )
		
		self._btDisable.append(self._LaserSizer_btTakePower)
			
			
		"""placing of the camSettings-Controls"""
		for cr in range(self._numberOfCams):
			
			staticText	= wx.StaticText( self.m_panel1, wx.ID_ANY,\
						 unicode(self._camNames[cr]),\
						wx.DefaultPosition, wx.DefaultSize, 0 )
			staticText.Wrap( -1 )
			checkBox 	= wx.CheckBox( self.m_panel1, wx.ID_ANY, \
								unicode("active"), wx.DefaultPosition,\
								 wx.DefaultSize, wx.CHK_2STATE )
			textControlT= wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString,\
						wx.DefaultPosition, wx.DefaultSize,wx.TE_PROCESS_ENTER )
			
			self.camSizer.Add(staticText,0,wx.ALL,5)
			self.camSizer.Add( checkBox, 0, wx.ALL, 5 )
			self.camSizer.Add( textControlT, 0, wx.ALL, 5 )
			
			
			self._btDisable.append(checkBox)
			self._btDisable.append(textControlT)
			
			
			
			self._CamSizer_tcTexp.append(textControlT)
			self._CamSizer_stCam.append(staticText)
			self._CamSizer_cbCam.append(checkBox)
			
			#cam is there??
			if not self._cams[cr]:
				staticText.Enable(False)
				checkBox.Enable(False)
				textControlT.Enable(False)
			else:
				checkBox.Enable(True)
			#####standard values:
			self._CamSizer_tcTexpValue.append(0.1)	#100ms
			
			########################+ button take LaserControl settings?
		self._CamSizer_btTakeTexp = wx.Button( self.m_panel1, wx.ID_ANY, u"take Texp",\
							 wx.DefaultPosition, wx.DefaultSize, 0 )
		self.camSizer.AddSpacer((0,0),1,wx.EXPAND,5)
		self.camSizer.AddSpacer((0,0),1,wx.EXPAND,5)
		self.camSizer.Add( self._CamSizer_btTakeTexp, 0, wx.ALL, 5 )			
		
		self._btDisable.append(self._CamSizer_btTakeTexp)
	
		
		#if not self._cams[cr]:
		#		self._CamSizer_btTakeTexp.Enable(False)
			
		self.mainSizer.Fit(self)	
						
	def _initLaserCamSizer(self):
		for lr in range(self._numberOfLaser):
			#initial state:
			#####all CheckBoxs off!
			
			self._LaserSizer_cbColor[lr].SetValue(wx.CHK_UNCHECKED)
			
			"""later on, the time calculation function is set to the controls!"""
			self._LaserSizer_cbColor[lr].Bind( wx.EVT_CHECKBOX,\
							self._makeLaserOpenCloseFunc(lr,self._LaserSizer_cbColor[lr]))
			
			
			"""functions to TextControl setting of realistic values:"""
			#######set functions to textControl
			
			self._LaserSizer_tcPower[lr].SetValue(\
					"%005.2f" %self._LaserSizer_tcPowerValue[lr])
			
			
			self._LaserSizer_tcPower[lr].Bind( wx.EVT_KILL_FOCUS, \
								self._makeGetLaserPowerTCFunc(lr,self._LaserSizer_tcPower[lr]) )
			self._LaserSizer_tcPower[lr].Bind( wx.EVT_TEXT_ENTER, \
								self._makeGetLaserPowerTCFunc(lr,self._LaserSizer_tcPower[lr]) )
			
			
		self._LaserSizer_btTakePower.Bind( wx.EVT_BUTTON, self.onTakePower )	

		for cr in range(self._numberOfCams):
			self._CamSizer_tcTexp[cr].SetValue(\
					"%005.2f" %(self._CamSizer_tcTexpValue[cr]*1000))
			
			self._CamSizer_cbCam[cr].Bind( wx.EVT_CHECKBOX,\
							self._makeCamIncludeMeasFunc(cr,self._CamSizer_cbCam[cr]))
			
			self._CamSizer_tcTexp[cr].Bind( wx.EVT_KILL_FOCUS, \
								self._makeGetLaserTexpTCFunc(cr,self._CamSizer_tcTexp[cr]) )
			self._CamSizer_tcTexp[cr].Bind( wx.EVT_TEXT_ENTER, \
								self._makeGetLaserTexpTCFunc(cr,self._CamSizer_tcTexp[cr]) )
		
		self._CamSizer_btTakeTexp.Bind( wx.EVT_BUTTON, self.onTakeTexp )
			
			
	def onTakePower(self,event):
		#copy LaserPowers from LaserController-Gui to Gui-TextControls
		laserPower = self.laserControl.getLaserPower()
		if len(laserPower) == self._numberOfLaser:
			for lr in range(self._numberOfLaser):
				self._LaserSizer_tcPowerValue[lr] = laserPower[lr]
				self.mi.setLaserPowers(lr, laserPower[lr])
				self._LaserSizer_tcPower[lr].\
					SetValue("%005.2f" %self._LaserSizer_tcPowerValue[lr])
			
	def onTakeTexp(self,event):
		#copy ExposureTimes from camera to Gui-TextControls
		for lr in range(self._numberOfCams):
			if self._cams[lr]:
				
				self._CamSizer_tcTexpValue[lr] = self._cams[lr].expTime
				self.mi.setExposureTimes(lr, self._CamSizer_tcTexpValue[lr])
				#self._CamSizer_tcTexp[lr].\
				#	SetValue("%005.2f" %(self._CamSizer_tcTexpValue[lr]*1000))
					
					
	def onStartPostProcess( self, event ):
		inputFolder = self.tc_pp_InputPath.value()
		
	class pp:
		inputPath				= "C:/"
		outputPath				= "C:/"
		numberOfHolograms		= 1
		numberOfPlanes			= 1
		numberOfImagesPerPlane	= 1
		numberOfBeamsPerPicture	= 1
		
	def on_tc_ppInputPath( self, event ):
		self.pp.inputPath = self.tc_ppInputPath.GetValue()
	
	
	def on_tc_ppOutputPath( self, event ):
		self.pp.outputPath = self.tc_ppOutputPath.GetValue()
	
	
	def on_tc_ppNumberOfHolograms( self, event ):
		self.pp.numberOfHolograms = int(self.tc_ppNumberHolograms.GetValue())
	
	
	def on_tc_ppNumberOfPlanes( self, event ):
		self.pp.numberOfPlanes = int(self.tc_ppNumberPlanes.GetValue())
	
	
	def on_tc_ppNumberOfImagesPerPlane( self, event ):
		self.pp.numberOfImagesPerPlane = \
				int(self.tc_ppNumberImagesPlane.GetValue())
	
	
	def on_tc_ppNumberBeamsPerPicture( self, event ):
		self.pp.numberOfBeamsPerPicture =\
				int(self.tc_ppNumberBeamsPicture.GetValue())
				
	def on_ppStartPostProcess( self, event ):
		ppd = MiSerBHologram.PostProcessData(self.pp.inputPath)
		ppc = MiSerBHologram.ConfocalPPClass(PPD = ppd, avg = False, cWidth = 5,\
			numMax = self.pp.numberOfBeamsPerPicture,\
			numImgPlane = self.pp.numberOfImagesPerPlane,\
			deltaBeam = 100,
			numHolos = self.pp.numberOfHolograms,\
			numZPlanes = self.pp.numberOfPlanes,
			tiffStack = False,\
			plot = False,
			picPer = 1)
		
		planes = N.arange(self.pp.numberOfPlanes)
		holoIndxs = N.arange(self.pp.numberOfHolograms)
		ppc.konfkPostProcess(plane = planes, holoIndx = holoIndxs,\
				outFolder = self.pp.outputPath)
		
	def on_setOutputFolder( self, event ):
		dlg = wx.DirDialog(self, message="Choose output path...",\
			defaultPath="C:\\",style=wx.FD_CHANGE_DIR)
		dlg.ShowModal()
		self.measureOutputFolder = self.mi.storeCtrl.setPath(dlg.GetPath())
		self.tc_outputPath.SetValue(self.measureOutputFolder)
		dlg.Destroy()
	
	def on_setPPInputFolder( self, event ):
		dlg = wx.DirDialog(self, message="choose path for input",\
			defaultPath=self.pp.inputPath,style=wx.FD_CHANGE_DIR)
		dlg.ShowModal()
		self.pp.inputPath = dlg.GetPath()
		self.tc_ppInputPath.SetValue(self.pp.inputPath)
		dlg.Destroy()
		
	def on_setPPOutputFolder( self, event ):
		dlg = wx.DirDialog(self, message="choose path for output",\
			defaultPath=self.pp.outputPath,style=wx.FD_CHANGE_DIR)
		dlg.ShowModal()
		self.pp.outputPath = dlg.GetPath()
		self.tc_ppOutputPath.SetValue(self.pp.outputPath)
		dlg.Destroy()
	
	def _getDateFormatStringAndSecondsFromString(self,dateString):
		"""this function constructs from a string that contains a time-duration
			to a specific format and returns also its value in seconds as 
			a integer. If the value is negativ an error ocurred and the input
			dateString is invalid
			
			@param dateString: String that contains a duration, e.g. 30min 5h
			@return: time duration as a string, time-duration in seconds"""
		
		days	= 0
		hours	= 0
		min		= 0
		sec		= 0
		stringBuffer = dateString
		
			
		if stringBuffer.count("d"):
			dPos = stringBuffer.index("d")
			i = dPos
			while i-1 >= 0 and \
						(stringBuffer[i-1]>="0" or stringBuffer[i-1] <= "9"):
				i-=1
			if 	i != dPos:
				days = int(stringBuffer[i:dPos])
			stringBuffer = stringBuffer[0:i] + stringBuffer[dPos+1:]
			
		if stringBuffer.count("m"):
			mPos = stringBuffer.index("m")
			i = mPos
			while i-1 >= 0 and \
						(stringBuffer[i-1]>="0" and stringBuffer[i-1] <= "9"):
				i-=1
			
			if 	i != mPos:
				min = int(stringBuffer[i:mPos])
			stringBuffer = stringBuffer[0:i] + stringBuffer[mPos+1:]
		
		if stringBuffer.count("h"):
			hPos = stringBuffer.index("h")
			i = hPos
			while i-1 >= 0 and \
						(stringBuffer[i-1]>="0" and stringBuffer[i-1] <= "9"):
				i-=1
			if 	i != hPos:
				hours = int(stringBuffer[i:hPos])
			stringBuffer = stringBuffer[0:i] + stringBuffer[hPos+1:]
		
		if stringBuffer.count("s"):
			sPos = stringBuffer.index("s")
			i = sPos
			while i-1 >= 0 and \
						(stringBuffer[i-1]>="0" and stringBuffer[i-1] <= "9"):
				i-=1
			if 	i != sPos:
				sec = int(stringBuffer[i:sPos])
			stringBuffer = stringBuffer[0:i] + stringBuffer[sPos+1:]
			
		time  = (sec + (min + (hours + days*24)*60)*60) 
		sec   = time %60
		time0 = (time-sec)/60
		min   = time0 %60
		time0 = (time0-min)/60
		hours = time0
		
		string = "%dh " %hours  + "%dm " %min + "%ds" %sec
		
		
		#Output of days killed - makes no sense
		#hours = time0%24
		#time0 = (time0-hours)/24
		#days  = time0
		
		#string = "%dd " %days + "%dh " %hours  + "%dm " %min + "%ds" %sec
		
			
		return string,time
	
	def onTimerQuantity( self, event ):
		self.TimerQuantityReruns = \
		int(self._changeValueIfFloat(self.TimerQuantityReruns,
			self.tc_timerQuantity.GetValue()))
		self.tc_timerQuantity.SetValue(str(self.TimerQuantityReruns))
		
		self.mi.setTimer_Repetitions(self.TimerQuantityReruns)
	
	def onTimerTimeBetweenMeasurements( self, event ):
		dateString = self.tc_timerTimeBetweenMeasurements.GetValue()
		
		dateString, seconds = \
		self._getDateFormatStringAndSecondsFromString(dateString)
		
		if seconds >= 0:
			self.TimeBetweenMeasurements = seconds
			self.TimeBetweenMeasurementsString = dateString
			self.tc_timerTimeBetweenMeasurements.SetValue(\
				self.TimeBetweenMeasurementsString)
		else:
			self.tc_timerTimeBetweenMeasurements.SetValue(\
				self.TimeBetweenMeasurementsString)
			
		self.mi.setTimer_TimeBtwRepetitions(self.TimeBetweenMeasurements)
			
			
	def update(self,*args):
		if 'TimerState' in args or not args:
			self.cb_TimerActive.SetValue(self.mi.mp.timerActive)
			if self.mi.mp.timerActive:
				self.cb_TimerActive.SetBackgroundColour((0,100,0))
			else:
				self.cb_TimerActive.SetBackgroundColour((218,208,200))
		if 'Timer' in args or not args:
			self.tc_timerQuantity.SetValue(str(self.mi.mp.timer_numberOfReruns))
			self.tc_timerTimeBetweenMeasurements.SetValue(strftime("%Hh %Mm %Ss",gmtime(self.mi.mp.timer_secondsBetweenReruns)))
		if 'SampleOrientation' in args or not args:
			if self.mi.mp.sampleOrientation == 'vertical':
				self.cb_sample_vertical.SetValue(True)
				self.cb_sample_horizontal.SetValue(False)
			else: 
				self.cb_sample_vertical.SetValue(False)
				self.cb_sample_horizontal.SetValue(True)
		if 'MeasMode' in args or not args:
			if self.mi.mp.confocal:
				self.cb_confocal.SetValue(True)
			else:
				self.cb_confocal.SetValue(False)
			if self.mi.mp.average:
				self.cb_average.SetValue(True)
			else:
				self.cb_average.SetValue(False)
		if 'DurationOfOneMeasurement' in args or not args:
			#!!!!!Change this here!!!!!
			self.st_DurationMeasurement.SetLabel(strftime("%Hh %Mm %Ss",gmtime(round(self.mi.mp.DurationOfMeasurement))))
		if 'MeasurementActive' in args or not args:
			"""
			if self.mi.mp.measurementActive:
				if self.mi.mp.confocal:
					self.cb_confocal.SetBackgroundColour((0,100,0))
				else:
					self.cb_average.SetBackgroundColour((0,100,0))
			else:
				self.cb_confocal.SetBackgroundColour((218,208,200))
				self.cb_average.SetBackgroundColour((218,208,200))
			"""
			pass
		
		if 'StagePos' in args or not args:
			positions = (N.asarray(self.mi.mp.positions)*1E6).round(2)
			self.tcs_startPositionValues = positions[0].tolist()
			self.tcs_endPositionValues = positions[1].tolist()
			
			self.tc_x0.SetValue(str(self.tcs_startPositionValues[0]))
			self.tc_xe.SetValue(str(self.tcs_endPositionValues[0]))
			self.tc_y0.SetValue(str(self.tcs_startPositionValues[1]))
			self.tc_ye.SetValue(str(self.tcs_endPositionValues[1]))
			self.tc_z0.SetValue(str(self.tcs_startPositionValues[2]))
			self.tc_ze.SetValue(str(self.tcs_endPositionValues[2]))
			self.tc_numberOfPositionSteps.SetValue(str(self.mi.mp.positionSteps))
		if 'MirrorPos' in args or not args:
			#Vertical Sample Position
			mirrPos = (N.asarray(self.mi.mp.mirrorPos_vert)*1E6).round(2)
			self.tcs_startPointValues_vert = mirrPos[0].tolist()
			self.tcs_endPointValues_vert = mirrPos[1].tolist()
			
			self.tc_startPoint_x_vert.SetValue(str(mirrPos[0][0]))
			self.tc_startPoint_y_vert.SetValue(str(mirrPos[0][1]))
			self.tc_endPoint_x_vert.SetValue(str(mirrPos[1][0]))
			self.tc_endPoint_y_vert.SetValue(str(mirrPos[1][1]))
			
			#Horizontal Sample Position
			mirrPos = (N.asarray(self.mi.mp.mirrorPos_hor)*1E6).round(2)
			self.tcs_startPointValues_hor = mirrPos[0].tolist()
			self.tcs_endPointValues_hor = mirrPos[1].tolist()
			self.tc_startPoint_x_hor.SetValue(str(mirrPos[0][0]))
			self.tc_startPoint_y_hor.SetValue(str(mirrPos[0][1]))
			self.tc_endPoint_x_hor.SetValue(str(mirrPos[1][0]))
			self.tc_endPoint_y_hor.SetValue(str(mirrPos[1][1]))
			
			self.ImgsPerPlane = self.mi.mp.ImgsPerPlane
			self.BeamsPerImage = self.mi.mp.BeamsPerImage
			
			self._updateConfParametersByBeamNumbers()
		if 'IncludeCamsInMeas' in args or not args:
			for i in range(len(self.mi.mp.CameraOn)):
				self._CamSizer_cbCam[i].SetValue(self.mi.mp.CameraOn[i])
		if 'ExposureTimes' in args or not args:
			for i in range(len(self.mi.mp.TsExp)):
				self._CamSizer_tcTexp[i].SetValue(str(self.mi.mp.TsExp[i]*1000))
				self._CamSizer_tcTexpValue[i] = self.mi.mp.TsExp[i]
		if 'IncludeLasersInMeas' in args or not args:
			for i in range(len(self.mi.mp.LaserOn)):
				self._LaserSizer_cbColor[i].SetValue(self.mi.mp.LaserOn[i])
		if 'LaserPowers' in args or not args:
			for i in range(len(self.mi.mp.LaserPowers)):
				self._LaserSizer_tcPower[i].SetValue(str(self.mi.mp.LaserPowers[i]))
				self._LaserSizer_tcPowerValue[i] = self.mi.mp.LaserPowers[i]
			
				
				
			