#***** LaserMPB.py *****

""" This file contains a class to control the MPB Fiber Laser via RS232 Commands"""

import serial
import time

import threading as thr

class MPBRS232(object):
	"""
	A small class for controlling the MPB laser via RS232 Commands.
	Allows to:
	* switch the laser on/off
	* get and set the current power level
	* send arbitrary commands via the writeAndReadAnswer() - command
	So far this class supports only the operation in APC mode = Constant Power mode
	"""
		
	def __init__(self,settings=0, logWindow=0):
				
		self.logWindow = logWindow
				
		self.port = settings.port
		self.baud = settings.baud
		self.minPower = settings.minPower
		self.maxPower = settings.maxPower
		self.waveLength = settings.waveLength
		
		self.ser 		= 0 # serial object
		self.serOpen 	= False # set to True after open() 
		
		self.state 		= None 	# laser on/off? 0=off, 1=on
		self.mode		= None 	# laser operation mode: 0=ACC, 1=APC
								#(only APC supported so far)
		self.powerSet		= 0 # power set by 'p' command
		self.power 			= 0 # actual output power
		self.lastPowerSet 	= 0 # last power set before closing the laser
		
		#For later use if needed...
		#self.current 	= 0 # drive current. the variable is only set if
							# explicitly called for by 'i?'
		#self.fault 	= 0 # fault indicator (see manual, p. 12). variable is
							#only set if explicitly called for by 'f?'
		#self.alarm		= 0 # ...
		
		self.timeout 	= 1.5 # timeout to wait for an answer from the laser (s)
		
		#controlWindow and GUI handling
		self.controlWindow = None
		self.updateGUI = True
		
	def __del__(self):
		"""destructor - make sure the laser is turned off, before the object is
		killed"""
		self.close()
		
		
	def open(self):
		"""
		Initialize the serial port, turn the laser off and check the actual and
		set laser power
		"""
		if not self.serOpen: 
			self.ser = serial.Serial(port=self.port, baudrate=self.baud,\
									 timeout = self.timeout)
			self.serOpen = self.ser.isOpen()
			
			self.setLaserOff()
			if self.getOperationMode() != 1:
				self.setOperationModeAPC()
			self.getLaserPowerSet()
			self.getLaserPower()
		
			# optional: check fault and alarm state
			
		self.updateControlWindow('Laser')
		
		
	def close(self):
		"""
		Switch off the laser and close the serial port.
		"""
		if self.serOpen: 
			#self.setLaserPower(self.minPower) #set power to minimum before shutting
			#down the laser emission -> safety first!
			self.setLaserOffWaitForPower(15)
			
			self.ser.close()
			self.serOpen = self.ser.isOpen()
			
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
		ret = self.writeAndReadAnswer('setldenable 1')
		if ret=='':
			self.state = 1 #laser gives empty string ('') as answer. If no
							#Exception raised assume everything is ok
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
	
	def setLaserOnWaitForPower(self, timeout = 10):
		"""
		Turn laser on, throw exception when problem arises,
		else store new laser sate in self.state
		Waits until the laser is fully on and the desired power level has been reached
		Writes the actual power level to self.power
		
		It will take a while until the laser has been switched on
		(3.75sec measured at LabB4, MPB 560nm, 2W)
		Take this into account when timing is critical!
		
		@param timeout: time to wait for laser to be fully on before
						returning an error message (default: 10s)
		@type timeout: float 
		"""
		
		
		#if thread works fine do that
		self.setLaserOnWaitForPowerThread = setLaserOnWaitForPowerThread(self, timeout)
		self.setLaserOnWaitForPowerThread.start()
			
		
	def setLaserOff(self):
		"""
		Turn laser off, throw exception when problem arises,
		else store new laser sate in self.state
		Does not wait for the laser emission to be off (faster)
		  and therefore does NOT store the correct actual power level in self.power
		"""	
		ret = self.writeAndReadAnswer('setldenable 0')
		if ret=='':
			self.state = 0 #laser gives empty string ('') as answer. If no
							#Exception raised assume everything is ok
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
		
	def setLaserOffWaitForPower(self, timeout = 10):
		"""
		Turn laser off, throw exception when problem arises,
		else store new laser sate in self.state
		Waits until the laser is fully off and the actual power level dropped to 0.0
		Writes the actual power level to self.power
		
		@param timeout: time to wait for laser to be fully off before
						returning an error message (default: 10s)
		@type timeout: float 
		"""		
		ret = self.writeAndReadAnswer('setldenable 0')
		if ret=='':
			#wait until emission or timeout is reached
			emission_reached = False
			startTime = time.time()
			while not emission_reached and (time.time()-startTime)<=timeout:
				if self.getLaserPower() == 0.0:
					emission_reached = True
					break
				else:
					time.sleep(0.05)
			self.printToLog('MPB: Time passed for turning laser off: ' + str(time.time()-startTime) + 's')
	
			if emission_reached:
				self.state = 0
			else:
				raise EnvironmentError, 'Laser Power not reached within: ' + \
					str(timeout) + 's'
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
		
		ret = self.writeAndReadAnswer('getldenable')
		if ret:
			self.mode = int(ret)
			return self.mode
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
		
	def setOperationModeAPC(self):
		"""
		Set operation mode of the laser to APC (constant power mode)
		"""
		ret = self.writeAndReadAnswer('powerenable 1')
		if ret=='':
			self.mode = 1 	#laser gives empty string ('') as answer. If no
							#Exception raised assume everything is ok
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
	def getOperationMode(self):
		"""
		Get laser operation mode, valid returns are either:
			0 = ACC mode
			1 = APC mode (the only one supported so far!)
		"""
		
		ret = self.writeAndReadAnswer('getpowerenable')
		if ret:
			self.mode = int(ret)
			return self.mode
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		
	def setLaserPower(self, powerSet, timeout=10):
		"""
		Set Laser power and wait until it is reached
		
		@param powerSet: power to be set in W
		@type powerSet: float  
		@param timeout: time to wait for laser power reached until raising an
						error message (default: 5s)
		@type timeout: float 
		"""
		
		if powerSet < self.minPower or powerSet > self.maxPower:
			raise ValueError, 'Laser power to be set is out of range -> abort operation.'
		
		ret = self.writeAndReadAnswer('setpower 0 ' + str(powerSet*1E3)) #convert powerSet from W to mW!
		if ret=='':
			#wait until desired power level is or timeout is reached
			emission_reached = self.waitForPowerReached(timeout)
			if emission_reached:
				self.powerSet = powerSet
			else:
				raise EnvironmentError, 'Laser Power not reached within: ' + str(timeout) + 's'
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
			
		
	def getLaserPowerSet(self):
		"""
		Get last laser power that should have been set, that is stored in the laser driver
		"""
		if not self.serOpen:
			return self.power
		
		ret = self.writeAndReadAnswer('getpower 0')
		if ret:
			self.powerSet = float(ret)*1E-3 
			return self.powerSet #if the returned value cannot be converted to
								#float an exception is raised automatically
		else:
			raise EnvironmentError, 'No answer from Laser!'
	
	
	def getLaserPower(self):
		"""
		Get actual laser power in W and save it in self.power
		Attention: When the laser is off a value of 0.0 is returned!
		"""
		if not self.serOpen:
			return self.power
		
		ret = self.writeAndReadAnswer('power 0')
		if ret:
			self.power = float(ret)*1E-3 #power returned in mW -> convert to W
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
		emission_reached = False
		startTime = time.time()
		while not emission_reached and (time.time()-startTime)<=timeout:
			if self.checkPowerReached():
				self.printToLog('MPB: Time passed for reaching laser power: ' + str(time.time()-startTime) + 's')
				emission_reached = True
				break
			else:
				time.sleep(0.05)

		return emission_reached 
	
	def checkPowerReached(self, tol=0.05):
		"""
		Check if the actual power corresponds to the power that should have been set
		Returns true if yes, else false
		
		@param tol: 	tolerance up to which actual power must correspond to
						the power set point.
						default is 5%, same as returned from 'getloolimpc'
						(s. MPB firmware manual p. 31) for details
		@type tol: 		float
		"""
		#get current setpoint and actual power level
		self.getLaserPowerSet()
		self.getLaserPower()
		return self.power > (1-tol)*self.powerSet and self.power < (1+tol)*self.powerSet  
		
		
	def writeAndReadAnswer(self, command):
		"""
		Write the command given by 'command' and reads the first line of the
		answer from the laser
		Only commands that return a !! 1 line answer !! are recommended,
		else an inconsistency may be created,
		i.e. not all chars will be read from the input buffer and the test for
		an invalid command may return a false positive
		
		@param command: Command to be sent
		@type command: String  
		"""
		
		self.ser.flushInput() #discard all lines in input buffer that belong to
							#the answer of the last commands
		
		if self.serOpen:
			self.ser.write(command + '\r')	#add carriage return to command
				
			answer = self.readLine()
			
			if answer:
				
				ret = self.ser.read(3) #read the trailing 3 characters after the line terminator
				retcode = ret[0] # 'D' if command ok, 'F' if not
				
				if retcode != 'D' and retcode != 'F':
					self.printToLog("MPB Warning: Answer to command '" + \
								command + "' is longer than 1 line!")
				
				if retcode == 'F':
					self.printToLog('MPB Invalid Command, answer:\n  ' + \
								str(answer[:-1]))
					raise EnvironmentError, 'MPB Invalid Command'
				else:
					return answer[:-1]
				
			else:
				return 0
			
		else:
			raise EnvironmentError, 'Serial port not open!'
		
		
	def readLine(self):
		"""
		Read from serial port until end of line character (here: \r) or the
		timeout is reached 
		"""
		# the pyserial readline() command supports only \n as line terminator
		# for python version >2.6 and the recommended workaround using the io
		#module doesn't work for the MPB laser...
		
		eol = '\r'
		eol_reached = False
		message = ''
		
		startTime = time.time()	
		while not eol_reached and (time.time()-startTime)<=self.timeout:
			message += self.ser.read(1)
			if message[-1] == eol:
				eol_reached = True
				
		return message
		
		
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
			
			
class setLaserOnWaitForPowerThread(thr.Thread):
	
	def __init__(self, laser, timeout = 70):
		thr.Thread.__init__(self)
		self.laser = laser
		self.timeout = timeout
	
	
	def run(self):
		
		ret = self.laser.writeAndReadAnswer('setldenable 1')
		if ret=='':
			#wait until emission or timeout is reached
			emission_reached = self.laser.waitForPowerReached(self.timeout)
			if emission_reached:
				self.laser.state = 1
			else:
				raise EnvironmentError, 'Laser Power not reached within: ' \
					+ str(self.timeout) + 's'
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.laser.updateControlWindow('Laser')
		
		
		
		
class MPBRS232Dummy(object):
	"""
	A small dummy class for controlling the MPB lasers.
	"""
		
	def __init__(self,settings=0, logWindow=0):
				
		self.logWindow = logWindow
				
		self.port = settings.port
		self.baud = settings.baud
		self.minPower = settings.minPower
		self.maxPower = settings.maxPower
		self.waveLength = settings.waveLength
		
		self.ser 		= 0 # serial object
		self.serOpen 	= False # set to True after open() 
		
		self.state 		= None 	# laser on/off? 0=off, 1=on
		self.mode		= None 	# laser operation mode: 0=ACC, 1=APC
								#(only APC supported so far)
		self.powerSet		= 0 # power set by 'p' command
		self.power 			= 0 # actual output power
		self.lastPowerSet 	= 0 # last power set before closing the laser
		
		#For later use if needed...
		#self.current 	= 0 # drive current. the variable is only set if
							# explicitly called for by 'i?'
		#self.fault 	= 0 # fault indicator (see manual, p. 12). variable is
							#only set if explicitly called for by 'f?'
		#self.alarm		= 0 # ...
		
		self.timeout 	= 1.5 # timeout to wait for an answer from the laser (s)
		
		#controlWindow and GUI handling
		self.controlWindow = None
		self.updateGUI = True
		
	def __del__(self):
		"""destructor - make sure the laser is turned off, before the object is
		killed"""
		self.close()
		
		
	def open(self):
		"""
		Initialize the serial port, turn the laser off and check the actual and
		set laser power
		"""
		if not self.serOpen: 
			#self.ser = serial.Serial(port=self.port, baudrate=self.baud,\
			#						 timeout = self.timeout)
			self.serOpen = True
			
			self.setLaserOff()
			if self.getOperationMode() != 1:
				self.setOperationModeAPC()
			self.getLaserPowerSet()
			self.getLaserPower()
		
			# optional: check fault and alarm state
			
		self.updateControlWindow('Laser')
		
		
	def close(self):
		"""
		Switch off the laser and close the serial port.
		"""
		if self.serOpen: 
			#self.setLaserPower(self.minPower) #set power to minimum before shutting
			#down the laser emission -> safety first!
			self.setLaserOffWaitForPower(15)
			
			self.ser.close()
			self.serOpen = self.ser.isOpen()
			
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
			
		ret = self.writeAndReadAnswer('setldenable 1')
		if ret=='':
			self.state = 1 #laser gives empty string ('') as answer. If no
							#Exception raised assume everything is ok
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
	
	def setLaserOnWaitForPower(self, timeout = 10):
		"""
		Turn laser on, throw exception when problem arises,
		else store new laser sate in self.state
		Waits until the laser is fully on and the desired power level has been reached
		Writes the actual power level to self.power
		
		It will take a while until the laser has been switched on
		(3.75sec measured at LabB4, MPB 560nm, 2W)
		Take this into account when timing is critical!
		
		@param timeout: time to wait for laser to be fully on before
						returning an error message (default: 10s)
		@type timeout: float 
		"""
		
		
		#if thread works fine do that
		self.setLaserOnWaitForPowerThread = setLaserOnWaitForPowerThread(self, timeout)
		self.setLaserOnWaitForPowerThread.start()
			
		
	def setLaserOff(self):
		"""
		Turn laser off, throw exception when problem arises,
		else store new laser sate in self.state
		Does not wait for the laser emission to be off (faster)
		  and therefore does NOT store the correct actual power level in self.power
		"""	
		#=======================================================================
		# ret = self.writeAndReadAnswer('setldenable 0')
		# if ret=='':
		#	self.state = 0 #laser gives empty string ('') as answer. If no
		#					#Exception raised assume everything is ok
		# else:
		#	raise EnvironmentError, 'No answer from Laser!'
		# 
		# self.updateControlWindow('Laser')
		#=======================================================================
		
		
	def setLaserOffWaitForPower(self, timeout = 10):
		"""
		Turn laser off, throw exception when problem arises,
		else store new laser sate in self.state
		Waits until the laser is fully off and the actual power level dropped to 0.0
		Writes the actual power level to self.power
		
		@param timeout: time to wait for laser to be fully off before
						returning an error message (default: 10s)
		@type timeout: float 
		"""		
		ret = self.writeAndReadAnswer('setldenable 0')
		if ret=='':
			#wait until emission or timeout is reached
			emission_reached = False
			startTime = time.time()
			while not emission_reached and (time.time()-startTime)<=timeout:
				if self.getLaserPower() == 0.0:
					emission_reached = True
					break
				else:
					time.sleep(0.05)
			self.printToLog('MPB: Time passed for turning laser off: ' + str(time.time()-startTime) + 's')
	
			if emission_reached:
				self.state = 0
			else:
				raise EnvironmentError, 'Laser Power not reached within: ' + \
					str(timeout) + 's'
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
		
		ret = self.writeAndReadAnswer('getldenable')
		if ret:
			self.mode = int(ret)
			return self.mode
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
		
	def setOperationModeAPC(self):
		"""
		Set operation mode of the laser to APC (constant power mode)
		"""
		ret = self.writeAndReadAnswer('powerenable 1')
		if ret=='':
			self.mode = 1 	#laser gives empty string ('') as answer. If no
							#Exception raised assume everything is ok
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
	def getOperationMode(self):
		"""
		Get laser operation mode, valid returns are either:
			0 = ACC mode
			1 = APC mode (the only one supported so far!)
		"""
		
		ret = self.writeAndReadAnswer('getpowerenable')
		if ret:
			self.mode = int(ret)
			return self.mode
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		
	def setLaserPower(self, powerSet, timeout=10):
		"""
		Set Laser power and wait until it is reached
		
		@param powerSet: power to be set in W
		@type powerSet: float  
		@param timeout: time to wait for laser power reached until raising an
						error message (default: 5s)
		@type timeout: float 
		"""
		
		if powerSet < self.minPower or powerSet > self.maxPower:
			raise ValueError, 'Laser power to be set is out of range -> abort operation.'
		
		ret = self.writeAndReadAnswer('setpower 0 ' + str(powerSet*1E3)) #convert powerSet from W to mW!
		if ret=='':
			#wait until desired power level is or timeout is reached
			emission_reached = self.waitForPowerReached(timeout)
			if emission_reached:
				self.powerSet = powerSet
			else:
				raise EnvironmentError, 'Laser Power not reached within: ' + str(timeout) + 's'
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
			
		
	def getLaserPowerSet(self):
		"""
		Get last laser power that should have been set, that is stored in the laser driver
		"""
		if not self.serOpen:
			return self.power
		
		ret = self.writeAndReadAnswer('getpower 0')
		if ret:
			self.powerSet = float(ret)*1E-3 
			return self.powerSet #if the returned value cannot be converted to
								#float an exception is raised automatically
		else:
			raise EnvironmentError, 'No answer from Laser!'
	
	
	def getLaserPower(self):
		"""
		Get actual laser power in W and save it in self.power
		Attention: When the laser is off a value of 0.0 is returned!
		"""
		if not self.serOpen:
			return self.power
		
		ret = self.writeAndReadAnswer('power 0')
		if ret:
			self.power = float(ret)*1E-3 #power returned in mW -> convert to W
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
		emission_reached = False
		startTime = time.time()
		while not emission_reached and (time.time()-startTime)<=timeout:
			if self.checkPowerReached():
				self.printToLog('MPB: Time passed for reaching laser power: ' + str(time.time()-startTime) + 's')
				emission_reached = True
				break
			else:
				time.sleep(0.05)

		return emission_reached 
	
	def checkPowerReached(self, tol=0.05):
		"""
		Check if the actual power corresponds to the power that should have been set
		Returns true if yes, else false
		
		@param tol: 	tolerance up to which actual power must correspond to
						the power set point.
						default is 5%, same as returned from 'getloolimpc'
						(s. MPB firmware manual p. 31) for details
		@type tol: 		float
		"""
		#get current setpoint and actual power level
		self.getLaserPowerSet()
		self.getLaserPower()
		return self.power > (1-tol)*self.powerSet and self.power < (1+tol)*self.powerSet  
		
		
	def writeAndReadAnswer(self, command):
		"""
		Write the command given by 'command' and reads the first line of the
		answer from the laser
		Only commands that return a !! 1 line answer !! are recommended,
		else an inconsistency may be created,
		i.e. not all chars will be read from the input buffer and the test for
		an invalid command may return a false positive
		
		@param command: Command to be sent
		@type command: String  
		"""
		return 0
		
		#=======================================================================
		# self.ser.flushInput() #discard all lines in input buffer that belong to
		#					#the answer of the last commands
		# 
		# if self.serOpen:
		#	self.ser.write(command + '\r')	#add carriage return to command
		#		
		#	answer = self.readLine()
		#	
		#	if answer:
		#		
		#		ret = self.ser.read(3) #read the trailing 3 characters after the line terminator
		#		retcode = ret[0] # 'D' if command ok, 'F' if not
		#		
		#		if retcode != 'D' and retcode != 'F':
		#			self.printToLog("MPB Warning: Answer to command '" + \
		#						command + "' is longer than 1 line!")
		#		
		#		if retcode == 'F':
		#			self.printToLog('MPB Invalid Command, answer:\n  ' + \
		#						str(answer[:-1]))
		#			raise EnvironmentError, 'MPB Invalid Command'
		#		else:
		#			return answer[:-1]
		#		
		#	else:
		#		return 0
		#	
		# else:
		#	raise EnvironmentError, 'Serial port not open!'
		#=======================================================================
		
		
	def readLine(self):
		"""
		Read from serial port until end of line character (here: \r) or the
		timeout is reached 
		"""
		# the pyserial readline() command supports only \n as line terminator
		# for python version >2.6 and the recommended workaround using the io
		#module doesn't work for the MPB laser...
		
		eol = '\r'
		eol_reached = False
		message = ''
		
		startTime = time.time()	
		while not eol_reached and (time.time()-startTime)<=self.timeout:
			message += self.ser.read(1)
			if message[-1] == eol:
				eol_reached = True
				
		return message
		
		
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
		