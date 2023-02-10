#***** Devices.py *****

"""This file contains classes for hardware devices that are not
positioners or cameras."""

from MicroscopyPython import NIDAQmx
import numpy as N

class LaserUnit:
	def __init__(self, settings):
		"""Constructor.
		
		@param settings: Settings class in Settings.py.
		"""
		
		# for compatibility
		self.settings = settings 
		self.settings.numberOfLines= len(settings.lines)
		
		
		# setup digital switch output
		self.chAOTFSwitches = NIDAQmx.NIDAQmxDigitalOutputTask( \
			'AOTF-Switch', settings.device, settings.port, \
			settings.lines)
		
		# setup analog modulation output
		self.chAOTFModulation = \
			NIDAQmx.NIDAQmxImmediateSingleOutputTask( \
			'AOTF-Modulation', settings.device, \
			[settings.channel], N.array([[-10,10]]))

		# needed for continous mode only
		#~ self.chAOTFSwitches.setTiming(self.sampleRate, \
			#~ settings.numberOfSamples, 'ao/SampleClock', False)
		#~ self.switchData = N.zeros((self.numberOfLines, \
			#~ settings.numberOfSamples), dtype = N.uint8)
		
		self.switch = N.zeros((settings.numberOfLines, 1), \
				dtype=N.uint8)
		self.chAOTFSwitches.setData(self.switch)
				
		#~ self.AOTFPower = N.array(((0, ),), dtype = float)
		#~ self.chAOTFModulation.setData(self.AOTFPower)
		self.setAOTFModulation(0)
		
		self.opened = False
		
	def getStateOnOFF(self):
		return self.switch.copy()
	
	
	def open(self):
		"""an open Function pro forma!,
			some initialization could be added here!"""
		self.opened = True
	
	def close(self):
		"""an close Function pro forma!,
			some deinitialization could be added here!"""
		self.opened = False
		
	def setAOTFModulation(self, power,color = 0):
		""" Sets AOTF-Modulation power
    
	    @param power: power [0,10] in Volts
	    @type float
	    @param color: Color parameter: 'red', 'green', 'blue',
	        or look in setting.channelNames for available colors
	        
	        this parameter has with this control no effect...
	    @type string
		"""
		self.AOTFPower = N.array(((power, ),), dtype = float)
		self.chAOTFModulation.setData(self.AOTFPower)
		
	def switchAllOff(self):
		"""function to switch the laserPower off, should be executed during closing.
			Same function exists in AOTFncCtrl which controls the AOTF via rs232"""
		self.setAOTFModulation(0)
			
	def switchOnColor(self, color, on = True):
		""" Switches the AOTF-Transmission for a single 
		laser given by 'color'. Other colors are unaffected.  
		
		@param color: Color parameter: 'red', 'green', 'blue',
			or look in setting.channelNames for available colors
		@type string
		"""
		
		line = self.settings.lineNames[color]
		
		self.switch[line,0] = 0
		
		if on:
			self.switch[line,0] = 1

		self.chAOTFSwitches.setData(self.switch)
	
	def setSingleColor(self, color):
		""" Switches the AOTF-Transmission for a single
		color ON and the others to OFF
		
		@param color: Color parameter: 'red', 'green', 'blue',
			or look in setting.channelNames for available colors
		@type string	   
		"""
		
		line = self.settings.lineNames[color]
		
		self.switch = N.zeros((self.settings.numberOfLines, 1), \
				dtype=N.uint8)
		self.switch[line, 0] += 1
		
		#~ Only needed for continous Mode
		#~ data = N.zeros((self.numberOfLines), self.numberOfSamples, dtype = N.uint8)
		#~ data[line] += 1
		#~ self.switchData = data
		
		self.chAOTFSwitches.setData(self.switch)
	
	def getSingleColor(self,color):
		""" Returns True or False if the color of a single color is
		 ON or OFF
		
		@param color: Color parameter: 'red', 'green', 'blue',
			or look in setting.channelNames for available colors
		@type color: string	   
		"""
		line = self.settings.lineNames[color]
		if self.switch[line, 0]:
			return True
		else:
			return False
	
	def getSingleColorPower(self,color):
		""" Returns the set Power of a single Laser with a specific
		color. If Laser is not active returns the power 0.0, 
		
		@param color: Color parameter: 'red', 'green', 'blue',
			or look in setting.channelNames for available colors
		@type color: string	   
		"""
		line = self.settings.lineNames[color]
		if self.switch[line, 0]:	
			return self.AOTFPower[0][0]
		else:
			return 0.0
		
		
	def switchOff(self):
		"""function to switch the laserPower off, should be executed during closing.
			Same function exists in AOTFncCtrl which controls the AOTF via rs232"""
		self.AOTFPower = N.array(((0, ),), dtype = float)
		self.chAOTFModulation.setData(self.AOTFPower)
			
	def setColor(self, color, power=False):
		""" Switches the AOTF-Transmission for a single
		color ON and the others to OFF, if a power is given,
		if is also changed
		
		Parameters
		----------
		color:	string
				Color parameter: 'red', 'green', 'blue',
				or look in setting.channelNames for available colors
		power:	integer
				power of laser through-put, if not given, it's not changed	
			   
		"""
		
		line = self.settings.lineNames[color]
		
		self.switch = N.zeros((self.settings.numberOfLines, 1), \
				dtype=N.uint8)
		self.switch[line, 0] += 1
		if power != False:
			self.AOTFPower=N.array([[power]])
			
		
		#~ Only needed for continous Mode
		#~ data = N.zeros((self.numberOfLines), self.numberOfSamples, dtype = N.uint8)
		#~ data[line] += 1
		#~ self.switchData = data
		
		self.chAOTFSwitches.setData(self.switch)
		self.chAOTFModulation.setData(self.AOTFPower)
	
	def getColor(self):
		""" Returns the color and the power of the color used
		as a tuple (string, array)
			   
		"""
		colors=["blue","green","red"]
		color = colors[self.switch.argmax()]
		power = self.AOTFPower[0,0]
		if self.switch.max() == 0:
			color = "none"
		return (color, power) 