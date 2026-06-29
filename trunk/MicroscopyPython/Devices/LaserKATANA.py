#***** LaserMPB.py *****

""" This file contains a class to control the MPB Fiber Laser via RS232 Commands"""

import serial
import time

import threading as thr

class KATANARS232(object):
	"""
	A small class for controlling the KATANA laser via RS232 Commands.
	Allows to:
	* switch the laser on/off
	* get and set the current Current level
	* send arbitrary commands via the writeAndReadAnswer() - command
	So far this class supports only the operation in ACC mode = analog current control mode
	"""
		
	def __init__(self,settings=0, logWindow=0):
				
		self.logWindow = logWindow
				
		self.port = settings.port
		self.baud = settings.baud
		self.minCurrent = settings.minCurrent
		self.maxCurrent = settings.maxCurrent
		self.waveLength = settings.waveLength
		
		self.ser 		= 0 # serial object
		self.serOpen 	= False # set to True after open() 
		
		self.state 		= False 	# laser on/off? 0=off, 1=on
		self.mode		= None 	# laser operation mode: 0=ACC, 1=APC
								#(only APC supported so far)
		self.currentSet		= 0 
		self.current 			= 0 # actual output Current
		self.lastCurrentSet 	= 0 # last Current set before closing the laser
		
		#self.alarm		= 0 # ...
		
		self.timeout 	= 2 # timeout to wait for an answer from the laser (s)
		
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
		set laser Current
		"""
		if not self.serOpen: 
			self.ser = serial.Serial(port=self.port, baudrate=self.baud,\
									 timeout = self.timeout)
			self.serOpen = self.ser.isOpen()
			
			self.setLaserOff()
			self.setOperationModeACC()
			self.getLaserCurrentSet()
			self.getLaserCurrent()
			self.writeAndReadAnswer('lx_freq=80000000')
		
			# optional: check fault and alarm state
			
		self.updateControlWindow('Laser')
		
		
	def close(self):
		"""
		Switch off the laser and close the serial port.
		"""
		if self.serOpen: 
			#self.setLaserCurrent(self.minCurrent) #set Current to minimum before shutting
			#down the laser emission -> safety first!
#			self.setLaserOffWaitForCurrent(15)
			self.setLaserOff()
			
			self.ser.close()
			self.serOpen = self.ser.isOpen()
			
		self.updateControlWindow('Laser')
		
	def setLaserOn(self):
		self.writeAndReadAnswer('le=1')
		self.state = True

	def setLaserOff(self):
		self.writeAndReadAnswer('le=0')
		self.state = False
		
#	def setLaserOnWaitForCurrent(self):
#		"""
#		Turn laser on, throw exception when problem arises,
#		else store new laser sate in self.state
#		Does NOT wait for the laser emission to be on (faster)
#		  and therefore does NOT store the correct actual Current level in self.current
#		
#		It will take a while until the laser has been switched on.
#		Take this into account when timing is critical!
#		"""
#		
#		ret = self.writeAndReadAnswer('le=1')
#		self.printToLog('Katana: Laser turned ON')
#		if ret != None:
#			self.state = 1 #laser gives empty string ('') as answer. If no
#							#Exception raised assume everything is ok
#		else:
#			raise EnvironmentError, 'No answer from Laser!'
#		
#		self.updateControlWindow('Laser')
		
#		self.setLaserCurrent(3.0)
	def setLaserOnWaitForCurrent(self, timeout = 10):
		"""
		Turn laser on, throw exception when problem arises,
		else store new laser sate in self.state
		Waits until the laser is fully on and the desired Current level has been reached
		Writes the actual Current level to self.current
		
		It will take a while until the laser has been switched on
		
		Take this into account when timing is critical!
		
		@param timeout: time to wait for laser to be fully on before
						returning an error message (default: 10s)
		@type timeout: float 
		"""
		
		
		#if thread works fine do that
		self.setLaserOnWaitForCurrentThread = setLaserOnWaitForCurrentThread(self, timeout)
		self.setLaserOnWaitForCurrentThread.start()
			
		
