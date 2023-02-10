from HardwareManager import _Manager
import wx

class WxTimedManager(_Manager):
	"""Manager whose todoList is processed after a trigger signal of a 
	wx timer."""
	
	def __init__(self):
		"""WxTimedManager.
		
		@param timeIntervall: Trigger interval in milliseconds."""
		_Manager.__init__(self)
		self.timer = wx.Timer()
		self.timer.Bind(wx.EVT_TIMER, self._processEvent, \
			id = self.timer.GetId())
		self.setTiming()
	
	def __del__(self):
		self.stop()
	
	def _processEvent(self, evt):
		self._processTodoLists()
			
	def start(self):
		"""Starts the timer."""
		self.timer.Start(milliseconds = self.milliseconds)
	
	def stop(self):
		"""Stops the timer."""
		self.timer.Stop()
	
	def setTiming(self, milliseconds = 50):
		"""Sets the interval in which todoList is processed.
		
		@param milliseconds: Trigger interval in milliseconds"""
		self.milliseconds = milliseconds
		if self.timer.IsRunning():
			self.timer.Stop()
			self.timer.Start(milliseconds = milliseconds)
