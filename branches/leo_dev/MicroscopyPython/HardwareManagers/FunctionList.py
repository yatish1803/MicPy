#***** FunctionList.py *****

import types
from MicroscopyPython import Core

class FunctionList:
	"""Class to store a list of functions.
	
	This class holds a list of functions that are executed one after
	the other, when next() is called. The FunctionList stores the index
	of the current function to be executed."""
	def __init__(self, *funcs):
		"""Constructor."""
		self.items = []
		self.descriptions = []
		self.index = 0
		
		for func in funcs:
			self.append(func)
	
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
		@type description: String
		"""
		if function:
			self.items.append(function)
			self.descriptions.append(description)


class FuncList(object):
	def __init__(self, *funcs):
		"""This is a light-weight list of function. It is especially useful 
		for passing it as a post processing function to a HardwareManger. 
		It can be initialized with 'None' as a default argument.
		
			funcList = FuncList(None)
		
		Functions can be appended either as tuples
		
			funcList.append((f1, argument1, ..., keyword1=..., ...), 
				(f2, argument1, ..., keyword1=..., ...))
		
		or as functions
		
			funcList.append(f1, f2, ...)
			
		or another FuncList object
		
			funcList.append(funcList1, funcList2, ...)
			
		These options are also available for initialization. The list can be 
		executed (one function after another) with
		
			funcList()
			
		"""
		self.functions = []
		
		self.append(*funcs)
	
	def appendFunction(self, func, *args, **kw):
		if func:
			self.functions.append(lambda: func(*args, **kw))
	
	def append(self, *funcs):
		for item in funcs:
			if type(item) == types.TupleType:
				self.appendFunction(*item)
			elif type(item) == FuncList:
				self.append(*item.functions)
			else:
				self.appendFunction(item)
	
	def __call__(self):
		for f in self.functions:
			f()