#	def setLaserOffWaitForCurrent(self):
#		"""
#		Turn laser off, throw exception when problem arises,
#		else store new laser sate in self.state
#		Does not wait for the laser emission to be off (faster)
#		  and therefore does NOT store the correct actual Current level in self.current
#		"""	
#		ret = self.writeAndReadAnswer('le=0')
#		self.printToLog('Katana: Laser turned OFF')
#		if ret != None:
#			self.state = 0 #laser gives empty string ('') as answer. If no
#							#Exception raised assume everything is ok
#		else:
#			raise EnvironmentError, 'No answer from Laser!'
#		
#		self.updateControlWindow('Laser')
		
		
	def setLaserOffWaitForCurrent(self, timeout = 10):
		"""
		Turn laser off, throw exception when problem arises,
		else store new laser sate in self.state
		Waits until the laser is fully off and the actual Current level dropped to 0.0
		Writes the actual Current level to self.current
		
		@param timeout: time to wait for laser to be fully off before
						returning an error message (default: 10s)
		@type timeout: float 
		"""		
		ret = self.writeAndReadAnswer('le=0')
#		self.printToLog('response:' + str(ret))
		if ret != None:
			#wait until emission or timeout is reached
			emission_reached = False
			startTime = time.time()
			while not emission_reached and (time.time()-startTime)<=timeout:
				if self.getLaserCurrent() == 0.0:
					emission_reached = True
					break
				else:
					time.sleep(0.05)
			self.printToLog('KATANA: Time passed for turning laser off: ' + str(time.time()-startTime) + 's')
	
			if emission_reached:
				self.state = 0
			else:
				raise EnvironmentError, 'Laser Current not reached within: ' + \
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
		
		ret = self.writeAndReadAnswer('le?')
		if ret:
			self.mode = int(ret)
			return self.mode
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
		
		
	def setOperationModeACC(self):
		"""
		Set operation mode of the laser to ACC (analog current control mode)
		"""
		ret = self.writeAndReadAnswer('lip=1')
#		self.printToLog('setOperationModeACC_response:' + str(ret))
		if ret != None:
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
		
		ret = self.writeAndReadAnswer('lip?')
		if ret:
			self.mode = int(ret)
			return self.mode
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		
	def setLaserCurrent(self, currentSet, timeout=10):
		"""
		Set Laser Current and wait until it is reached
		
		@param currentSet: Current to be set in W
		@type currentSet: float  
		@param timeout: time to wait for laser Current reached until raising an
						error message (default: 5s)
		@type timeout: float 
		"""
		
		if currentSet < self.minCurrent or currentSet > self.maxCurrent:
			raise ValueError, 'Laser Current to be set is out of range -> abort operation.'
		ret = self.writeAndReadAnswer('li=' + str(currentSet)) 
#		self.printToLog('setLaserCurrent_response:' + str(ret))
#		output = 'li=' + str("{:.3f}".format(currentSet))
		if ret != None:
			#wait until desired Current level is or timeout is reached
			emission_reached = self.waitForCurrentReached(timeout)
			if emission_reached:
				self.currentSet = currentSet
			else:
				raise EnvironmentError, 'Laser Current not reached within: ' + str(timeout) + 's'
		else:
			raise EnvironmentError, 'No answer from Laser!'		
		self.writeAndReadAnswer('li=' + str(currentSet)) 
		
		self.updateControlWindow('Laser')
			
		
	def getLaserCurrentSet(self):
		"""
		Get last laser Current that should have been set, that is stored in the laser driver
		"""
		if not self.serOpen:
			return self.current
		
		ret = self.writeAndReadAnswer('li?')
