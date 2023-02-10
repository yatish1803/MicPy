from MicroscopyPython import Settings, Core
from threading import Thread
from time import sleep, clock
import MicroscopyPython as M
import numpy as N
import pylab as P


class _Manager(object):
	"""Abstract super class for hardware managers.
	
	Please refer to doc string of HardwareManager."""
	
	def __init__(self):
		"""Constructor.
		
		"""
		
		# property controlWindow can be overwritten by the constructor
		# of a control GUI
		self.controlWindow = None
		self.updateGUI = True
		
		# initialize the todo-lists to empty lists:
		self.todoOften = []
		self.todoItems = {}
		self.todoOnce = []
		
		self.setProfiling(False)

	def _processTodoLists(self):
		"""Call all functions listed in todoOnce and todoOften.
		
		This function will be called repeatedly when the manager is in
		the 'on'-state. Do not call it explicitely. It will call all
		functions in the todoOnce-list and remove the items one by one.
		After that all items in the todoOften list will be looked up in
		the todoItems dictionary. If they are switched on, the
		corresponding functions are called."""
		
		# process tasks in the todoOnce-list:
		while len(self.todoOnce) > 0:
			function = self.todoOnce[0]
			function()
			# We do not pop before the function is
			# performed so that waitTodoOnceEmpty works
			# correctly.
			self.todoOnce.pop(0)
		
		# process tasks in the todoOften-list:
		for item in self.todoOften:
			# only do the task if it is switched on:
			if self.todoItems[item][1]:
				function = self.todoItems[item][0]
				function()
	
	def _processTodoListsProfiling(self):
		"""Process todo lists and record the time for every item.
		
		This method does the same as L{_processTodoLists} and
		additionally stores the time spent for every item in
		self.profilingData"""

		t1 = clock()
		
		# process tasks in the todoOnce-list:
		while len(self.todoOnce) > 0:
			function = self.todoOnce[0]
			function()
			# We do not pop before the function is
			# performed so that waitTodoOnceEmpty works
			# correctly.
			self.todoOnce.pop(0)

		t2 = clock()
		self.profilingData['todoOnce'] = t2 - t1
		t1 = t2
		
		# process tasks in the todoOften-list:
		for item in self.todoOften:
			# only do the task if it is switched on:
			if self.todoItems[item][1]:
				function = self.todoItems[item][0]
				function()
	
			t2 = clock()
			self.profilingData[item] = t2 - t1
			t1 = t2
	
	def setProfiling(self, on = True):
		"""Switch on and off profiling.
		
		This method sets self.profiling which decides if
		self._processTodoLists or self._processTodotListsProfiling is
		called in run(). When the profiling is turned on,
		self.profilingData contains information on how much time was
		spent for every item in self.todoOften.
		
		If on is True, the old profiling data is overwritten.
		
		@param on: True or False
		@type on: Bool"""
		
		if on:
			self.profilingData = {}
		self.profiling = on
	
	def plotProfileData(self, newFigure = True):
		"""Displays the recorded profiling data.
		
		This method makes a bar plot of self.profilingData.
		
		@param newFigure:	If True, a new pylab figure is created
		@type newFigure: Bool
		
		@return: The bar plot object.
		@rtype: [matplotlib.patches.Rectangle]"""
		if newFigure:
			P.figure()
		
		items = ['todoOnce']
		items.extend(self.todoOften)
		x = N.arange(len(items))
		y = [self.profilingData[item] for item in items]
		width = 0.8
		
		bar = P.bar(x, y, width = width)
		ax = P.gca()
		ax.set_xticks(x + (width/2))
		ax.set_xticklabels(items)
		P.gcf().autofmt_xdate()
		
		return bar
	
	def waitTodoOnceEmpty(self):
		"""Wait for this HardwareManager.
		
		This method returns when all of the entries in the todoOnce-list
		of this HardwareManager have been processed. It is supposed to
		be called 'from outside', for example from the shell or a
		wxWidget. That is the reason, why it calls wxApp.Yield(). This
		way, the gui will not freeze while waiting.
		
		If the manager is in the 'off' or 'stop' state, an exception is
		raised."""
		
		if not self.state == 'on':
			raise Exception, "HardwareManager.waitTodoOnceEmpty was " + \
				"called while the manager was not 'on'."
		
		while self.todoOnce:
			sleep(Settings.Managers.standardSleepTime)
			# process wx events
			# This is necessary, for example to make sure
			# that a camera window still displays recent
			# frame while this method is waiting for
			# a single Measurement of a NIDAQmx device.
			M.getApp().eventYield()
	
	def isTodoItemOn(self, item):
		"""Returns whether a todoItem is on."""
		return self.todoItems[item][1]
			
	def switchOnTodoItems(self, items, on = True):
		"""Switch on or off items of the todoOften-list.
		
		The switching is not done immediately, but is registered in the
		todoOnce-list. This way, it is made sure that the given items
		are switched on or off together.
		
		@param items: The items to be switched; each item must be listed
		in the todoItems-dictionary of this HardwareManager.
		@type items: List of strings
		
		@param on: 	True for on, False for off
		@type on:	Bool"""
		if type(items) == type(''): # single item name
			items = [items]
		for item in items:
			self.todoOnce.append(lambda item = item : \
				self._switchOnTodoItem(item, on))
	
	def _switchOnTodoItem(self, item, on = True):
		"""Switch on or off an item of the todoOften-list.
		
		This method is meant to be placed in the todoOnce-list. Do not
		call it explicitely. See L{HardwareManager.switchOnTodoItems}.
		
		@param item:	The item to be switched. It has to be listed in
		the todoItems-dictionary of this HardwareManager.
		@type item:	String
		
		@param on:	See L{HardwareManager.switchOnTodoItems}."""
		self.todoItems[item][1] = on
		self.updateControlWindow('todoItemListCtrl')
	
	def insertTodoItem(self, name, position, function, force = False):
		"""Inserts a new item to self.todoOften and self.todoItems.
		
		The inserted item is in the off state.
		
		@param name: The name to use for the task.
		@type name: String
		
		@param position: The position in the todoOften list, starting
		from zero. If position is None, the item will be appended to the list.
		@param position: Integer
		
		@param function: The function to perform for the task.
		@type function: A function without arguments."""
		
		if name in self.todoOften:
			if force:
				self.setTodoItemFunction(name, function)
			else:
				raise NameError, 'todoOften list already contains ' + \
					name
		else:
			if position == None:
				position = len(self.todoOften)
			self.todoOften.insert(position, name)
			self.setTodoItemFunction(name, function)
	
	def changeTodoItem(self, name, newPosition=False,newFunction=False,newName=False):
		"""changes an item from self.todoOften and self.todoItems.
		
		Parameters
		-------------
		name: 			string
						The current name used for the task.
		newPosition:	integer
						The new position in the todoOften list, starting
						from zero. If it is None, it won't be moved
		newFunction:	a function without arguments
						The new function to perform for the task.
						If it is None, it won't be changed
		newName:		string
						The new name of the function.
						If it is None, it won't be changed 
		"""
		if not newFunction:
			newFunction = self.todoItems.get(name)[0]
		if not newPosition:
			newPosition = self.todoOften.index(name)
		try:
			self.removeTodoItem(name)
		except:
			pass
		if not newName: 
			newName = name
		self.insertTodoItem(newName, newPosition, newFunction, force=False)
		
	
	def removeTodoItem(self, name):
		"""Removes an item from self.todoOften and self.todoItems.
		
		Parameters
		-------------
		name: 	string
				The name to used for the task.
		"""
				
		try:
			self.todoItems.pop(name)
		except:
			pass
		
		try:
			self.todoOften.remove(name)
		except:
			pass
		self.updateControlWindow('todoItemListCtrl')
				
	def setTodoItemFunction(self, item, function, on = False):
		"""Set the function for an item of the todoOften-list.
		
		This method sets the function of the todoOften-list-entry item
		to the given function.
		
		@param item:	The item that should now reference the given
		function. Must be listed in the todoItems-dictionary of this
		HardwareManager.
		@type item:	String
		
		@param function:	The function to be called when the
		corresponding item in the todoItems-dictionary is to be
		executed.
		@type function:	A function without parameters
		
		@param on: Defines wether the item should be switched on or off.
		@type on: Bool"""
		self.todoItems[item] = [function, on]
		self.updateControlWindow('todoItemListCtrl')
	
	def iterTodoOftenList(self):
		i = 0
		for item in self.todoOften:
			yield i, item, self.todoItems[item][1]
			i += 1
	
	def appendTodoOnceItem(self, function, *args, **kwargs):
		self.todoOnce.append(lambda: function(*args, **kwargs))
	
	def updateControlWindow(self, *args):
		"""Calls the update function of its GUI-controlWindow.
		
		@param *args: optional; specifies which part of the GUI to update
		@type *args: string -> list of strings"""
		if self.controlWindow and self.updateGUI and hasattr(self.controlWindow, \
			'update'):
			self.controlWindow.update(*args)

