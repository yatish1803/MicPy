#***** LaserCobolt.py *****

""" This file contains a class to control the Cobolt Lasers via RS232 Commands"""

import serial
import time
from MicroscopyPython.Core import info

import threading as thr

class Cobolt06MLD(object):
	"""
	A small class for controlling the cobolt lasers via RS232 Commands.
	Allows to:
	* switch the laser on/off
	* get and set the current power level
	* send arbitrary commands via the write() - command
		"""
		
	def __init__(self, settings = 0, logWindow = 0):
		
		self.logWindow = logWindow
		
		self.port = settings.port
		self.baud = settings.baud
		self.minPower = settings.minPower
		self.maxPower = settings.maxPower
		self.waveLength = settings.waveLength
		self.channels = settings.channels
		self.ser 		= 0 # serial object
		self.serOpen 	= False # set to True after open() 
		
		self.state 		= 0 #laser on/off? 0=off, 1=on
		self.powerSet	= 0 # power set by 'p' command
		self.power 		= 0 # actual output power
		self.coordinateToChannelMapping = settings.coordinateToChannelMapping
		#For later use if needed...
		#self.current 	= 0 # drive current. the variable is only set if explicitly called for by 'i?'
		#self.fault 		= 0 # fault indicator (see manual, p. 12). variable is only set if explicitly called for by 'f?'
		
		self.timeout 	= 1.5 # timeout to wait for an answer from the laser (s)
		
#		self.powerReachedEvent = thr.Event()
		self.emisssionReached = False
		
		#controlWindow and GUI handling
		self.controlWindow = None
		self.updateGUI = True
		
		
	def __del__(self):
		"""destructor"""
		self.close()
		
		
	def open(self,setPower=True):
		"""
		Initialize the serial port, turn the laser off and check the actual and set laser power
		"""
		
		if not self.serOpen: 
			self.ser = serial.Serial(port=self.port, baudrate=self.baud, writeTimeout=self.timeout)
			self.serOpen = self.ser.isOpen()
#			if setPower:
#				self.setLaserOffWaitForPower()
#				self.setLaserPower(0.025)
#				self.powerSet = self.getLaserPowerSet()
#				self.getLaserPower()
			
		self.updateControlWindow('Laser')
		
	def close(self):
		"""
		Switch off the laser and close the serial port.
		"""
		if self.serOpen:
			self.setLaserOffWaitForPower()
			
			self.ser.close()
			self.serOpen = self.ser.isOpen()
			self.printToLog('Cobolt: Serial Port closed')
		self.updateControlWindow('Laser')
		
	def setLaserOnWaitForPower(self):
		"""
		Turn laser on, throw exception when problem arises,
		else store new laser sate in self.state
		Does NOT wait for the laser emission to be on (faster)
		  and therefore does NOT store the correct actual power level in self.power
		
		It will take a while until the laser has been switched on.
		Take this into account when timing is critical!
		"""

			
		ret = self.writeAndReadAnswer('l1')
		
		if ret:
			if ret == 'OK':
				self.printToLog('Cobolt: Turned On')
				self.state = 1
			else:
				self.printToLog('Cobolt: Did not return OK on Turning ON')
#		if ret:
#			if ret != 'OK':
#				raise EnvironmentError, 'Problem with turning on laser.'
#			else:
#				self.state = 1
#				# self.getLaserPower() #makes no sense here because the laser power returned is 0.0 as long as the laser is off...
#		else:
#			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
		self.setLaserPower(0.002)
		

#	def setLaserOnWaitForPower(self, timeout = 15):
#		self.laserOnThread = thr.Thread(target=self._setLaserOnWaitForPower,\
#								args=[timeout])
#		self.laserOnThread.start()

		
		
