#***** Devices.py *****

"""This file contains classes for hardware devices that are not
positioners or cameras."""

from MicroscopyPython.Core import warning
from MicroscopyPython import NIDAQmx
import numpy as N

class HeatingElement:
	def __init__(self, dll, settings):
		"""Constructor.

		@param dll: The NIDAQ library to use; use L{NIDAQmx.nidaqDLL} to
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
		
		self.output=NIDAQmx.NIDAQmxImmediateSingleOutputTask(dll, \
			"TempTask", settings.outputDevice, \
		 	[settings.outputChannel], [[0, maxData]])
		
		#self.setTemperature(20.0)	

		
	def setTemperature(self, temperature):#, updateGUI = True):
		"""Set the Setpoint of the Temperature Controller.

		This method uses a L{NIDAQmx.NIDAQmxImmediateSingleOutputTask} to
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