class HardwareManager(_Manager, Thread):
	"""Super class for various hardware managers.
	
	This is subclassed to form managers for different kinds of
	hardware. A HardwareManager can be in one of the states
	'on', 'off' or 'stop'. When it is in the 'on'-state, it will
	perform tasks listed in the todoOften- and todoOnce-lists.
	When it is in the 'off'-state it will wait to be switched on
	again and do nothing else. When it reaches the 'stop'-state
	it will never start working again. Switch to the 'stop'-state
	at the end of your application.
	
	A basic event management structure is implemented. When
	switching to a new state, the current todo lists will be
	performed and *then* the state will be switched.
	
	The todoOften-list contains tasks that will be done repeatedly.
	Tasks in the todoOnce-list will be only done once and then removed
	from the todoOnce-list.
	
	While the todoOnce-list contains the functions to be called
	directly, the todoOften-list contains only strings. These strings
	are used as keys for the todoItems-dictionary. This way, every
	entry in the todoOften-list has a defined name and the ordering of
	the different tasks is clear.
	
	The todoItems-dictionary contains a list of length two for every
	task. The first entry in the list is the function to be called
	when the task is to be done. The second entry is True or False. It
	decides whether the task is performed or not. This way, switching
	parts of the todoOften-list on and off is particularly easy.
	
	The idea is to build up the todoOften-list when the
	HardwareManager is instantiated and never change it. By setting
	the corresponding todoItems to the correct functions and switching
	them on and off, the behavior of the HardwareManager can be
	controlled at runtime.
	
	Warning: Placing wx-commands in todo-lists can be dangerous.
	When changing state, the HardwareManager will wait until they
	are processed. When setState is called from a wx-shell this
	will never happen, because the shell blocks the wx-MainLoop
	until the setState-command is finished. This will cause the 
	application to freeze.
	
	A HardwareManager is a Thread, so it has to be
	start() -ed."""
	
	def __init__(self):
		_Manager.__init__(self)
		Thread.__init__(self)
		
		# These states are allowed.
		self.states = ['off', 'on', 'stop']
		
		# Now the state is 'off', but as soon as possible,
		# let's change to the 'on'-state.
		self.state = 'off'
		self.nextState = 'on'
	
	def run(self):
		"""Method that performs tasks and handles events.
		
		This method does all the task-performing and event-
		handling.
		
		Do not call this method explicitely. Call start()
		instead."""
		while self.nextState != 'stop':
			if self.nextState == 'on':
				self.state = 'on'
				try:
					if self.profiling:
						self._processTodoListsProfiling()
					else:
						self._processTodoLists()
				except:
					Core.warning("HardwareManager: an error occured;" + \
						"switching to the off-state.")
					Core.logError()
					# switch to off-state:
					self.nextState = 'off'
					
			elif self.nextState == 'off':
				self.state = 'off'
				sleep(Settings.Managers.standardSleepTime)
		
		# When this point is reached, the thread can never
		# return to the 'on'- or 'off'-state.
		self.state = 'stop'
	
	def setState(self, state, waitForStateReached = True, timeOut = None):
		"""Change the state of this HardwareManager.
		
		@param state: next state to go into; can be 'on', 'off', or 
		'stop'.
		@type state: String
		
		@param waitForStateReached: when set to False, this method will 
			return immediately; when set to True, this method will return
			when the desired state is reached.
		@type waitForStateReached:	Bool
		@param timeOut: after timout has passed, return anyway, else we may run
			into an infinite loop (unit: sec)
		@type timeOut: float
		"""
		
		if state not in self.states:
			Core.warning('HardwareManager: ' + \
				'Warning, state not supported')
			return
		# else:
		self.nextState = state
		
		if waitForStateReached:
			if timeOut == None:
				while(self.state != state):
					sleep(Settings.Managers.standardSleepTime)
					# process wx events
					# This is necessary, for example to make sure
					# that a camera window still displays recent
					# frame while this method is waiting for
					# a single Measurement of a NIDAQmx device.
					M.getApp().eventYield()
			else:
				startTime = clock()
				while( self.state != state and (clock()-startTime)<=timeOut ):
					sleep(Settings.Managers.standardSleepTime)
					# process wx events
					# This is necessary, for example to make sure
					# that a camera window still displays recent
					# frame while this method is waiting for
					# a single Measurement of a NIDAQmx device.
					M.getApp().eventYield()
	