#	def setLaserOnWaitForPower(self, timeout = 80):
#		"""
#		Turn laser on, throw exception when problem arises,
#		else store new laser sate in self.state
#		Waits until the laser is fully on and the desired power level has been reached in an external thread
#		Writes the actual power level to self.power
#		
#				
#		It will take a while until the laser has been switched on (8.75sec measured at LabB4, Cobolt Calypso 20mWco)
#		Take this into account when timing is critical!
#		
#		@param timeout: time to wait for laser to be fully on before returning an error message (default: 10s)
#		@type timeout: float 
#		"""
#		
#		self.setLaserOnWaitForPowerThread = setLaserOnWaitForPowerThread(self, timeout)
#		self.setLaserOnWaitForPowerThread.start()
		
		
	
	
	def setLaserOff(self):
		"""
		Turn laser off, throw exception when problem arises,
		else store new laser sate in self.state
		Does not wait for the laser emission to be off (faster)
		  and therefore does NOT store the correct actual power level in self.power
		"""		
		ret = self.writeAndReadAnswer('ci')
		if ret:
			if ret != 'OK':
				raise EnvironmentError, 'Problem with turning off laser.'
			
		ret = self.writeAndReadAnswer('slc 10')
		if ret:
			if ret != 'OK':
				raise EnvironmentError, 'Problem with turning off laser.'
			else:
				self.state = 0
				# self.getLaserPower() #makes no sense because it will take a little while until the final power of 0.0 is reached
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
		
	def setLaserOffWaitForPower(self, timeout = 15):
		"""
		Turn laser off, throw exception when problem arises,
		else store new laser sate in self.state
		Waits until the laser is fully off and the actual power level dropped to 0.0
		Writes the actual power level to self.power
		
		@param timeout: time to wait for laser to be fully off before returning an error message (default: 10s)
		@type timeout: float 
		"""		
		ret = self.writeAndReadAnswer('ci')
		if ret:
			if ret != 'OK':
				raise EnvironmentError, 'Problem with turning off laser.'
			else:
				self.state = 0
				
		ret = self.writeAndReadAnswer('slc 10')
		
		if ret:
			self.printToLog('Cobolt: with low current now')

#				if emission_reached:
#					self.state = 0
#				else:
#					raise EnvironmentError, 'Laser Power not reached within: ' + str(timeout) + 's'
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
			
	def getLaserOnOffState(self):
		"""
		Get laser on/off state and store it in self.state
		
		Returns:	0 = off
					1 = on
			Else an exception is raised
		"""
		if not self.serOpen:
			return 0
		
		ret = self.writeAndReadAnswer('l?')
		if ret:
			if ret != '0' and ret != '1':
				raise EnvironmentError, 'Problem with getting laser on/off state.'
			else:
				self.state = int(ret)
				return self.state
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
		
	def setLaserPower(self, powerSet, timeout=1):
		"""
		Set Laser power and wait until it is reached
		
		@param powerSet: power to be set in W
		@type powerSet: float  
		@param timeout: time to wait for laser power reached until raising an error message (default: 1s)
		@type timeout: float 
		"""
		
		if powerSet < self.minPower or powerSet > self.maxPower:
			raise ValueError, 'Laser power to be set is out of range -> abort operation.'
		
		ret = self.writeAndReadAnswer('cp')
		if ret:
			if ret != 'OK':
				raise EnvironmentError, 'Problem with turning off laser.'
			else:
				self.printToLog('Cobolt: In constant power mode')
				
		ret = self.writeAndReadAnswer('p ' + str(powerSet))
		
		self.power = self.writeAndReadAnswer('p?')
		self.printToLog('Cobolt: Power set as : '+str(self.power)+' W')
#		if ret:
#			if ret != 'OK':
#				raise EnvironmentError, 'Problem with setting laser power.'
#			else:
#				
#				if self.state: #is laser on? 
#					#wait until desired power level is or timeout is reached
#					self.waitForPowerReached(timeout)
#					
#					if self.emisssionReached:
#						self.powerSet = powerSet
#					else:
#						info('Laser Power not reached within: ' + str(timeout) + 's')
#				
#		else:
#			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
		
	#===========================================================================
