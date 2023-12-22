#***** Devices.py *****

"""This file contains classes for hardware devices that are not
positioners or cameras."""

from MicroscopyPython.Core import info, warning
import serial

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
			warning('Could not open Filter wheel')

	def close(self):
		self.port.close()
		
	def reset(self):
		self.port.write('F:RESETWHL\r')
	
	def setPosition(self, position):
		if position in range(8):
			self.port.write('F:GOTOPOS' + str(position) + '\r')
		else:
			info('ValueError: Choose valid position!')
	
	def turnClockwise(self):
		self.port.write('F:GOCW_BY1\r')

	def turnCounterClockwise(self):
		self.port.write('F:GOCCWBY1\r')
		