# -*- coding:utf-8 -*-
"""
Created on Jul 5, 2010

@author: psim
"""
import thread
#import threading 
	
class CallBackManager:
	def __init__(self,threads = [[]]):
		"""
		@param threads:
		in threads is a list of lists of functionpointers
		to functions with arguments :
		(group, groupItem,_threadFinished,_threadTerminated)
		_threadFinished and _threadTerminated are functions
		they have to return:
		_threadFinished(group, groupItem) or
		_threadTerminated(group, groupItem) for termination
		
		after one ThreadGroup is terminated, it is removed and the 
		CallBackManager proceeds with the following group
		
		"""
		self.threads = threads
		self.group = 0
		
		self.numbGroups = len(self.threads)
		self.groupItemsFinished = 0
		self.groupItemsStarted = 0
		self.lock0 = thread.allocate_lock()
		self.lock1 = thread.allocate_lock()
		#self.lock0 = threading.Lock()
		#self.lock1 = threading.Lock()
		self.__threadFinished 	= 0
		self.__threadTerminated 	= 0
		self.__group  = 0
		self.__groupItem = 0
	
	
	def _threadFinished(self,group,groupItem):
		self.lock0.acquire()
		self.groupItemsFinished += 1
		""" if all functions of a group return the status finished,
		the whole group is processed and we can proceed with the next group
		with group we mean one element of the array threads, which itself can be a list of functions
		that will be processed parallely (the functions are started one after the other,
		but can and will be processed in parallel threads)"""
		if self.groupItemsFinished >= self.groupItemsStarted:
			self.groupItemsStarted = 0
			self.groupItemsFinished = 0
			self.lock0.release()
			self._startFuncs()
			return
		
		else:
			self.lock0.release()
			return
		
	
	
	def _threadTerminated(self,group,groupItem):
		""" if one function(= group item!!) calls _threadTerminated, the group that 
		contains this function  will be processed as usual, after this group is finished
		all following groups will NOT be processed -> the thread will be killed"""
		self.lock0.acquire() 
		#self.threads[group][groupItem] = 0
		self.stop()
		self.groupItemsFinished += 1
		if self.groupItemsFinished >= self.groupItemsStarted:
			self.groupItemsStarted = 0
			self.groupItemsFinished = 0
			self.lock0.release()
			self._startFuncs()
		else:
			self.lock0.release()
		
		"""self.lock0.acquire() 
		self.threads[group][groupItem] = 0
		self.groupItemsFinished += 1
		if self.groupItemsFinished >= self.groupItemsStarted:
			self.groupItemsStarted = 0
			self.groupItemsFinished = 0
			self.lock0.release()
			self._startFuncs()
		else:
			self.lock0.release()"""
		
	#call from outside of object in order to stop further processing of 'threads' list
	#but wait unit processing of current group is done ( see _threadTerminated() )
	def stop(self):
		self.numbGroups = 0
		self.group = 0
	
	def pause(self):
		self.numbGroups = 0
	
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
		
	def removeGroupItem(self,group,groupItem):
		#to avoid removing groups during the group StartingFunction
		self.lock1.acquire()
		
		try:
			self.threads[group][groupItem] = 0
			self.lock1.release()
			return
		except:
			self.lock1.release()
			return
		
	##	 def removeGroup(self,group):
	##		 try:
	##			 self.threads[group] = 0
	##		 except:
	##			 return
	
	
	def _startFuncs(self):
		self.lock1.acquire()
		itemsToPop =[]
		if (self.numbGroups):
			for item in range(len(self.threads[self.group])):
				if (self.threads[self.group][item]):
					
					thread.start_new_thread(\
							self.threads[self.group][item],\
							(self.group,item,self._threadFinished,\
							 self._threadTerminated))
					"""
					threading.Thread(\
							target=self.threads[self.group][item],\
							args=(self.group,item,self._threadFinished,\
							 self._threadTerminated)).start()
					"""
					self.groupItemsStarted  += 1
					#For debug purposes:
					#print "Start: " +  str(self.threads[self.group][item])
				else:
					itemsToPop.append(item)
			
			#removes terminated threads from the thread-list
			#but isn't used anymore (10.12.10), removeGroupItem isn't called anymore and 
			#after a thread is terminated it doens't erase itself out of the group list
			itemsToPop.reverse()
			for popIndx in itemsToPop:
				self.threads[self.group].pop(popIndx)
			
			#not used a.t.m. (see above)
			
			#then kill the group from the threadlist in case it is empty
			if len(self.threads[self.group])==0:
				self.threads.pop(self.group)			
				self.numbGroups = len(self.threads)
				self.lock1.release()
				self._startFuncs()
				return
			else:	#prepare the processing of the next group. This will happen if a group is not terminated...
				self.group +=1 
				if self.group >= self.numbGroups:
					self.group = 0
				self.lock1.release()
				
				
		else:
			self.lock1.release()
			if self.__threadFinished:
				self.__threadFinished(self.__group,self.__groupItem)
		