#	def getLaserPowerSet(self):
#		"""
#		Get last laser power that should have been set, that is stored in the laser driver
#		"""
#		
#		if not self.serOpen:
#			return self.powerSet
#		
#		ret = self.writeAndReadAnswer('p?')
#		if ret:
#			self.powerSet =float(ret) 
#			return self.powerSet #if the returned value cannot be converted to float an exception is raised automatically
#		else:
#			raise EnvironmentError, 'No answer from Laser!'
	#	

	def getLaserPower(self):
		"""
		Get actual laser power and save it in self.power
		Attention: When the laser is off a value of 0.0 is returned!
		"""
		if not self.serOpen:
			return self.power
		
		ret = self.writeAndReadAnswer('pa?')
		if ret:
			self.power = float(ret) #if the returned value cannot be converted to float an exception is raised automatically
			self.updateControlWindow('Laser')
			return self.power
		else:
			raise EnvironmentError, 'No answer from Laser!'
	#===========================================================================
		
	def enableAnalogMod(self):
		"""
		Enter modulation mode and put laser under analog modulation
		"""
		ret = self.writeAndReadAnswer('em')
		if ret:
			if ret != 'OK':
				raise EnvironmentError, 'Problem in enabling modulation mode.'
			else:
				self.printToLog('Cobolt: In modulation mode')
				
		ret = self.writeAndReadAnswer('sames 1')
		
		if self.writeAndReadAnswer('games?')==1:
			self.printToLog('Cobolt: ready for analog modulation')
		else:
			self.printToLog('Cobolt: error with analog modulation')
		
	def disableAnalogMod(self):
		"""
		Exit modulation mode and put laser under constant power mode
		"""
		ret = self.writeAndReadAnswer('sames 0')
		if ret:
			if ret != 'OK':
				raise EnvironmentError, 'Problem in disabling analog modulation.'
			else:
				self.printToLog('Cobolt: Disabled analog modulation mode')
				
		ret = self.writeAndReadAnswer('cp')
		if ret:
			if ret != 'OK':
				raise EnvironmentError, 'Problem with entering constant power mode'
			else:
				self.printToLog('Cobolt: Exited modulation mode for constant power mode')
		
		
#	def waitForPowerReached(self, timeout):
#		"""
#		Function that waits until the desired power level or a timeout is reached
#		
#		@param timeout: max. time to wait for power reached (s)
#		@type timeout: float 
#		"""
#		
#		self.emisssionReached = False
#		startTime = time.time()
#		while (time.time()-startTime)<=self.timeout:
#			if self.checkPowerReached():
#				self.printToLog('Cobolt: Time passed for reaching laser power: ' + str(time.time()-startTime) + 's')
#				self.emisssionReached = True
#				self.powerReachedEvent.set()
#				break
#			else:
#				time.sleep(0.05)
		
#	def checkPowerReached(self):
#		"""
#		Check if the actual power corresponds to the power that should have been set
#		Returns true if yes, else false
#		"""
#		self.getLaserPowerSet()
#		self.getLaserPower()
#		tol = 0;
#		return self.power >= (1-tol)*self.powerSet and self.power <= (1+tol)*self.powerSet
		
		
	def writeAndReadAnswer(self, command):
		"""
		Write the command given by 'command' and reads the answer from the laser
		
		@param command: Command to be sent
		@type command: String  
		"""
		
		if self.serOpen:
			self.ser.write(command + '\r\n')	#add carriage return to command
			
			#wait until answer is ready - sometimes this takes a bit...
			startTime = time.time()
			while self.ser.inWaiting() == 0 and (time.time()-startTime)<=self.timeout:
				time.sleep(0.05)
			
			if self.ser.inWaiting() != 0:	#check if there is anything to be read
				ret = self.ser.readline()
				return ret[:-2]	#return, strip trailing \r\n
			else:
				return 0
		else:
			raise EnvironmentError, 'Serial port not open!'
		
		
	def readAnswer(self, command):
		"""
		Reads the next command in the input buffer of the laser
		"""
		
		if self.serOpen:		
			if self.ser.inWaiting() != 0:	#check if there is anything to be read
				ret = self.ser.readline()
				return ret[:-2]	#return 
			else:
				return 0
		
		else:
			raise EnvironmentError, 'Serial port not open!'
		
		
	def printToLog(self, *args):
		"""Prints a message."""
		message = ''
		timestamp = time.ctime()[11:19]
		message += timestamp
		message += ' '
		for item in args:
			message += str(item)
			message += ' '
		if self.logWindow:
			self.logWindow.log(message + '\n')
		else:
			print message
			
			
	
	def updateControlWindow(self, *args):
		"""Calls the update function of its GUI-controlWindow.
		
		@param *args: optional; specifies which part of the GUI to update
		@type *args: string -> list of strings"""
		if self.controlWindow and self.updateGUI and \
		  hasattr(self.controlWindow, 'update'):
			self.controlWindow.update(*args)
			
			
	
