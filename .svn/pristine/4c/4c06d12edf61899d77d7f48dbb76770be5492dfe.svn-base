#***** Devices.py *****

"""This file contains classes for hardware devices that are not
positioners or cameras."""

# python libraries:
import numpy as N
import serial

# MicPy imports:
import DataIO
from Utilities import log
from sys import stdout

class Laser:
	def __init__(self, dll, settings):
		"""Constructor.

		@param dll: The NIDAQ library to use; use L{DataIO.nidaqDLL} to
		open it.
		@type dll: ctypes dll object
		
		@param settings: Object with the following members:
		
		outputDevice: The NIDAQ device to use for voltage output.
		nonnegative Integer
		
		outputChannel: The channel of the NIDAQ device to
		use for voltage output. nonnegative Integer
		
		calibration: The power in the focus per volt at the
		reference diode. Float
		
		maxPower: The maximum power the laser can create
		in the focus, in Watts. Float"""
		
		self.controlWindow = None
		
		self.calibration = settings.calibration
		self.maxPower = settings.maxPower
		self.voltageOffset = settings.voltageOffset
		
		range = [0, self.maxPower / self.calibration]
		range.sort()
		self.output=DataIO.NIDAQmxImmediateSingleOutputTask(dll, \
			"powerTask", settings.outputDevice, \
			[settings.outputChannel], [range])
		
		self.setState('off')
		self.setPower(0)	

	def setState(self, state, updateGUI = True):
		"""Swiches the Laser on or off
		
		off --> sets the laser.outputVoltage to 0 but keeps the value of
		laser.Power
		on --> Laser is on
		
		@param state: 'on' or 'off'
		@type state: string"""
		
		self.state=state
		if state == "off":
			self.outputVoltage=0
			self.output.setData(N.ones((1,1))*self.outputVoltage)
		elif state == "on":
			self.setPower(self.power, updateGUI)
		else:
			raise NotImplementedError
		
		if updateGUI and self.controlWindow:
			self.controlWindow.updateState()
	
		
	def setPower(self, power, updateGUI = True):
		"""Set the output power of the laser.

		This method uses a L{DataIO.NIDAQmxImmediateSingleOutputTask} to
		output a voltage (laser.outputVoltage) that corresponds to the
		given power.

		@param power: The power in Watts
		@type power: Float"""
		
		self.power=N.clip(power, 0, self.maxPower)
		if self.state == "on":
			self.outputVoltage = power / self.calibration + self.voltageOffset
			self.output.setData(N.ones((1,1))*self.outputVoltage)
		
		if self.controlWindow and updateGUI:
			self.controlWindow.updatePower()

