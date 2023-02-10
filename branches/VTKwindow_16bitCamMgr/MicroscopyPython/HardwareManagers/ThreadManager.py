import threading

class ThreadManager(object):
	def __init__(self):
		self.items = {}
	
	def __del__(self):
		self.killAllItemThreads()
		
	def addItem(self, item):
		self.items[item.name] = item
		newThread = ItemThread(item, self)
		newThread.start()
	
	def addItemByParams(self, name, enable=True, waitFor=[], function=None, \
		args=(), kwargs={}):
		self.addItem(Item(name, enable, waitFor, function, args, kwargs))
	
	def removeItem(self, name):
		self.items[name]._kill()
		del self.items[name]
	
	def enableItem(self, name, enable=True):
		self.items[name].enable = enable
	
	def setWaitFor(self, name, waitFor):
		"""@param waitFor: list of Strings"""
		self.items[name].waitFor = waitFor
	
	def killAllItemThreads(self):
		for item in self.items.itervalues():
			item.thread._kill()

class Item(object):
	def __init__(self, name, enable=True, waitFor=[], function=None, \
		args=(), kwargs={}):
		"""Item for ThreadManager.
		
		@type name: Sting
		@param waitFor: names of items this newly created item has to wait for
		being completed."""
		self.name = name
		self.enable = enable
		self.waitFor = waitFor
		self.function = function
		self.args = args
		self.kwargs = kwargs
		self.thread = None
		self.finished = threading.Event()
	
	def __repr__(self):
		try:
			alive = str(self.thread.isAlive())
		except:
			alive = 'Not started yet'
		try:
			funcName = self.function.func_name
		except:
			funcName = 'None'
		return 'Item: ' + repr(self.name) +'\n' + \
			'\tWaits for: ' + repr(self.waitFor) + '\n' + \
			'\tExecutes: ' + funcName + '\n' + \
			'\tThread alive: ' + alive + '\n'

class ItemThread(threading.Thread):
	def __init__(self, item, manager):
		threading.Thread.__init__(self)
		self.item = item
		self.manager = manager
		self.item.thread = self
		self.kill = threading.Event()
	
	def _kill(self):
		self.kill.set()
		
	def run(self):
		while not self.kill.is_set():
			try:
				finishedList = [self.manager.items[waitForItem].finished for \
					waitForItem in self.item.waitFor]
			except:
				# not all items this item depends on are added yet
				finishedList = None
			if finishedList != None and self.item.enable:
				# wait for all relevant items to finish
				for f in finishedList:
					f.wait(timeout=5)
				# clear those items' finish events
				for f in finishedList:
					f.clear()
				self.item.function(*self.item.args, **self.item.kwargs)
				self.item.finished.set()