#class setLaserOnWaitForPowerThread(thr.Thread):
#	
#	def __init__(self, laser, timeout = 70):
#		thr.Thread.__init__(self)
#		self.laser = laser
#		self.timeout = timeout
#	
#	def run(self):
#		
#		ret = self.laser.writeAndReadAnswer('@cob1')
#		#ret = self.writeAndReadAnswer('l1')
#		if ret:
#			if ret != 'OK':
#				raise EnvironmentError, 'Problem with turning on laser.'
#			else:
#				#wait until emission or timeout is reached
#				#self.laser.waitForPowerReached(self.timeout)
#				
#				self.laser.emisssionReached = False
#				startTime = time.time()
#				while (time.time()-startTime)<=self.timeout:
#					if self.laser.checkPowerReached():
#						self.laser.printToLog('Cobolt: Time passed for reaching laser power: ' + str(time.time()-startTime) + 's')
#						self.laser.emisssionReached = True
#						self.laser.powerReachedEvent.set()
#						break
#					else:
#						time.sleep(0.05)
#				
#				if self.laser.emisssionReached:
#					self.laser.state = 1
#				else:
#					raise EnvironmentError, 'Laser Power not reached within: ' + str(self.timeout) + 's'
#		else:
#			raise EnvironmentError, 'No answer from Laser!'
#		
#		self.laser.updateControlWindow('Laser')
#		
#		
#		



##-- Dummy class for Cobolt laser --##