#		self.printToLog('getLaserCurrentSet_response:' + str(ret))
		if ret != None:
			self.currentSet = float(ret[3:]) 
			return self.currentSet #if the returned value cannot be converted to
								#float an exception is raised automatically
		else:
			raise EnvironmentError, 'No answer from Laser!'
	
	
	def getLaserCurrent(self):
		"""
		Get actual laser Current in A and save it in self.current
		Attention: When the laser is off a value of 0.0 is returned!
		"""
		if not self.serOpen:
			return self.current
		
		ret = self.writeAndReadAnswer('lia?')
#		self.printToLog('getLaserCurrent_response:' + str(ret))
		if ret != None:
			self.current = float(ret[4:])
			self.updateControlWindow('Laser')
			return self.current
		else:
			raise EnvironmentError, 'No answer from Laser!'

	def prepareKatanaAnalogMod(self):
		"""
		Enter modulation mode and put laser under analog modulation
		"""
		self.setLaserOffWaitForCurrent()
		self.writeAndReadAnswer('lts=1')
		self.printToLog('Katana: TR-1 IN Active')
		
				
		self.writeAndReadAnswer('ltll=3.3')
		self.printToLog('Katana: Trigger Threshold set as 3.3V')
		
		self.setOperationModeACC()
		self.setLaserCurrent(1.0) # for testing at the moment
		
#		self.setLaserOn()
		self.printToLog('Katana: Laser On and Ready for Trigger Input')		
		
	def disableKatanaAnalogMod(self):
		"""
		Exit modulation mode and put laser under constant current mode
		"""
		self.setLaserOffWaitForCurrent()
		self.writeAndReadAnswer('lts=0')
		self.setOperationModeACC()
#		self.setLaserCurrent(self.currentSet)
		self.setLaserOnWaitForCurrent()
		self.printToLog('Katana: Exited external Trigger mode')		
		
	def waitForCurrentReached(self, timeout):
		"""
		Function that waits until the desired Current level or a timeout is reached
		
		@param timeout: max. time to wait for Current reached (s)
		@type timeout: float 
		"""
		emission_reached = False
		startTime = time.time()
		while not emission_reached and (time.time()-startTime)<=timeout:
			if self.checkCurrentReached():
				self.printToLog('Katana: Time passed for reaching laser current: ' + str(time.time()-startTime) + 's')
				emission_reached = True
				break
			else:
				time.sleep(0.05)

		return emission_reached 
	
	def checkCurrentReached(self, tol=0.3):
		"""
		Check if the actual Current corresponds to the Current that should have been set
		Returns true if yes, else false
		
		@param tol: 	tolerance up to which actual Current must correspond to
						the Current set point.
						assumed to be is 5%
						
		@type tol: 		float
		"""
		#get current setpoint and actual Current level
		self.getLaserCurrentSet()
		self.getLaserCurrent()
		return self.current < self.currentSet + tol 
		
		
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
#							the answer of the last commands
		
		if self.serOpen:
#			self.ser.write(command + '\r')	#add carriage return to command
			self.ser.write(command + '\n')
			response=''
			time.sleep(1)
			while self.ser.inWaiting() > 0:
				char = self.ser.read(1)
				if char == '\n':
					break
				response += char
			
			if response != None:
				return response.strip()
			else:
				self.printToLog('Katana Invalid Command, answer:' + str(response))
			
		else:
			raise EnvironmentError, 'Serial port not open!'
		
#		if self.serOpen:
#			self.ser.write(command + '\r\n')	#add carriage return to command
#			
#			#wait until answer is ready - sometimes this takes a bit...
#			startTime = time.time()
#			while self.ser.inWaiting() == 0 and (time.time()-startTime)<=self.timeout:
#				time.sleep(0.05)
#			
#			if self.ser.inWaiting() != 0:	#check if there is anything to be read
#				ret = self.ser.readline()
#				return ret[:-2]	#return, strip trailing \r\n
#			else:
#				return 0
#		else:
#			raise EnvironmentError, 'Serial port not open!'
		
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
			
			
class setLaserOnWaitForCurrentThread(thr.Thread):
	
	def __init__(self, laser, timeout = 70):
		thr.Thread.__init__(self)
		self.laser = laser
		self.timeout = timeout
	
	
	def run(self):
		
		ret = self.laser.writeAndReadAnswer('le=1')
