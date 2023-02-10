'''
Created on 31.05.2016

@author: Anjan

Should install crcmod1.7 package to use the crc16bit checksum
 you can find it under \\132.230.182.71\Shared\Software\Programming\crcmod-1.7
 or https://pypi.python.org/pypi/crcmod
 for installation and documentation follow this link http://crcmod.sourceforge.net/
'''
import serial
import time
from MicroscopyPython.Core import info, warning,error
import binascii
import crcmod.crcmod


class OptotuneEL1030C(object):
	"""
	A small class for controlling the ETL by commands.
	Allows to:
	* opening the serial port
	* set current
	* set focal length (only integer is implemented)
	* set focal Power
	* Select different modes like sine, triangular or square
	* select upper and lower current limits for the above modes and their frequencies
	* set/view the gain (0-5) for the maintaining the focal length due to temperature drifts
	* set the maximum and minimum temperature for maintaining focal length
	* get lens temperature
	* send arbitrary commands via the write() - command
		"""
		
	def __init__(self, settings = 0, logWindow = 0):
		

		self.port = settings.port
		self.baud = settings.baud
		self.ser 		= 0 # serial object
		self.serOpen 	= False # set to True after open() 
		self.timeout 	= 1.5 # timeout to wait for an answer from the laser (s)
		
	
	
		
	def open(self):
		"""
		Initialize the serial port, and opens it
		"""
		if not self.serOpen: 
			self.ser = serial.Serial(port=self.port, baudrate=self.baud, writeTimeout=self.timeout)
			self.serOpen = self.ser.isOpen()
			self.Isready()
			self.setMode('C')
			return 0
#		self.Isready()
#		self.setMode('C')	
		
	def close(self):
		"""
		Close the serial port.
		"""
		self.setCurrent(0)
		
		if self.serOpen:	
			self.ser.close()
			self.serOpen = self.ser.isOpen()
			
#		self.updateControlWindow('Laser')		
			
	def Isready(self):
		"""
		Reset the buffers and to check the communication with the Lens driver
		"""
		if self.serOpen:
			print(self.send('Start'))
		else:
			raise EnvironmentError, 'Serial port not open!'	
			
				
	def send(self, command):
		''' Actual send function to write into the serial port and return the received data'''
		if self.serOpen:
			self.retval = self.ser.write(command)	#add carriage return to command		
			startTime = time.time()
#			while self.ser.inWaiting() == 0 and (time.time()-startTime)<=self.timeout:
#				time.sleep(0.05)
			
			if self.ser.inWaiting() != 0:
				ret = self.ser.readline()
#				self.Errorcodes(ret)	
#				print(ret)
#				print(ret.encode('hex'))
				return ret[:-2]	
			else:
				return 0
		else:
			raise EnvironmentError, 'Serial port not open!'	
		
	'''
	**************************************************************
	'''	
	
	def crcsend(self, crctextin):
		''' this function adds the crc16 bits to input string in the following order 'input string' + 'Low CRC byte' + 'High CRC byte' '''
		crcfun = crcmod.mkCrcFun(0x18005, initCrc=0x0000)
		self.temp = crcfun(crctextin)
		highcrc= chr((self.temp>>8) & 0xff)
		lowcrc= chr((self.temp) & 0xff)
		self.datasend= crctextin + lowcrc + highcrc
		ret = self.send(self.datasend)	
		return ret
				
			
	def setCurrent(self, current):
		'''
		Maximum current is 293
		The negative current is allowed, however its not sure how it could work.
		'''
		if current >= (-293) and current <= 293 :
			self.setMode('D')
			Xvalue = int(round(current*4096.0/293, 0))
			high= chr((Xvalue>>8) & 0xff)
			low= chr((Xvalue) & 0xff)
			crcin= 'Aw' + high + low
			ret = self.crcsend(crcin)
		else:
			raise EnvironmentError, 'Current out of Range!'				

	def setFocus(self, focus):
		''' 
		Sets the focal length of the ETL
		The allowed focal lengths range : 
		 290mm to infinity
		-670mm to -infinity
		'''
		self.power = float(1000.0/focus)
		self.setPower(self.power)
		
			
	def setPower(self, power):
		''' 
		The mode has be set as Controlled mode to use this function. 
		The upper and lower temperature (setTemplimit) has to be set to calibrate or compensate for the drift caused due to temperature change of the lens.
		This program sets the Refractive Power of the lens and maintains it
		'''
#		self.power = power
		if power >=(-1.5) and power <= 3.5:
			Xvalue = int(round(((power+5)*200), 0))
