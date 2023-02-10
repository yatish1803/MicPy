# -*- coding:utf-8 -*-
"""
Created on 21 4, 2011

@author: cgk
"""
import threading 
	
class CallBackManager:
	def __init__(self,threads = [[]]):
		"""
		@param threads:
		in threads is a list of lists of function pointers
		all functions have the same arguments :
			(group, groupItem,_threadFinished,_threadTerminated)
		
		_threadFinished and _threadTerminated are again function pointers
		they have to return:
		_threadFinished(group, groupItem) or
		_threadTerminated(group, groupItem) for termination		
		"""
		
		self.threads = threads
		self.group = 0
		
		self.numbGroups = len(self.threads)
		
		#Flags
		#self.EndGroup = False
		self.StopCBMgr = False 
		
		self.groupItemsFinished = 0
		self.groupItemsStarted = 0
		
		self.lock1 = threading.Lock()
		
		#needed in case this callback manager is itself part of another callback manager
		self.__threadFinished 	= 0
		self.__threadTerminated 	= 0
		self.__group  = 0
		self.__groupItem = 0
	
	
	def _threadFinished(self,group,groupItem):
		#kept for compatibility with CallbackManager I (psims version)
		pass
	
	
	def _threadTerminated(self,group,groupItem):
		""" if one function(= group item!!) calls _threadTerminated, the group that 
		contains this function  will be processed as usual, after this group is finished
		all following groups will NOT be processed -> the Callbackmanager will end itself
		"""
		self.StopCBMgr = True
		
		
	def stop(self):
		""" call from outside of object in order to stop further processing of 'threads' list
			but wait unit processing of current group is done ( see _threadTerminated() )
		"""
		self.StopCBMgr = True
	
	
	""" should be called if a callback manager is started directly out of the measure function """
	def start(self):
		self.__threadFinished = 0
		self.__threadTerminated = 0
		self.__group = 0
		self.__groupItem = 0
		self.numbGroups = len(self.threads)
		self._startFuncs()


	""" start function execution if the callback manager is part of another callback manager group, i.e.
	if a callback manager is started from within another call back manager """
	def _cb_start(self,group,groupItem,_threadFinished,_threadTerminated):
		self.__threadFinished = _threadFinished
		self.__threadTerminated = _threadTerminated
		self.__group = group
		self.__groupItem = groupItem
		self.numbGroups = len(self.threads)
		self._startFuncs()
	
	
	def _startFuncs(self):
		
		self.lock1.acquire()
		
		#List of threads that will be filled by the functions(=items, see below)  within one group
		threadList = []
		self.StopCBMgr = False
		
		if (self.numbGroups):
			
			#Process the function groups one after the other in an infinite loop until one group member calls _threadTerminated 
			#there the Flag self.StopCBMgr is set to true and the Callback Manager kills itself
			while not self.StopCBMgr:
			
				for group in range(self.numbGroups):
					self.group = group
					
					#create all threads to execute within one group
					for item in range(len(self.threads[group])):
						if (self.threads[group][item]):
							threadList.append( threading.Thread(\
								target=self.threads[group][item],\
								args=(group,item,self._threadFinished,\
								 self._threadTerminated)) )
					
					#start all threads
					for thr in threadList:
						thr.start()
						self.groupItemsStarted += 1
					
					#wait for each thread in the group to be finished
					for thr in threadList:
						thr.join()
					
					#if all threads returned reset groupItemsStarted
					self.groupItemsStarted = 0
					threadList = []
		
		self.lock1.release()
		if self.__threadFinished:
			self.__threadFinished(self.__group,self.__groupItem)
		