#		print('laser is turned on')
		if ret != None:
			#wait until emission or timeout is reached
			emission_reached = self.laser.waitForCurrentReached(self.timeout)
			if emission_reached:
				self.laser.state = 1
			else:
				raise EnvironmentError, 'Laser Current not reached within: ' \
					+ str(self.timeout) + 's'
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.laser.updateControlWindow('Laser')
		
		
		
#		Dummy Not operational yet
class KATANARS232Dummy(object):
	"""
	A small dummy class for controlling the MPB lasers.
	"""
		
	def __init__(self,settings=0, logWindow=0):
				
		self.logWindow = logWindow
				
		self.port = settings.port
		self.baud = settings.baud
		self.minCurrent = settings.min
		self.max = settings.maxCurrent
		self.waveLength = settings.waveLength
		
		self.ser 		= 0 # serial object
		self.serOpen 	= False # set to True after open() 
		
		self.state 		= None 	# laser on/off? 0=off, 1=on
		self.mode		= None 	# laser operation mode: 0=ACC, 1=APC
								#(only APC supported so far)
		self.currentSet		= 0 # Current set by 'p' command
		self.current 			= 0 # actual output Current
		self.lastCurrentSet 	= 0 # last Current set before closing the laser
		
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
		set laser Current
		"""
		if not self.serOpen: 
			#self.ser = serial.Serial(port=self.port, baudrate=self.baud,\
			#						 timeout = self.timeout)
			self.serOpen = True
			
			self.setLaserOff()
			if self.getOperationMode() != 1:
				self.setOperationModeAPC()
			self.getLaserCurrentSet()
			self.getLaserCurrent()
		
			# optional: check fault and alarm state
			
		self.updateControlWindow('Laser')
		
		
	def close(self):
		"""
		Switch off the laser and close the serial port.
		"""
		if self.serOpen: 
			#self.setLaserCurrent(self.minCurrent) #set Current to minimum before shutting
			#down the laser emission -> safety first!
			self.setLaserOffWaitForCurrent(15)
			
			self.ser.close()
			self.serOpen = self.ser.isOpen()
			
		self.updateControlWindow('Laser')
		
		
	def setLaserOn(self):
		"""
		Turn laser on, throw exception when problem arises,
		else store new laser sate in self.state
		Does NOT wait for the laser emission to be on (faster)
		  and therefore does NOT store the correct actual Current level in self.Current
		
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
		
	
	def setLaserOnWaitForCurrent(self, timeout = 10):
		"""
		Turn laser on, throw exception when problem arises,
		else store new laser sate in self.state
		Waits until the laser is fully on and the desired Current level has been reached
		Writes the actual Current level to self.Current
		
		It will take a while until the laser has been switched on
		(3.75sec measured at LabB4, MPB 560nm, 2W)
		Take this into account when timing is critical!
		
		@param timeout: time to wait for laser to be fully on before
						returning an error message (default: 10s)
		@type timeout: float 
		"""
		
		
		#if thread works fine do that
		self.setLaserOnWaitForCurrentThread = setLaserOnWaitForCurrentThread(self, timeout)
		self.setLaserOnWaitForCurrentThread.start()
			
		
	def setLaserOff(self):
		"""
		Turn laser off, throw exception when problem arises,
		else store new laser sate in self.state
		Does not wait for the laser emission to be off (faster)
		  and therefore does NOT store the correct actual Current level in self.Current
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
		
		
	def setLaserOffWaitForCurrent(self, timeout = 10):
		"""
		Turn laser off, throw exception when problem arises,
		else store new laser sate in self.state
		Waits until the laser is fully off and the actual Current level dropped to 0.0
		Writes the actual Current level to self.Current
		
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
				if self.getLaserCurrent() == 0.0:
					emission_reached = True
					break
				else:
					time.sleep(0.05)
			self.printToLog('MPB: Time passed for turning laser off: ' + str(time.time()-startTime) + 's')
	
			if emission_reached:
				self.state = 0
			else:
				raise EnvironmentError, 'Laser Current not reached within: ' + \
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
		Set operation mode of the laser to APC (constant Current mode)
		"""
		ret = self.writeAndReadAnswer('Currentenable 1')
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
		
		ret = self.writeAndReadAnswer('getCurrentenable')
		if ret:
			self.mode = int(ret)
			return self.mode
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		
	def setLaserCurrent(self, currentSet, timeout=10):
		"""
		Set Laser Current and wait until it is reached
		
		@param CurrentSet: Current to be set in W
		@type CurrentSet: float  
		@param timeout: time to wait for laser Current reached until raising an
						error message (default: 5s)
		@type timeout: float 
		"""
		
		if currentSet < self.minCurrent or currentSet > self.maxCurrent:
			raise ValueError, 'Laser Current to be set is out of range -> abort operation.'
		
		ret = self.writeAndReadAnswer('setCurrent 0 ' + str(currentSet*1E3)) #convert CurrentSet from W to mW!
		if ret=='':
			#wait until desired Current level is or timeout is reached
			emission_reached = self.waitForCurrentReached(timeout)
			if emission_reached:
				self.currentSet = currentSet
			else:
				raise EnvironmentError, 'Laser Current not reached within: ' + str(timeout) + 's'
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		self.updateControlWindow('Laser')
			
		
	def getLaserCurrentSet(self):
		"""
		Get last laser Current that should have been set, that is stored in the laser driver
		"""
		if not self.serOpen:
			return self.current
		
		ret = self.writeAndReadAnswer('getCurrent 0')
		if ret:
			self.currentSet = float(ret)*1E-3 
			return self.currentSet #if the returned value cannot be converted to
								#float an exception is raised automatically
		else:
			raise EnvironmentError, 'No answer from Laser!'
	
	
	def getLaserCurrent(self):
		"""
		Get actual laser Current in W and save it in self.Current
		Attention: When the laser is off a value of 0.0 is returned!
		"""
		if not self.serOpen:
			return self.current
		
		ret = self.writeAndReadAnswer('Current 0')
		if ret:
			self.current = float(ret)*1E-3 #Current returned in mW -> convert to W
			self.updateControlWindow('Laser')
			return self.current
		else:
			raise EnvironmentError, 'No answer from Laser!'
		
		
	
	
	def waitForCurrentReached(self, timeout):
		"""
		Function that waits until the desired Current level or a timeout is reached
		
		@param timeout: max. time to wait for Current reached (s)
		@type timeout: float 
		"""
		emission_reached = False
		startTime = time.time()
		while not emission_reached and (time.time()-startTime)<=timeout:
			if self.checkCurrentReached():
				self.printToLog('MPB: Time passed for reaching laser Current: ' + str(time.time()-startTime) + 's')
				emission_reached = True
				break
			else:
				time.sleep(0.05)

		return emission_reached 
	
	def checkCurrentReached(self, tol=0.05):
		"""
		Check if the actual Current corresponds to the Current that should have been set
		Returns true if yes, else false
		
		@param tol: 	tolerance up to which actual Current must correspond to
						the Current set point.
						default is 5%, same as returned from 'getloolimpc'
						(s. MPB firmware manual p. 31) for details
		@type tol: 		float
		"""
		#get current setpoint and actual Current level
		self.getLaserCurrentSet()
		self.getLaserCurrent()
		return self.current > (1-tol)*self.currentSet and self.current < (1+tol)*self.currentSet  
		
		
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
		