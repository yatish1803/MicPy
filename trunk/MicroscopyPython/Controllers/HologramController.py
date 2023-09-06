from External.handythread import applyParallel
from MicroscopyPython import Holograms
from MicroscopyPython.Displays.Direct2dWindow import numpyArrayToBitmap
from time import sleep, clock
import MicroscopyPython as M
import numpy as N
import pylab as P
import threading
import inspect
import types
from MicroscopyPython.Core import info

class DisplayThread(threading.Thread):
	def __init__(self, controller, hologramName, waitFor, count, indices, \
		startIndex, callbackFunc):
		threading.Thread.__init__(self)
		self.controller = controller
		self.hologramName = hologramName
		self.waitFor = waitFor
		self.count = count
		self.indices = indices
		self.startIndex = startIndex
		self.callbackFunc = callbackFunc
		self.toBeStopped = False
		self.index = None
	
	def run(self):
		iterations = 0
		start = self.startIndex
		while ((iterations < self.count) or (self.count < 0)):
			if self.toBeStopped:
				break
#			time_before_loop=clock()
			for self.index in self.indices[start:]:
				if self.toBeStopped:
					break
				self.controller.displayHologram(self.hologramName, self.index, \
					self.waitFor)
				try:
					if self.callbackFunc != None:
						self.callbackFunc()
#						info('hologram displayed at '+str((clock()-time_before_loop)*1e3) + ' ms')
				except RuntimeError:
					print(RuntimeError)
			iterations += 1
			start = 0
	
	def stop(self):
		self.toBeStopped = True

class HologramController:
	"""The HologramController class combines a dictionary of holograms 
	with a display window.""" 
	
	def __init__(self, slmWindow, cameraManager=None):
		"""Constructor.
		
		@param slmWindow: Window for displaying holograms. It must provide a
		method displayData(array) which can take a 2D NumPy array of uint8 values. 
		It can provide a method displayBitmap() which takes a wx.Bitmap as 
		argument."""
		self.holograms = {}
#		info('Ran init of HoloController')
		self.bitmaps = {}
		self.slmWindow = slmWindow
		self.checkWindow = None
		self.cameraManager = cameraManager
		self.controlWindow = None
		self.updateGUI = False
		self.thread = None
		self.correctionHologram = None
		
		self.activeHologramName = None
		self.activeHologramIndex = None
		
		self.checkWinUpdateByEvent = True 	#this is the fastest way to update the
											#control window, but works only with a WxGlFrame
		
		# Formerly, some holograms have been loaded here with 
		# self.loadSavedHolograms(). Users should do this now in their 
		# setup file.
	
	def displayHologram(self, hologramName, index=0, waitFor=0.):
		"""Displays a hologram on the SLM using an appropriate window. If the
		dictionary entry specified by hologramName is a list, the hologram
		at position index is displayed. After displaying, the controller can 
		wait for a certain period of time.
		
		@param hologramName: Name of the hologram that is to be displayed on 
		the SLM.
		@type hologramName: String 
		@param index: Index of the hologram in a hologram list
		@type index: Integer
		@param waitFor: Time in seconds to wait
		@type waitFor: Float
		"""
		win = self.slmWindow
		
		if self.holograms[hologramName][index].correction:
			try:
				array = self.holograms[hologramName][index].dataCorr
			except:
				array = self.holograms[hologramName][index].getDataCorr()
				try:
					self.bitmaps[hologramName][index]=[]
				except:
					pass
				
		else:
			array = self.holograms[hologramName][index].dataArray
		
		try:
			win.displayBitmap(self.bitmaps[hologramName][index])
			if self.checkWindow: 
				if self.checkWinUpdateByEvent and hasattr(self.checkWindow, \
			  			'postDisplayEvent'):
					self.checkWindow.postDisplayEvent(array)
				else:
					self.checkWindow.displayArray(array)
		except:
			windowsWithEvent = []
			if self.checkWindow and self.checkWinUpdateByEvent and \
				 	hasattr(self.checkWindow, 'postDisplayEvent'):
				windowsWithEvent.append(self.checkWindow)
			
			if hasattr(win, 'postDisplayEvent'):
				win.postDisplayEvent(array, redirect=windowsWithEvent)
			else:
				win.displayArray(array)
				if self.checkWindow:
					self.checkWindow.displayArray(array)
				
		sleep(waitFor)
		self.activeHologramName = hologramName
		self.activeHologramIndex = index
		
		self.updateControlWindow('Holograms')
	
	def displayHologramList(self, hologramName, waitFor=0., count=1, \
		backAndForth=False, startIndex=0, callbackFunc=None):
		"""Displays a list of holograms specified by hologramName. The task is
		run in its own thread, which can be stopped manually by calling
		self.thread.stop().
		
		@param hologramName: Name of hologram list in self.holograms.
		@type hologramName: String
		@param waitFor: Delay after each hologram in seconds.
		@type waitFor: Float
		@param count: The whole list is repeated count times. If count < 0, 
		the list is repeated until stopped manually.
		@type count: Integer
		@param backAndForth: If backAndForth is True, the hologram list is 
		iterated in both directions during one count.
		@type backAndForth: Boolean  
		"""
		if self.thread and (self.thread.isAlive()==True):
			self.thread.stop()
			self.thread.join()
			
