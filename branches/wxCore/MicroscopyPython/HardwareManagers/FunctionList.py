#***** FunctionList.py *****

# MicPy imports:
from MicroscopyPython import Core

class FunctionList:
	"""Class to store a list of functions.
	
	This class holds a list of functions that are executed one after
	the other, when next() is called. The FunctionList stores the index
	of the current function to be executed."""
	def __init__(self):
		"""Constructor."""
		self.items = []
		self.descriptions = []
		self.index = 0
	
	def next(self):
		"""Calls the next function on the list.
		
		This method uses self.index to find the next function on the
		list. Then this function is called.
		
		self.index is incremented, except if the end of the list is
		reached."""
		try:	
			text = self.descriptions[self.index]
			Core.info(str(self.index) + ' ' + text)
			self.items[self.index]()
			self.index += 1
		except IndexError:
			Core.info('FunctionList: Reached end')
	
	def append(self, function, description = 'item'):
		"""Append a function to the list of functions.
		
		@param function: The function to be stored.
		@type function: A function without arguments.
		
		@param description: A description of the function. This will be
		logged when the function is called.
		@type description: String"""
		
		self.items.append(function)
		self.descriptions.append(description)