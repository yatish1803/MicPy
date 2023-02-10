#***** LaserCobolt.py *****

""" This file contains a class to control the Obis (Coherent) Lasers via RS232 Commands"""

import serial
import time


class Obis(object):
	"""
	A small class for controlling the Obis lasers via RS232 Commands.
	Allows to:
	* switch the laser on/off
	* get and set the current power level
	* send arbitrary commands via the write() - command
	* this class has to be extended if analog or digital modulation is needed 
		"""
		
	def __init__(self, settings = 0, logWindow = 0):
		
		self.logWindow = logWindow
		
		self.port = settings.port
		self.baud = settings.baud
		self.minPower = settings.minPower
		self.maxPower = settings.maxPower
		
		self.ser 		= 0 # serial object
		self.serOpen 	= False # set to True after open() 
		
		self.state 		= 0 #laser on/off? 0=off, 1=on
		self.powerSet	= 0 # power set by 'p' command
		self.power 		= 0 # actual output power
		
		self.timeout 	= 1.5 # timeout to wait for an answer from the laser (s)
				
		#controlWindow and GUI handling
		self.controlWindow = None
		self.updateGUI = True
		
		
 	def __del__(self):
 		"""destructor"""
 		self.close()
 			
 	def open(self):
 		"""
 		Initialize the serial port, turn the laser off and check the actual power
 		"""
 		
 		if not self.serOpen: 
 			self.ser = serial.Serial(port=self.port, baudrate=self.baud, writeTimeout=self.timeout)
 			self.serOpen = self.ser.isOpen()
  			self.setLaserOff()
  			self.getLaserPower()
  			self.poerSet=self.power
 			
  		self.updateControlWindow('Laser')
 		
 	def close(self):
 		"""
# 		Switch off the laser and close the serial port.
# 		"""
 		if self.serOpen:
 			self.setLaserOff()
 			
 			self.ser.close()
 			self.serOpen = self.ser.isOpen()
 			
 		self.updateControlWindow('Laser')
 		
 	def setLaserOn(self):
 		"""
 		Turn laser on and store new laser sate in self.state.
 		"""
 		self.sentCommand('SOURce:AM:STATe ON')
 		stateTemp=self.sentQuery('SOURce:AM:STATe?')
 		if stateTemp=='ON':
 			self.state=1
 		else:
 			self.state=0
 		
 		self.updateControlWindow('Laser')

	def setLaserOff(self):
 		"""
 		Turn laser off and store new laser sate in self.state.
 		"""
 		self.sentCommand('SOURce:AM:STATe OFF')
 		self.state=self.sentQuery('SOURce:AM:STATe?')
 		
 		self.updateControlWindow('Laser')
 		
 	def getLaserState(self):
 		"""
 		get state of laser and store new laser sate in self.state and return it.
 		"""
 		self.state=self.sentQuery('SOURce:AM:STATe?')
 		return self.state
 	
 		self.updateControlWindow('Laser')
	
	def getLaserPower(self):
 		"""
 		get laser power and store new laser power in self.power and return it. Unit: W
 		"""
 		self.power=float(self.sentQuery('SOURce:POWer:LEVel:IMMediate:AMPLitude?'))
 		return self.power
 	
 		self.updateControlWindow('Laser')

 	def setLaserPower(self, power):
 		"""
 		set laser power according to power (double) and store new laser power in self.power and the set value in self.powerSet. Unit: W
 		"""
 		if power < self.minPower or power > self.maxPower:
			raise ValueError, 'Laser power to be set is out of range -> abort operation.'
 			
 		self.powerSet=power
 		self.sentCommand('SOURce:POWer:LEVel:IMMediate:AMPLitude ' + str(power))
 		self.power=float(self.sentQuery('SOURce:POWer:LEVel:IMMediate:AMPLitude?'))
 		 	
 		self.updateControlWindow('Laser')
	
	def sentCommand(self, command):
 		"""
 		Sent a command to the laser according to 'command'
 		"""
 		
 		if self.serOpen:		
 			self.ser.write(command + '\r\n')
 		 	#wait until answer is ready - sometimes this takes a bit...
			startTime = time.time()
			while self.ser.inWaiting() == 0 and (time.time()-startTime)<=self.timeout:
				time.sleep(0.05)
			
 			if self.ser.inWaiting() != 0:	#check if there is anything to be read
 				handshake = self.ser.readline() #get the handshake 	
 			else:
 				handshake = 'noHandshake\r\n'	 	
 			if handshake[:-2] == 'OK':
 			 	return 
 			else:
 				self.error=handshake[:-2]
 			 	raise EnvironmentError, 'Error detected: ' + self.error
 		else:
 			raise EnvironmentError, 'Serial port not open!'
	
 	def sentQuery(self, query):
 		"""
 		Sent a query to the laser according to 'query'
 		"""
 		
 		if self.serOpen:		
 			self.ser.write(query + '\r\n')
 		 	#wait until answer is ready - sometimes this takes a bit...
			startTime = time.time()
			while self.ser.inWaiting() == 0 and (time.time()-startTime)<=self.timeout:
				time.sleep(0.05)
			if self.ser.inWaiting() != 0:	#check if there is anything to be read
 				answer = self.ser.readline()  #get the answer according to query  	
 			else:
 				answer = 'noAnswer\r\n'	
 			if self.ser.inWaiting() != 0:	#check if there is anything to be read
 				handshake = self.ser.readline() #get the handshake 	
 			else:
 				handshake = 'noHandshake\r\n'		 	
 			if handshake[:-2] == 'OK':
 			 	return answer[:-2]
 			else:
 				self.error=answer[:-2] + ' ' + handshake[:-2] 
 			 	raise EnvironmentError, 'Error detected: '  + self.error
 		else:
 			raise EnvironmentError, 'Serial port not open!'
						
	
 	def updateControlWindow(self, *args):
 		"""Calls the update function of its GUI-controlWindow.
 		
 		@param *args: optional; specifies which part of the GUI to update
 		@type *args: string -> list of strings"""
 		if self.controlWindow and self.updateGUI and \
 		  hasattr(self.controlWindow, 'update'):
 			self.controlWindow.update(*args)