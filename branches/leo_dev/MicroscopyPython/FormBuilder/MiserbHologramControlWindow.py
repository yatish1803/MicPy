from MicroscopyPython.FormBuilder._MiserbHologramControlWindow import _MiserbHologramControlWindow
from MicroscopyPython import DataStructures
import wx
import numpy as N
##########for closer precision the slider goes from 0 to 10000
##########100% corresponds to 10000

class MiserbHologramControlWindow(_MiserbHologramControlWindow):
	def __init__(self,hologram,pos,title = 'Laser Control',settings = None):
		_MiserbHologramControlWindow.__init__(self,None)
		
		if (type(pos)==type(())) and len(pos) == 2:
			self.Move(pos)
		
		self.SetTitle(title)
		self._hologram = hologram
		self._settings = settings
		
		self._sliderMax = 10000.0
		################################Arrays of the ControlFields####################	
		self._tcsGrating = [\
							[self.tc_grating488_period,self.tc_grating488_angle],\
							[self.tc_grating543_period,self.tc_grating543_angle],\
							[self.tc_grating633_period,self.tc_grating633_angle],\
							[self.tc_gratingXXX_period,self.tc_gratingXXX_angle]]
		
		self._tcsMaxLut = [\
							self.tc_maxLut488,\
							self.tc_maxLut543,\
							self.tc_maxLut633,\
							self.tc_maxLutXXX]
		
		self._tcsHoloCfg	= [\
								[self.tc_axiconPeriod],\
								[self.tc_sphericallensRadius,self.tc_sphericallensRmax]]
		
		self._tcsRingMask	= [\
							self.tc_ringmaskInnerRadius,\
							self.tc_ringmaskOuterRadius]
		
		self._tcsRndCircMask= [\
							self.tc_randomCircMaskInnerRadius,\
							self.tc_randomCircMaskOuterRadius,
							self.tc_randomCircMaskLp]
		
		self._slsHoloCfg	= [\
							self.sl_axiconPeriod,\
							self.sl_sphericallensRadius]
		
		self._slsRingMask	= [\
							self.sl_ringmaskInnerRadius,\
							self.sl_ringmaskOuterRadius]
		
		################################Arrays of the ControlFieldsValues##############
		if not self._settings:
			self._tcsGratingValues	= [\
								[0,0],\
								[0,0],\
								[0,0],\
								[0,0]]
			
			self._tcsMaxLutValues	= [\
								0,
								0,
								0,
								0]
			
			self._tcsHoloCfgValues	= [\
									[0],\
									[0,0]]
			
			self._tcsRingMaskValues	= [\
									0,0]
			
			self._tcsRndCircMaskValues	= [\
											0,0,0]
			
			self._holoTypeValue			= 0				#0 for Axicon, 1 for SphericalLens
			
			self._cbLiveGenerationValue	= 0
			
	
		self.Show()
			
	def _changeValueIfFloat(self,oldValue,newValue):
		"""returns new Value as Float, if Possible"""
		try:
			return float(newValue)
		except:
			return oldValue
		
	def _setStartSettings(self):
		pass
	
	def _makeGratingChangeFunc(self, laserIndex,checkBox):
		return (lambda event: self._LaserOpenClose(event, laserIndex, checkBox))
	
	def _makeReadLaserPowerFunc(self,laserIndex,slider):
		return (lambda event: self._readLaserPower(event,laserIndex, slider))
	
	def _makeGetLaserPowerTCFunc(self,laserIndex,textControl):
		return (lambda event: self._getLaserPowerTC(event,laserIndex, textControl))
	
	def _getLaserPowerTC(self,event,laserIndex,textControl):
		#####compute value of textBox, 
		#####check if its a number an within the allowed region
		#####the value is still the direct laserControl Value in Voltage or DB
		#####should be changed to percent!!!
		
		value = self._changeValueIfFloat(self.tc_Laser[laserIndex],textControl.GetValue())
		if value >= self.laserUnit.settings.minPower[laserIndex] and\
			value <= self.laserUnit.settings.maxPower[laserIndex]:
			self._laserPower[laserIndex] = value
		self.tc_Laser[laserIndex].SetValue(str(self._laserPower[laserIndex]))
		
		#actualize slider Value
		self.sl_Laser[laserIndex].SetValue(int( \
						(self._laserPower[laserIndex] - self._laserPowerOffset[laserIndex])/self._laserPowerScale[laserIndex] - 0.5))
		
		self._sendNewLaserPowerIfAllowed(laserIndex)
		
	def _LaserOpenClose(self,event,laserIndex,checkBox):
		if self._multiLaserOperation:
			if self.cb_Laser[laserIndex].GetValue() == wx.CHK_CHECKED:
				self.laserUnit.setAOTFModulation(self._laserPower[laserIndex]\
												,self._laserColors[laserIndex])
				self.laserUnit.switchOnColor(self._laserColors[laserIndex], on = True)
			else:
				self.laserUnit.switchOnColor(self._laserColors[laserIndex], on = False)
		
		else:
			#if only one laser can be on at a time, all other lasers are switched off
			#before selecting the one laser
			if self.cb_Laser[laserIndex].GetValue() == wx.CHK_CHECKED:
				for lr in range(self._numberOfLaser):
					if lr != laserIndex:
						self.cb_Laser[lr].SetValue(wx.CHK_UNCHECKED)
				
				self.laserUnit.setAOTFModulation(0.0)
				self.laserUnit.setSingleColor(self._laserColors[laserIndex])
				self.laserUnit.setAOTFModulation(self._laserPower[laserIndex])
			else:
				self.laserUnit.setAOTFModulation(0.0)
				self.laserUnit.switchOnColor(self._laserColors[laserIndex], on = False)
				
	def _sliderGetPower(self,laserIndex,slider):
		if self._laserPowerScale[laserIndex]:
			return (slider.GetValue()*self._laserPowerScale[laserIndex]+ self._laserPowerOffset[laserIndex])
		else:
			return 0.0
		
	
	def _readLaserPower(self,event,laserIndex, slider):	
		self._laserPower[laserIndex] = \
					self._sliderGetPower(laserIndex,self.sl_Laser[laserIndex])
		#actualize value of laser TextControl
		self.tc_Laser[laserIndex].SetValue(repr(self._laserPower[laserIndex]))
		self._sendNewLaserPowerIfAllowed(laserIndex)
		
	def _sendNewLaserPowerIfAllowed(self,laserIndex):
		if self.cb_Laser[laserIndex].GetValue() == wx.CHK_CHECKED or self._multiLaserOperation:
			self.laserUnit.setAOTFModulation(self._laserPower[laserIndex],
											color = self._laserColors[laserIndex])
			
	def _setLaserControl(self):
		self.cb_Laser	=	[]
		self.sl_Laser	=	[]
		self.tc_Laser	=	[]
		
		for lr in range(self._numberOfLaser):
			checkBox 	= wx.CheckBox( self.m_panel1, wx.ID_ANY, \
								unicode(self._laserColors[lr]), wx.DefaultPosition,\
								 wx.DefaultSize, wx.CHK_2STATE )
			
			slider 		= wx.Slider( self.m_panel1, wx.ID_ANY, 0, 0, self._sliderMax, \
									wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
			
			textControl	= wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString,\
										 wx.DefaultPosition, wx.DefaultSize,wx.TE_PROCESS_ENTER )
			
			self.laserControlSizer.Add( checkBox, 0, wx.ALL, 5 )
			self.laserControlSizer.Add( slider, 0, wx.ALL, 5 )
			self.laserControlSizer.Add( textControl, 0, wx.ALL, 5 )
			
			self.cb_Laser.append(checkBox)
			self.sl_Laser.append(slider)
			self.tc_Laser.append(textControl)
			
		self.mainSizer.Fit(self)	
			
			
	def _initLaserControl(self):
		if (not self.laserUnit.settings.controlType == 'nidaq') and (not self.laserUnit.opened):
			return
		for lr in range(self._numberOfLaser):
			######checkBox for ON/OFF
			if self.stateOnOff[lr]:
				self.cb_Laser[lr].SetValue(wx.CHK_CHECKED)
			else:
				self.cb_Laser[lr].SetValue(wx.CHK_UNCHECKED)
			#set functions to checkbox
			self.cb_Laser[lr].Bind( wx.EVT_CHECKBOX,\
							self._makeLaserOpenCloseFunc(lr,self.cb_Laser[lr]))
			
			######slider for laserPower
			self.sl_Laser[lr].SetValue(int( \
							(self._laserPower[lr] - self._laserPowerOffset[lr])/self._laserPowerScale[lr] - 0.5))
			
			#set functions to slider
			self.sl_Laser[lr].Bind( wx.EVT_COMMAND_SCROLL_THUMBTRACK, \
								self._makeReadLaserPowerFunc(lr,self.sl_Laser[lr]))
			
			#######set functions to textControl
			
			self.tc_Laser[lr].SetValue(str(self._laserPower[lr]))
			
			self.tc_Laser[lr].Bind( wx.EVT_KILL_FOCUS, \
								self._makeGetLaserPowerTCFunc(lr,self.tc_Laser[lr]) )
			self.tc_Laser[lr].Bind( wx.EVT_TEXT_ENTER, \
								self._makeGetLaserPowerTCFunc(lr,self.tc_Laser[lr]) )
		
		
		
		
		
		
	def onTcGrating488( self, event ):
		#period
		self._tcsGratingValues[0][0] = self._changeValueIfFloat(\
				self._tcsGratingValues[0][0],self._tcsGrating[0][0].GetValue())
		self._tcsGrating[0][0].SetValue(str(self._tcsGratingValues[0][0]))
		#angle
		self._tcsGratingValues[0][1] = self._changeValueIfFloat(\
				self._tcsGratingValues[0][1],self._tcsGrating[0][1].GetValue())
		self._tcsGrating[0][1].SetValue(str(self._tcsGratingValues[0][1]))
	
	
	def onTcGrating543( self, event ):
		#period
		self._tcsGratingValues[1][0] = self._changeValueIfFloat(\
				self._tcsGratingValues[1][0],self._tcsGrating[1][0].GetValue())
		self._tcsGrating[1][0].SetValue(str(self._tcsGratingValues[1][0]))
		#angle
		self._tcsGratingValues[1][1] = self._changeValueIfFloat(\
				self._tcsGratingValues[1][1],self._tcsGrating[1][1].GetValue())
		self._tcsGrating[1][1].SetValue(str(self._tcsGratingValues[1][1]))
	
	
	
	
	def onTcGrating633( self, event ):
		#period
		self._tcsGratingValues[2][0] = self._changeValueIfFloat(\
				self._tcsGratingValues[2][0],self._tcsGrating[0][0].GetValue())
		self._tcsGrating[2][0].SetValue(str(self._tcsGratingValues[0][0]))
		#angle
		self._tcsGratingValues[2][1] = self._changeValueIfFloat(\
				self._tcsGratingValues[2][1],self._tcsGrating[2][1].GetValue())
		self._tcsGrating[2][1].SetValue(str(self._tcsGratingValues[2][1]))
	
	
	
	
	def onTcGratingXXX( self, event ):
		#period
		self._tcsGratingValues[3][0] = self._changeValueIfFloat(\
				self._tcsGratingValues[3][0],self._tcsGrating[3][0].GetValue())
		self._tcsGrating[3][0].SetValue(str(self._tcsGratingValues[3][0]))
		#angle
		self._tcsGratingValues[3][1] = self._changeValueIfFloat(\
				self._tcsGratingValues[3][1],self._tcsGrating[3][1].GetValue())
		self._tcsGrating[3][1].SetValue(str(self._tcsGratingValues[3][1]))
	
	
	
	
	def onTcMaxLut488( self, event ):
		self._tcsMaxLutValues[0] = self._changeValueIfFloat(\
		self._tcsMaxLutValues[0],self._tcsMaxLut[0].GetValue())
		self._tcsMaxLut[0].SetValue(str(self._tcsMaxLutValues[0]))
	
	
	def onTcMaxLut543( self, event ):
		self._tcsMaxLutValues[1] = self._changeValueIfFloat(\
		self._tcsMaxLutValues[1],self._tcsMaxLut[1].GetValue())
		self._tcsMaxLut[1].SetValue(str(self._tcsMaxLutValues[1]))
	
	
	def onTcMaxLut633( self, event ):
		self._tcsMaxLutValues[2] = self._changeValueIfFloat(\
		self._tcsMaxLutValues[2],self._tcsMaxLut[2].GetValue())
		self._tcsMaxLut[2].SetValue(str(self._tcsMaxLutValues[2]))
	
	
	def onTcMaxLutXXX( self, event ):
		self._tcsMaxLutValues[3] = self._changeValueIfFloat(\
		self._tcsMaxLutValues[3],self._tcsMaxLut[3].GetValue())
		self._tcsMaxLut[3].SetValue(str(self._tcsMaxLutValues[3]))
	
	
	
	
	
	
	def onTcAxiconPeriod( self, event ):
		self._tcsHoloCfgValues[0][0] = self._changeValueIfFloat(\
		self._tcsHoloCfgValues[0][0],self._tcsHoloCfg[0][0].GetValue())
		self._tcsHoloCfg[0][0].SetValue(str(self._tcsHoloCfgValues[0][0]))
	
	
	def onSlAxiconPeriod( self, event ):
		event.Skip()
	
	def onTcSphericalLens( self, event ):
		#Radius
		self._tcsHoloCfgValues[1][0] = self._changeValueIfFloat(\
		self._tcsHoloCfgValues[1][0],self._tcsHoloCfg[1][0].GetValue())
		self._tcsHoloCfg[1][0].SetValue(str(self._tcsHoloCfgValues[1][0]))
	
		#RMax
		self._tcsHoloCfgValues[1][1] = self._changeValueIfFloat(\
		self._tcsHoloCfgValues[1][1],self._tcsHoloCfg[1][1].GetValue())
		self._tcsHoloCfg[1][1].SetValue(str(self._tcsHoloCfgValues[1][1]))
	
	
	
	def onSlSphericaLensRadius( self, event ):
		event.Skip()
	
	def onTcRingMask( self, event ):
		#Rin
		self._tcsRingMaskValues[0] = self._changeValueIfFloat(\
		self._tcsRingMaskValues[0],self._tcsRingMask[0].GetValue())
		self._tcsRingMask[0].SetValue(str(self._tcsRingMaskValues[0]))
		
		#Rout
		self._tcsRingMaskValues[1] = self._changeValueIfFloat(\
		self._tcsRingMaskValues[1],self._tcsRingMask[1].GetValue())
		self._tcsRingMask[1].SetValue(str(self._tcsRingMaskValues[1]))
	
	def onTcRandCircMask( self, event ):
		#Rin
		self._tcsRndCircMaskValues[0] = self._changeValueIfFloat(\
		self._tcsRndCircMaskValues[0],self._tcsRndCircMask[0].GetValue())
		self._tcsRndCircMask[0].SetValue(str(self._tcsRndCircMaskValues[0]))
		
		#Rout
		self._tcsRndCircMaskValues[1] = self._changeValueIfFloat(\
		self._tcsRndCircMaskValues[1],self._tcsRndCircMask[1].GetValue())
		self._tcsRndCircMask[1].SetValue(str(self._tcsRndCircMaskValues[1]))
		
		#lp
		self._tcsRndCircMaskValues[2] = self._changeValueIfFloat(\
		self._tcsRndCircMaskValues[2],self._tcsRndCircMask[2].GetValue())
		self._tcsRndCircMask[2].SetValue(str(self._tcsRndCircMaskValues[2]))
		
	def onSlRingmaskInnerRadius( self, event ):
		event.Skip()
	
	
	
	def onSlRingmaskOuterRadius( self, event ):
		event.Skip()
	
	def onBtGenerateHologram( self, event ):
		self._hologram.compTiltCoordSys(91.5)
		indxWaveLength = self.rb_wavelength.GetSelection()
		self._hologram.compGrating(\
					self._tcsGratingValues[indxWaveLength][0],\
					self._tcsGratingValues[indxWaveLength][1])
		self._hologram.maxLut = self._tcsMaxLutValues[indxWaveLength]
		
		if self.rb_hologramType.GetSelection() == 1:	#SphericalLens
			self._hologram.genSphericalLens(\
					self._tcsHoloCfgValues[1][0],self._tcsHoloCfgValues[1][1])
		else:	#axicon
			self._hologram.genAxicon(\
					self._tcsHoloCfgValues[0][0])
		
		if self.rb_MaskType.GetSelection() == 0:	
			self._hologram.compCircMask(self._tcsRingMaskValues[0],self._tcsRingMaskValues[1])
			self._hologram.genHologramWMask(self._hologram.mask,self._hologram.grating)
			
		elif self.rb_MaskType.GetSelection() == 1:
			self._hologram.compRndCircMask(self._tcsRndCircMaskValues[0],self._tcsRndCircMaskValues[1],\
										self._tcsRndCircMaskValues[2])
			self._hologram.genHologramWMask(self._hologram.maskRnd,self._hologram.grating)
			
	def onCbLiveGeneration( self, event ):
		event.Skip()
	
	def onBtAddHologramToList( self, event ):
		event.Skip()
	
	def update(self,*args):
		"""dummy function, that provides no functionality besides being there for compatibilty issues with
		other GUI-Window. In the Control-Elements of this GUI is nothing, that has to be up to date..."""
		return