class CoboltRS232Dummy(object):
	"""
	A small dummy class for controlling the cobolt lasers.
	"""
		
	def __init__(self, settings = 0, logWindow = 0):
		
		self.logWindow = logWindow
		
		self.port = settings.port
		self.baud = settings.baud
		self.minPower = settings.minPower
		self.maxPower = settings.maxPower
		self.waveLength = settings.waveLength
		
		self.ser 		= 0 # serial object
		self.serOpen 	= False # set to True after open() 
		
		self.state 		= 0 #laser on/off? 0=off, 1=on
		self.powerSet	= 0 # power set by 'p' command
		self.power 		= 0 # actual output power
		
		#For later use if needed...
		#self.current 	= 0 # drive current. the variable is only set if explicitly called for by 'i?'
		#self.fault 		= 0 # fault indicator (see manual, p. 12). variable is only set if explicitly called for by 'f?'
		
		self.timeout 	= 1.5 # timeout to wait for an answer from the laser (s)
		
		self.powerReachedEvent = thr.Event()
		self.emisssionReached = False
		
		#controlWindow and GUI handling
		self.controlWindow = None
		self.updateGUI = True
		
		
	def __del__(self):
		"""destructor"""
		self.close()
		
		
	def open(self,setPower=True):
		"""
		Initialize the serial port, turn the laser off and check the actual and set laser power
		"""
		
		if not self.serOpen: 
			#self.ser = serial.Serial(port=self.port, baudrate=self.baud, writeTimeout=self.timeout)
			self.serOpen = True
			if setPower:
				self.setLaserOffWaitForPower()
				self.setLaserPower(0.025)
				self.powerSet = self.getLaserPowerSet()
				self.getLaserPower()
			
		self.updateControlWindow('Laser')
		
	def close(self):
		"""
		Switch off the laser and close the serial port.
		"""
		if self.serOpen:
			self.setLaserOff()

			#self.ser.close()
			self.serOpen = False
			
		self.updateControlWindow('Laser')
		
	def setLaserOn(self):
		"""
		Turn laser on, throw exception when problem arises,
		else store new laser sate in self.state
		Does NOT wait for the laser emission to be on (faster)
		  and therefore does NOT store the correct actual power level in self.power
		
		It will take a while until the laser has been switched on.
		Take this into account when timing is critical!
		"""
		ret = self.writeAndReadAnswer('@cob1')
		if ret:
			if ret != 'OK':
				raise EnvironmentError, 'Problem with turning on laser.'
			else:
				self.state = 1
				# self.getLaserPower() #makes no sense here because the laser power returned is 0.0 as long as the laser is off...
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
		
	def setLaserOnWaitForPower(self, timeout = 70):
		"""
		Turn laser on, throw exception when problem arises,
		else store new laser sate in self.state
		Waits until the laser is fully on and the desired power level has been reached in an external thread
		Writes the actual power level to self.power
		
				
		It will take a while until the laser has been switched on (8.75sec measured at LabB4, Cobolt Calypso 20mWco)
		Take this into account when timing is critical!
		
		@param timeout: time to wait for laser to be fully on before returning an error message (default: 10s)
		@type timeout: float 
		"""
		
		self.setLaserOnWaitForPowerThread = setLaserOnWaitForPowerThread(self, timeout)
		self.setLaserOnWaitForPowerThread.start()
		
	
	def setLaserOff(self):
		"""
		Turn laser off, throw exception when problem arises,
		else store new laser sate in self.state
		Does not wait for the laser emission to be off (faster)
		  and therefore does NOT store the correct actual power level in self.power
		"""		
		ret = self.writeAndReadAnswer('l0')
		if ret:
			if ret != 'OK':
				raise EnvironmentError, 'Problem with turning off laser.'
			else:
				self.state = 0
				# self.getLaserPower() #makes no sense because it will take a little while until the final power of 0.0 is reached
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
		
	def setLaserOffWaitForPower(self, timeout = 15):
		"""
		Turn laser off, throw exception when problem arises,
		else store new laser sate in self.state
		Waits until the laser is fully off and the actual power level dropped to 0.0
		Writes the actual power level to self.power
		
		@param timeout: time to wait for laser to be fully off before returning an error message (default: 10s)
		@type timeout: float 
		"""		
		ret = self.writeAndReadAnswer('l0')
		if ret:
			if ret != 'OK':
				raise EnvironmentError, 'Problem with turning off laser.'
			else:
				#wait until emission or timeout is reached
				emission_reached = False
				startTime = time.time()
				while not emission_reached and (time.time()-startTime)<=timeout:
					if self.getLaserPower() < 0.002:    #threshold power to compensate for bad calibration of photo diode   
						emission_reached = True
						break
					else:
						time.sleep(0.05)
				#debug print
				self.printToLog('Cobolt: Time passed for turning laser off: ' + str(time.time()-startTime) + 's')

				if emission_reached:
					self.state = 0
				else:
					raise EnvironmentError, 'Laser Power not reached within: ' + str(timeout) + 's'
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
			
	def getLaserOnOffState(self):
		"""
		Get laser on/off state and store it in self.state
		
		Returns:	0 = off
					1 = on
			Else an exception is raised
		"""
		if not self.serOpen:
			return 0
		
		ret = self.writeAndReadAnswer('l?')
		if ret:
			if ret != '0' and ret != '1':
				raise EnvironmentError, 'Problem with getting laser on/off state.'
			else:
				self.state = int(ret)
				return self.state
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
		
	def setLaserPower(self, powerSet, timeout=1):
		"""
		Set Laser power and wait until it is reached
		
		@param powerSet: power to be set in W
		@type powerSet: float  
		@param timeout: time to wait for laser power reached until raising an error message (default: 1s)
		@type timeout: float 
		"""
		
		if powerSet < self.minPower or powerSet > self.maxPower:
			raise ValueError, 'Laser power to be set is out of range -> abort operation.'
		
		ret = self.writeAndReadAnswer('p ' + str(powerSet))
		if ret:
			if ret != 'OK':
				raise EnvironmentError, 'Problem with setting laser power.'
			else:
				
				if self.state: #is laser on? 
					#wait until desired power level is or timeout is reached
					self.waitForPowerReached(timeout)
					
					if self.emisssionReached:
						self.powerSet = powerSet
					else:
						info('Laser Power not reached within: ' + str(timeout) + 's')
				
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
		
	def getLaserPowerSet(self):
		"""
		Get last laser power that should have been set, that is stored in the laser driver
		"""
		
		if not self.serOpen:
			return self.powerSet
		
		ret = self.writeAndReadAnswer('p?')
		if ret:
			self.powerSet =float(ret) 
			return self.powerSet #if the returned value cannot be converted to float an exception is raised automatically
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		
	def getLaserPower(self):
		"""
		Get actual laser power and save it in self.power
		Attention: When the laser is off a value of 0.0 is returned!
		"""
		if not self.serOpen:
			return self.power
		
		ret = self.writeAndReadAnswer('pa?')
		if ret:
			self.power = float(ret) #if the returned value cannot be converted to float an exception is raised automatically
			self.updateControlWindow('Laser')
			return self.power
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
	
	def waitForPowerReached(self, timeout):
		"""
		Function that waits until the desired power level or a timeout is reached
		
		@param timeout: max. time to wait for power reached (s)
		@type timeout: float 
		"""
		
		self.emisssionReached = False
		startTime = time.time()
		while (time.time()-startTime)<=self.timeout:
			if self.checkPowerReached():
				self.printToLog('Cobolt: Time passed for reaching laser power: ' + str(time.time()-startTime) + 's')
				self.emisssionReached = True
				self.powerReachedEvent.set()
				break
			else:
				time.sleep(0.05)
		
	def checkPowerReached(self):
		"""
		Check if the actual power corresponds to the power that should have been set
		Returns true if yes, else false
		"""
		self.getLaserPowerSet()
		self.getLaserPower()
		tol = 0;
		return self.power >= (1-tol)*self.powerSet and self.power <= (1+tol)*self.powerSet
		
		
	def writeAndReadAnswer(self, command):
		"""
		Write the command given by 'command' and reads the answer from the laser
		
		@param command: Command to be sent
		@type command: String  
		"""
		
		if self.serOpen:
			
			# list of possible commands:
			# '@cob1'	turn laser on					return 'OK'
			# 'l0'		turn laser off					return 'OK'
			# 'l?'		get laser state 				return 0 or 1
			# 'p?'		get set value of laser power	return float
			# 'pa?'		get actual laser power			return float
			# 'p XX'	set power to XX					return 'OK'			
			
			if command == '@cob1':
				# laser is turned on
				return 'OK'
				
			elif command == 'l0':
				# laser is turned off				
				return 'OK'
				
			elif command == 'l?':
				# returns always the correct state i.e. the state which was set before
				return str(self.state)
				
			elif command == 'p?':
				# returns laser power which was set
				return str(self.powerSet)
				
			elif command == 'pa?':
				# returns always the correct laser power as it was set (-> no waiting needed)
				return str(self.powerSet)
				
			else:
				# this must be 'p XX'.
				return 'OK'

		else:
			raise EnvironmentError, 'Serial port not open!'
		
		
	def printToLog(self, *args):
		"""Prints a message."""
		message = ''
		timestamp = time.ctime()[11:19]
		message += timestamp
		message += ' '
		for item in args:
			message += str(item)
			message += ' '
		if self.logWindow:
			self.logWindow.log(message + '\n')
		else:
			print message
			
			
	
	def updateControlWindow(self, *args):
		"""Calls the update function of its GUI-controlWindow.
		
		@param *args: optional; specifies which part of the GUI to update
		@type *args: string -> list of strings"""
		if self.controlWindow and self.updateGUI and \
		  hasattr(self.controlWindow, 'update'):
			self.controlWindow.update(*args)
