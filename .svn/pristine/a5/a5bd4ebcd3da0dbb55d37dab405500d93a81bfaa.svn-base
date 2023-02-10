from MicroscopyPython.FormBuilder._MiserbLaserControl import _MiserbLaserControlWindow
from MicroscopyPython import DataStructures
import wx
import numpy as N
##########for closer precision the slider goes from 0 to 10000
##########100% corresponds to 10000

class MiserbLaserControl(_MiserbLaserControlWindow):
	def __init__(self,laserUnit,pos,title = 'Laser Control'):
		_MiserbLaserControlWindow.__init__(self,None)
		
		if (type(pos)==type(())) and len(pos) == 2:
			self.Move(pos)
		
		self.SetTitle(title)
		
		self.laserUnit				= laserUnit
		self._sliderMax = 10000.0
		self._numberOfLaser  		= self.laserUnit.settings.numberOfLaser
		self._laserColors			= self.laserUnit.settings.lineNames.keys()
		self._laserColors.sort() # Adaptation necessary to achieve good control - Name matching after renaming laserlines
		
		#self._minPower		= self.laserUnit.settings.minPower
		#self._minPower		= self.laserUnit.settings.maxPowerVoltage
		self._multiLaserOperation	= self.laserUnit.settings.multiLaserOperation

		#self._laserPower		= N.array([0,0,0],dtype=N.float)
		self._laserPower		= N.zeros(self._numberOfLaser,dtype=N.float)
		self._laserPowerScale	= (N.array(self.laserUnit.settings.maxPower) \
									- N.array(self.laserUnit.settings.minPower))/float(self._sliderMax)
									
		#self._laserPowerOffset	= N.array(self.laserUnit.settings.minPower)*self._laserPowerScale.transpose()
		self._laserPowerOffset	= self.laserUnit.settings.minPower
		
		try:
			self.stateOnOff 			= self.laserUnit.getStateOnOFF()
		except:
			self.stateOnOff 			= N.zeros((self._numberOfLaser,1))
		self._setLaserControl()
		self._initLaserControl()
		###TODO: reduce the redundant functionality of the 
		###		 _initLaserControl-function
		###		 with the functionality of the update function
		self.update()
		self.Show()
			
	def _changeValueIfFloat(self,oldValue,newValue):
		"""returns new Value as Float, if Possible"""
		try:
			return float(newValue)
		except:
			return oldValue
		
	def _makeLaserOpenCloseFunc(self, laserIndex,checkBox):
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
		"""setting of the LaserOnOff-CheckBox, the Power-Slider and the Power-
			TextControl
		"""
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
		"""initializing of the LaserOnOff-CheckBox, the Power-Slider and the Power-
			TextControl. The Start-Value of the Elements are set, as well as 
			functions are bind to events like clicking on them, or entering 
			text in the TextControls
		"""
		if not self._checkIfLaserUnitConnected():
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
	def _checkIfLaserUnitConnected(self):
		if (not self.laserUnit.settings.controlType == 'nidaq') and (not self.laserUnit.opened):
			return False
		else:
			return True
		
		
		
	def getLaserPower(self):
		return self._laserPower
	
	def update(self,*args):
		"""updates the GUI-Control-Units like slider, TextControl and CheckBox
			with the actual settings of the laserUnit"""
		if not self._checkIfLaserUnitConnected():
			return
		
		
		
		for lr in range(self._numberOfLaser):
			""" update information about the laser Settings"""
			color = self._laserColors[lr]
			self.stateOnOff[lr]		= self.laserUnit.getSingleColor(color)
			if self.stateOnOff[lr]:
				self._laserPower[lr]= self.laserUnit.getSingleColorPower(color)
			
			"""update the settings of the laser GUI-Control-Units"""
			######checkBox for ON/OFF
			if self.stateOnOff[lr]:
				self.cb_Laser[lr].SetValue(wx.CHK_CHECKED)
			else:
				self.cb_Laser[lr].SetValue(wx.CHK_UNCHECKED)
			
			######slider for laserPower
			
			
			self.sl_Laser[lr].SetValue(int( \
				(self._laserPower[lr] - self._laserPowerOffset[lr])/\
							self._laserPowerScale[lr] - 0.5))
			
			
			#######textControl
			
			self.tc_Laser[lr].SetValue(str(self._laserPower[lr]))
			
		