#***** Devices.py *****

"""This file contains classes for hardware devices that are not
positioners or cameras."""

from MicroscopyPython.Core import warning
import serial
	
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