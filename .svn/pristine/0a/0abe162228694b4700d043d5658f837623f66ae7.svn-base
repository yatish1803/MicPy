#***** TemperatureManager.py *****

# python libraries:
import numpy as N
from time import sleep

# MicPy imports: 
import MicroscopyPython as M

from HardwareManager import HardwareManager

class TemperatureManager(HardwareManager):
	def __init__(self, sensor):
		"""Constructor.
		
		@param sensor: Temperaure sensor controlled by this 
		TemperatureManager instance."""
		HardwareManager.__init__(self)
		self.sensor = sensor
		
		self.todoOften = [
			'streamTemperature',
			'wait']
		
		self.todoItems = {
			'streamTemperature': [self._streamTemperature, False],
			'wait': [self._wait, False]}
		
	def _streamTemperature(self):
		if self.streamDuration > 0 and M.getApp().getTime() > \
		 self.streamStartTime + self.streamDuration:
			self.stopStream()
		else:
			data = [M.getApp().getTime()]
			data.extend(self.sensor.getTemperature())
#			data.tofile(self.streamFile)
			self.streamList.append(data)				
	
	def _wait(self):
		sleep(self.streamInterval)
	
#	def startStream(self, fileName, streamInterval, \
#		streamDuration = 0):
#		self.streamFile = M.getApp().openCheckOverwrite( \
#			fileName + '.pkl', 'wb')
	def startStream(self, streamInterval, streamDuration = 0):
		self.streamList = []
		self.streamStartTime = M.getApp().getTime()
		self.streamInterval = streamInterval
		self.streamDuration = streamDuration
		self.switchOnTodoItems(['streamTemperature', 'wait'], \
			on = True)
	
	def stopStream(self):
		self.switchOnTodoItems(['streamTemperature', 'wait'], \
			on = False)
#		self.todoOnce.append(self.streamFile.close)
		self.streamList = N.array(self.streamList)