class LaserUnit:
	def __init__(self, dll, settings):
		"""Constructor.
		
		@param dll: NIDAQmx dll, generate with M.nidaqDLL()
		"""
		
		# for compatibility
		self.settings = settings 
		self.settings.numberOfLines= len(settings.lines)
		
		
		# setup digital switch output
		self.chAOTFSwitches = DataIO.NIDAQmxDigitalOutputTask(dll, \
			'AOTF-Switch', settings.device, settings.port, \
			settings.lines)
		
		# setup analog modulation output
		self.chAOTFModulation = \
			DataIO.NIDAQmxImmediateSingleOutputTask(dll, \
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
	
class AOTFncCtrl:
		"""A small and easy class for controlling the motion 
		of a motor attached to the Faulhaber motioncontroller."""
		def __init__(self, dll = 0, settings = 0 \
			, scopeWindow = None):
				""" @param dll: can be 0 or anything...
				@param settings: settings of the motionController
				@param scopeWindow: scopeWindow is not used"""
				self.settings 			= settings
				self.position 			= N.array([0,0],dtype=N.float)
				self.numberOfAxes		   	= self.settings.nAxes
				self.port 			= self.settings.port
				self.coordinateRanges		= self.settings.coordinateRanges
				self.coordinateToChannelMapping	= self.settings.coordinateToChannelMapping
				self.controlWindow		= False
				self.loggingPositions		= False
				self.opened 			= False
				self.lines = []
				return
		
						
		def setAOTFModulation(self, power,color = 0):
			""" Sets AOTF-Modulation power
			
			@param power: power [0,10] in Volts
			@type float
			@param color: Color parameter: 'red', 'green', 'blue',
			or look in setting.channelNames for available colors
			
			this parameter has with this control no effect...
			@type string
			
			returns power
			"""
			if color:
				line = self.settings.lineNames[color]
			else:
				return 0.0
			self.chPowerDBLine(line, power)
			#index of lines in the aotf starts with 1,
			#but in the list with 0
			try:
				return self.lines[line-1].po
			except:
				return 0.0
		def switchAllOff(self):
			"""switches all available lines to the off state"""
			
			for li in self.lines:
				self.chStateOnOff(int(li.number),0)
					
		def switchOnColor(self, color, on = True):
			""" Switches the AOTF-Transmission for a single 
			laser given by 'color'. Other colors are unaffected.  
			
			@param color: Color parameter: 'red', 'green', 'blue',
				or look in setting.channelNames for available colors
			@type string
			"""
			
			line = self.settings.lineNames[color]
			if on:
				state = 1
			else:
				state = 0
			self.chStateOnOff(line,On = state)
			
			try:
				return self.getStateOnOFF()
			except:
				return 0
			
		def setSingleColor(self, color):
			""" Switches the AOTF-Transmission for a single
			color ON and the others to OFF
			
			@param color: Color parameter: 'red', 'green', 'blue',
				or look in setting.channelNames for available colors
			@type string
			"""
			line = self.settings.lineNames[color]
			
			#switch all other lines off!
			for li in self.lines:
				if li.number != line:
					self.chStateOnOff(li.number,On = 0)
			self.chStateOnOff(line,On = 1)
			
			try:
				return self.lines[line-1].OnOff
			except:
				return 0
		
		def getSingleColor(self,color):
			""" Returns True or False if the color of a single color is
			 ON or OFF
			
			@param color: Color parameter: 'red', 'green', 'blue',
				or look in setting.channelNames for available colors
			@type color: string	   
			"""
			line = self.settings.lineNames[color]
			
			state = 0
			for li in self.lines:
				if li.number == line:
					state = li.OnOff
					
			if state:
				return True
			else:
				return False
			
		def getSingleColorPower(self,color):
			""" Returns the set Power of a single Laser with a specific
			color 
			@param color: Color parameter: 'red', 'green', 'blue',
				or look in setting.channelNames for available colors
			@type color: string	   
			"""
			line = self.settings.lineNames[color]
			
			power = 0.0
			for li in self.lines:
				if li.number == line:
					power = li.po
					
			return power
					
			
		
		def getStateOnOFF(self):
			"""returns an array which the State of the lines
			selected in settings"""
			if not self.opened:
				return N.zeros((self.settings.numberOfLines, 1), \
							dtype=N.uint8)
			switch = []
			for li in self.lines:#
				if self.lines.numbers.count(li.number):
					switch.append([li.OnOff])
			return N.array(switch).copy()	
	
		def OpenPort(self, port):
				try:
					self.ser = serial.Serial(port = port)
					self.ser.timeout = .2
					self.opened = True
					return 1
				except:
					self.opened = False
					return 0
				
		def ClosePort(self):
				if not self.opened:
					return 
				self.ser.close()
				self.opened = False
		def changeTimeout(self,timeout = 2):
			"""change the time, for which the computer waits for an answer
			during that time the process is blocked!
			@param timeout: maximum duration for reading, 
			@param timeout: float, seconds"""
			self.ser.timeout = timeout	
				
		#for other control and conversation with the motioncontroller 
		def querry(self, order):
				"""send an order to the device ang print an formatted answer
				@type order: string"""
				ret = self._querry(order)
				stdout.writelines(ret)
				
		def _querry(self, order):
			"""send a order to the device and get a raw answer as string
			function dedicated for class-internal use
			@type order: string"""
			if not self.opened:
					return 
			self.ser.write(str(order))
			self.ser.write("\n\r")
			self.input = self._readSize().replace("\x00","")
			return self.input
		
		############# needed for integration in the micpy gui:
		
		def _readSize(self, size = 1000):
			""" read a string from rs232port of defined size
				longer answers are not read"""
			if not self.opened:
				return 
			return self.ser.read(size = 1000)

		def _readAll(self):
			"""read all that can be read in the self.timeout time!
				if there is nothing to read, it waits till there is something
				or the timeout time is over"""
			if not self.opened:
					return 
			lString = int(self.ser.inWaiting())
			return self.ser.read(size = lString)
		
		def _getLineStringWithValue(self,line,valueStr,value):
			"""internal function to assist creating message strings to the device"""
			return "l" + str(line) + str(valueStr) + str(value)
		
		def _searchEntryBeginningWithStringinList(self,list,string):
			outList = []	 
			for i in range(len(list)):
				if list[i].startswith(string):
					outList.append(list[i])
			return outList
		
		def _sortSetDBAnswer(self,set):
			"""sorts and analyzes the string-answer of the AOTF and stores it's
			information about the different lines and it's
			settings as Power and frequency in self.lines"""
			if (set.count('l') and set.count('F') and set.count('S')\
				and set.count('P')):
					
				set = (set.rsplit("\rl"))[1]
				number_rest = set[::].rsplit("F")
				self.number_rest = number_rest
				freq_rest = (number_rest[1]).rsplit("P")
				self.freq_rest = freq_rest
				freq = freq_rest[0]
				power_ONOFF = freq_rest[1].rsplit("S")
				self.power_ONOFF = power_ONOFF
				number = int(number_rest[0])
				power = power_ONOFF[0]
				ONOFF = int(power_ONOFF[1])
				for li in self.lines:
					if li.number == number:
						li.frq		  = float(freq)
						li.po		   = float(power)
						li.OnOff = ONOFF
						if ONOFF:
							OnOffString = "ON"
						else:
							OnOffString = "OFF"
						if self.status:	
							self.status[self.lines.index(li)] = \
								"l" + str(number) + " F=" + "%007.3f" % float(freq)\
								+ " P=" + "%003.1f" % float(power) + " " + OnOffString
						return

		def open(self,updateGUI = False):
				"""open the device with the port defined in settings,
				reads status to self.status"""
				if self.OpenPort(self.port):
					self.getStatus()
					self._querry("i0")		#switch to internal mode
					
				
				
		def close(self,updateGUI = False):
			
				self.switchAllOff()
				self.ClosePort()
				
		
		
		def getStatus(self):
			""" function to get status of all lines,
			stored in self.status, 
				attention: function takes 98ms time"""
			if not self.opened:
					return 
			self.ser.write(str("s"))
			string = self._readSize(size = 1000)
			self.string = string
			self.status	   = []
			self.lines		  = []
			settings = self._searchEntryBeginningWithStringinList(\
				((string.replace("\x00","")).splitlines()),"l")
			for set in settings:
				if (set.count('=') and set.count('F') and set.count('P')):
						self.status.append(set)
						#set = set.replace("\x00","")
						number_rest = set [1::].rsplit(" F=")
						self.number_rest = number_rest
						freq_rest = (number_rest[1]).rsplit(" P=")
						self.freq_rest = freq_rest
						freq = freq_rest[0]
						power_ONOFF = freq_rest[1].rsplit(" ")
						self.power_ONOFF = power_ONOFF
						number = number_rest[0]
						power = power_ONOFF[0]
						ONOFF = power_ONOFF[1]
						li = self.settings.line()
						li.number	   = int(number)
						li.frq		  = float(freq)
						li.po		   = float(power)
						if ONOFF == "OFF":
							li.OnOff = 0
						else:
							li.OnOff = 1
						self.lines.append(li)
						
		def chPowerDBLine(self,line,powerDB):
			""" set power in dBm of AOTF on a decent line
			 """
			if not self.opened:
					return 
			powerDBValue = "%005.2f" % float(powerDB)
			outString = self._getLineStringWithValue(line,"D",powerDBValue)
			self._output = outString
			#self.ser.write(outString)
			ret = self._querry(outString)
			self._sortSetDBAnswer(ret)
			
		def chPowerPropLine(self,line,powerProp):
			""" set power in percent of AOTF on a decent line """
			powerPropValue = "%004d" % int(1024*(powerProp/100.0))
			
			
				
			outString = self._getLineStringWithValue(line,"P",powerPropValue)
			
			#self.ser.write(outString)
			#self._output = outString
			ret = self._querry(outString)
			self._sortSetDBAnswer(ret)
			
		def chStateOnOff(self,line,On = False):
			if On:
				State = 1
			else:
				State = 0
			
			outString = self._getLineStringWithValue(line,"O",State)
			ret = self._querry(outString)
			self._sortSetDBAnswer(ret)


	
class HygrosensTemperatureSensor:
	"""Temperature sensor: Hygrosens TSic306 (only first Channel)
	 or Hygrosens TLOG4-USB (four Channels)
	measurement Range: -50C ...... 150C
	in 200/2048=0.09765K  ( ~=0.1K) steps
	accuracy: 0.3 """
	def __init__(self, portNumber):
		"""Constructor.
		
		@param portNumber: The number of the serial port to use.
		@type portNumber: Integer"""
		
		self.port = serial.Serial(port = None)
		self.port.setPort(portNumber)
	
	def __del__(self):
		"""Destructor.
		
		Calls self.close()."""
		
		self.close()
		
	def open(self):
		self.port.open()

	def close(self):
		self.port.close()

	def getData(self):
		"""Read raw data from sensor.
		
		@return: The raw data the sensor gives.
		@rtype: String"""
		self.port.write('a')
		return self.port.readline(size=None, eol='\r')

	def getTemperature(self):
		"""Read out the temperature in celcius.
		
		This method uses getData() to read out the sensors and transforms
		the raw data to meaningful values.
		
		@return: The temperature of the four Channels in Celcius.
		@rtype: Floatarray"""
		data = self.getData()
		#values = [int(d, 16) for d in data.split(';')[1:-2]]
		#temperature = N.round((200.0/2048)*N.array(values) - 50, 2)
		temperature = [round((200.0/2048)*int(d, 16)-50, 2) \
			for d in data.split(';')[1:-2]]
		return temperature

class FilterWheel:
	"""TTI filter wheel with serial communication."""
	def __init__(self, portNumber):
		"""Constructor.
		
		@param portNumber: The number of the serial port to use.
		@type portNumber: Integer"""
		
		self.port = serial.Serial(port = None)
		self.port.setPort(portNumber)
		
	def open(self):
		try:
			self.port.open()
		except serial.SerialException:
			log('Could not open Filter wheel')

	def close(self):
		self.port.close()
		
	def reset(self):
		self.port.write('F:RESETWHL\r')
	
	def setPosition(self, position):
		if position in range(8):
			self.port.write('F:GOTOPOS' + str(position) + '\r')

class HeatingElement:
	def __init__(self, dll, settings):
		"""Constructor.

		@param dll: The NIDAQ library to use; use L{DataIO.nidaqDLL} to
		open it.
		@type dll: ctypes dll object
		
		@param settings: Object with the following members:
		
		outputDevice: The NIDAQ device to use for voltage output.
		nonnegative Integer
		
		outputChannel: The channel of the NIDAQ device to
		use for voltage output. nonnegative Integer
		
		inputChannel: The channel of the NIDAQ device to
		use for reading out the voltage which corresponds to a Temperature. 
		nonnegative Integer
		
		calibration: The Temperature per volt fot the setpoint of 
		the temperature Controller, Float
		
		maxTemperature: The maximum temperature the heating unit can
		produce , in Deg. C. Float"""
		
		self.settings = settings
	#	self.controlWindow = None
		self.maxTemperature = settings.maxTemperature
		self.calibration = settings.calibration
		maxData = self.maxTemperature / self.calibration
		
		self.output=DataIO.NIDAQmxImmediateSingleOutputTask(dll, \
			"TempTask", settings.outputDevice, \
		 	[settings.outputChannel], [[0, maxData]])
		
		#self.setTemperature(20.0)	

		
	def setTemperature(self, temperature):#, updateGUI = True):
		"""Set the Setpoint of the Temperature Controller.

		This method uses a L{DataIO.NIDAQmxImmediateSingleOutputTask} to
		output a voltage (TemperatureController.outputVoltage) that corresponds to the
		given Temperature.

		@param Temperature: The Temperature in Degree C
		@type Temperature: Float"""
		
		self.temperature = N.clip(temperature, 0.0, self.maxTemperature)
		self.outputVoltage = temperature / self.calibration
		self.output.setData(N.ones((1,1))*self.outputVoltage) 
		
#		if self.controlWindow and updateGUI:
#			self.controlWindow.updateTemperature()
	
	def getTemperature(self):
		"""Read out the temperature in celcius.
		
		This method uses the NidaQ.....() to read out the sensor and transforms
		the raw data to a meaningful value.
		
		@return: The temperature of HeatingElement.
		@rtype: Float"""
#		temperature = 
#		return temperature