#		info('in dispHoloList, dict = ')
#		info(self.holograms)
		indices = range(len(self.holograms[hologramName]))
		assert startIndex <= len(indices)
		if backAndForth:
			indices.extend(indices[-1::-1])
		self.thread = DisplayThread(self, hologramName, waitFor, count, \
			indices, startIndex, callbackFunc)
		self.thread.start()
	
	def changeDisplayHologramList(self, **kwargs):
		"""Changes parameters for displaying a hologram list. If there is no
		list displayed, nothing is done. Otherwise, the parameter given as
		kwarg is changed.
		
		kwargs: waitFor, count"""
		if self.thread == None:
			return
		if kwargs.has_key('waitFor'):
			waitFor = kwargs.pop('waitFor')
			self.thread.waitFor = waitFor
		if kwargs.has_key('count'):
			count = kwargs.pop('count')
			self.thread.count = count
	
	def quickCheck(self):
		"""Quickly shows the active hologram. This is useful if the SLM
		window is not cloned on a screen.""" 
		P.figure()
		P.imshow(self.holograms[self.activeHologramName] \
			[self.activeHologramIndex].dataArray, cmap=P.cm.gray) #@UndefinedVariable
		P.colorbar()
		P.suptitle(self.activeHologramName)
	
	def addHologram(self, hologramName, hologram, calculateBitmap = False, \
	  correction=None, *correction_args):
		"""Adds a hologram to the hologram dictionary.
		
		@param hologramName: name of the hologram that is to be saved
		@type hologramName: string
		@param hologram: list of Hologram objects 
		@param calculateBitmap: Calculates a wxBitmap object and puts it into
		self.bitmaps with key hologramName.
		@type calculateBitmap: Boolean
		@param correction: Uses method on hologram with arguments in 
		correction_args. It must change a hologram in place.
		Warning: hologram gets changed by correction.
		@type correction: Method
		@param correction_args: Arguments passed to method
		@type correction_args: List"""
		if type(hologram) != type([]):
			holosToAdd = [hologram]
		else:
			holosToAdd = hologram
		if correction != None:
			applyParallel(correction, holosToAdd, None, False, *correction_args)
		applyParallel(Holograms.convertToGreyValues, holosToAdd, None, False)
		self.holograms[hologramName] = holosToAdd
		if calculateBitmap:
			if holosToAdd[0].correction:
				self.bitmaps[hologramName] = [numpyArrayToBitmap(holo.getDataCorr()) for holo in holosToAdd]
			else:
				self.bitmaps[hologramName] = [numpyArrayToBitmap(holo.dataArray) for holo in holosToAdd]
				
		
		self.updateControlWindow('Holograms')
				
	def appendHologram(self, hologramName, hologram, calculateBitmap = False, \
	  correction=None, *correction_args):
		"""appends a (list of) hologram to the an existing list in the hologram dictionary.
		
		@param hologramName: name of the hologramlist, that already exsits
		@type hologramName: string
		@param hologram: list of Hologram objects 
		@param calculateBitmap: Calculates a wxBitmap object and puts it into
		self.bitmaps with key hologramName.
		@type calculateBitmap: Boolean
		@param correction: Uses method on hologram with arguments in 
		correction_args. It must change a hologram in place.
		Warning: hologram gets changed by correction.
		@type correction: Method
		@param correction_args: Arguments passed to method
		@type correction_args: List"""
		if type(hologram) != type([]):
			holosToAdd = [hologram]
		else:
			holosToAdd = hologram
		if correction != None:
			applyParallel(correction, holosToAdd, None, False, *correction_args)
		applyParallel(Holograms.convertToGreyValues, holosToAdd, None, False)
		try:
			self.holograms[hologramName]+=holosToAdd
		except:
			self.holograms[hologramName]=holosToAdd
			M.Core.info("the hologram %i (list) didin't exist , if was created"%hologramName)
		if calculateBitmap:
			self.bitmaps[hologramName] = [numpyArrayToBitmap( \
				holo.dataArray) for holo in holosToAdd]
		
		self.updateControlWindow('Holograms')
		
	
	def removeHologram(self, hologramName):
		"""removes a hologram from the hologram dictionary
		
		@param hologramName: name of the hologram that is to be 
							 removed
		@type hologramName: string """
		
		del self.holograms[hologramName]
		try:
			del self.bitmaps[hologramName]
		except:
			pass
		
		self.updateControlWindow('Holograms')
		

	def getActiveHologram(self):
		return self.holograms[self.activeHologramName][self.activeHologramIndex]
	
	def saveHolograms(self, hologramNames, suffix='', complevel=1, metaData={}):
		"""Saves the given holograms in the current working folder. Hologram 
		name + suffix are used for the file names.
		
		if a hologramName represents a stack of holograms Only metaData of fist hologram in this stack is saved
		
		@param hologramNames: list containing the names of the holograms that
			are to be saved
		@type hologramNames: list of strings
		@param suffix: Suffix for file names
		@type suffix: String"""
		if type(hologramNames)!=type([]):
			hologramNames = [hologramNames]
		for name in hologramNames:
			filename = name + suffix
			if len(self.holograms[name])==1:
				self.holograms[name][0].saveAs(name, addMetaInfo = metaData)
			else:
				Holograms.saveHologramStack(filename, self.holograms[name], \
					complevel, metaData)
	
	def loadHolograms(self, hologramNames, path, calculateBitmap = True, \
					  correction = None, *correction_args):
		"""Loads a list of saved holograms from the current folder to 
		the hologram dictionary 
				
		@param hologramList: list of names of the holograms to be loaded,
							if an element in the list represents a stack of 
							holograms the same metaData is used for all
							holograms in this stack
		@type hologramName: list of strings
		
		@param path: absolute path of the folder in which the holograms are
					 stored
		@type path: string"""
		
		for name in hologramNames:
			filename = path + '\\' + name 
			holo = Holograms.loadHologram(filename)
			self.addHologram(name, holo, calculateBitmap, \
	  				correction, *correction_args)
	
	def loadHologram(self, filePath, hologramName, calculateBitmap = False, \
	  correction = None, *correction_args):
		holo = Holograms.loadHologram(filePath)
		self.addHologram(hologramName, holo, calculateBitmap, \
	  		correction, *correction_args)
			
	def switchOnSumOfPixelValues(self, on=True):
		""" """
		self.cameraManager.switchOnTodoItems(['sumOfPixelValues'],on)
		
	def _sumOfPixelValues(self, region, updateGUI=True):
		if region == None and updateGUI == True:
			sum = self.cameraManager.frame.sum()
		elif updateGUI == True:
			self.cameraManager.acquireRegion(region, \
			 'regionForPixelSum')
			sum = \
			 self.cameraManager.images['regionForPixelSum'].data.sum()
		else:
			pass
	
	def _addCheckWindow(self, size, *args, **kwargs):
		from MicroscopyPython.Displays import WxGlFrame
		a, b = size
		w = WxGlFrame.SimpleWxGlFrame(M.getShell(), (a, b), \
			title='Actual Hologram', *args, **kwargs)
		w.SetClientSize((b/3, a/3))
		self.checkWindow = w
		
	def updateControlWindow(self, *args):
		"""Calls the update function of its GUI-controlWindow.
		
		@param *args: optional; specifies which part of the GUI to update
		@type *args: string -> list of strings"""
		if self.controlWindow and self.updateGUI and \
		  hasattr(self.controlWindow, 'update'):
			self.controlWindow.update(*args)