#			self.setMode('C')
			high= chr((Xvalue>>8) & 0xff)
			low= chr((Xvalue) & 0xff)
			crcin= 'PwDA' + high + low + chr(0) + chr(0)
			ret = self.crcsend(crcin)
		else:
			raise EnvironmentError, 'Power Out of range!'
			
		
		
	def setMode(self, mode):
		''' 
		This selects the possible modes of operation of the ETL
		S - Sinusoidal signal
		Q - Square signal
		D - DC signal
		T - Triangular signal
		C - Controlled mode
		'''
		if mode == 'S' or 'Q' or 'D' or 'T' or 'C':
			crcin = 'Mw' + mode + 'A'
			ret = self.crcsend(crcin)	
		else :
			raise EnvironmentError, 'Invalid Mode'	
		
		
	def setFrequency(self, freq):
		''' To select the frequency of the signal'''
		if freq > 0 and freq <= 1000:
			ret = self.setProperty('F', freq)	
		else :
			raise EnvironmentError, 'Invalid Frequency!'
			
			
	def setUplimit(self, upper):
		''' Selects Upper limit for the current swing'''
		if upper >(-293) and upper < 293 :
			ret = self.setProperty('U', upper)
		else :	
			raise EnvironmentError, 'Invalid Upper Limit'
	
	
	def setLowlimit(self, lower):
		''' Selects Lower limit for the current swing. It should be lower than the Upper limit set. 
		However this function does not verify that and hence it would return wrong results if the lower limit is above upper limit '''
		if lower >(-293) and lower < 293 :
			ret = self.setProperty('L', lower)
		else :	
			raise EnvironmentError, 'Invalid Lower Limit'
		
		
		
	def setProperty(self, property, value):
		if property == 'F':
			freq = value *1000
			byte1= chr((freq>>24) & 0xff)
			byte2= chr((freq>>16) & 0xff)
			byte3= chr((freq>>8) & 0xff)
			byte4= chr((freq) & 0xff)
			crcin= 'PwFA' + byte1 + byte2+ byte3+ byte4
			ret = self.crcsend(crcin)
			
		elif property == 'U':
			upper = value*4096/293
			high= chr((upper>>8) & 0xff)
			low= chr(upper & 0xff)
			crcin= 'PwUA' + high + low + chr(0) + chr(0)
			ret = self.crcsend(crcin)			
			
		elif property == 'L':
			lower = value
			high= chr((lower>>8) & 0xff)
			low= chr((lower) & 0xff)
			crcin= 'PwLA' + high + low + chr(0) + chr(0)
			ret = self.crcsend(crcin)
								
		else :
			raise EnvironmentError, 'Invalid Property'	
			
	def setGain(self, gain):
		''' This sets the gain with which the  drift in the refractive power due to temperature shift is compensated
		    The valid values are 0-5
		'''
		if gain >= 0 and gain <=5 :
			self.gain= gain*100
			hgain=chr((self.gain>>8) & 0xff)
			lgain=chr((self.gain) & 0xff)
			crcin='Ow'+	hgain + lgain
			ret = self.crcsend(crcin)
		else :
			raise EnvironmentError, 'Invalid gain'			
		
	def getGain(self):
		crcin = 'Or' + chr(0) + chr(0)
		ret = self.crcsend(crcin)	
		received = int((ret.encode('hex'))[4:8],16)
		gain= received /100
		print(gain)
		
	def setTemplimit(self, max, min):
		hmax= chr((max>>8) & 0xff)
		lmax= chr(max & 0xff)
		hmin= chr((min>>8) & 0xff)
		lmin= chr(min & 0xff)		
		crcin= 'PwTA' + hmax + lmax + hmin + lmin
		ret = self.crcsend(crcin)	
		maxpower = int((ret.encode('hex'))[6:10],16)
		if maxpower >= 32768:
			maxpower = (maxpower - 65536)
		minpower = int((ret.encode('hex'))[10:14],16)
		if minpower >= 32768:
			minpower = (minpower - 65536)	
		maxpower = (maxpower /200)-5
		minpower = (minpower /200)-5	
		print('Maximum Power = ' + str(maxpower) + '\n' + 'Minimum Power = ' + str(minpower))		
	
	def getTemplimit(self):
		''' Does not work yet. Usage is not recommonded'''
		crcin = 'PrTA'+chr(0) + chr(0) + chr(0) + chr(0)
		ret = self.crcsend(crcin)
		maxtemp = int((ret.encode('hex'))[4:8],16)
		if maxtemp >= 32768:
			maxtemp = (maxtemp - 65536)/16
		mintemp = int((ret.encode('hex'))[8:12],16)
		if mintemp >= 32768:
			mintemp = (mintemp - 65536)/16		
		print('Maximum Temp = ' + str(maxtemp) + '\n' + 'Minimum Temp = ' + str(mintemp))
				
	def getTemp(self):	
		''' 
		To get the temperature of the lens in C
		'''
		crcin='TCA'
		ret = self.crcsend(crcin)		
		received = int((ret.encode('hex'))[6:10],16)
		temp= received * 0.0625
		print('temp' + 'C')
		
	def Errorcodes(self, code):
		''' This checks the error commands for the possible cause'''
		self.code=code
		byte1=code[:1]
		byte2=code.encode('hex')[2:4]
		if byte1 == 'E':
			print('Error in the command!!')
			if byte2 == '01' :
				print('1 - CRC failed')
			elif byte2 == '02':
				print('2 - Command not available in firmware type')	
			elif byte2 == '03':
				print('3 - Command not recognized')	
			elif byte2 == '04':
				print('4 - Lens is not compatible with firmware')	
			else:
				print('Unknown Error')									
		else:
			return 0
				
			
	def test(self, input):
		''' Dummy function used for testing'''
		print(input)
		print('success')
		xmodem_crc_func = crcmod.mkCrcFun(0x18005, initCrc=0x0000)
		print(hex(xmodem_crc_func(input)))
				
				