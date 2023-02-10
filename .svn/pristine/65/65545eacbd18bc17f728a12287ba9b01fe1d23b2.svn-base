#***** SoliusMil.py *****

# This file contains the definition of the SoliusMil class that can be
# used to interface a Camera connected to a FrameGrabber and controlled with 
#the Matrox-Millenium-Library.

# python libraries:
from MicroscopyPython.Cameras import Camera
from MicroscopyPython import Definitions
from MicroscopyPython.DataStructures.TiffStack import TIFFStackWriter
import ctypes as C
import numpy as N
#import thread
import threading

from MicroscopyPython.Core import info, warning

M_SYSTEM_Default = "\\\\.\\M_DEFAULT" #aus Mildex.h

""" it supports three different acquisition modes, the singleAcquisition, the singleProcAcquisition and the
contProcAcquisition. The acquireFrame order from the singleAcquisiton lasts the time the acquisition and readout needs, 
the singleProcAcquisition starts a continous Process Acquisition with only one frame. The order just starts the
acquisition and doesnt lock the actual thread. The image is readout in an callbackfunction in an ring-buffer
with 5 entries! Ask acquisiton ready if a new frame is acquired after the last execution of acquisitionReady. 
In the contProcAcquisition, a continous Process Acquisition is started, which continously acquires frames
into the ringbuffer with 5 entries. Again ask acquisitionReady for new frames since the last execution
of acquisition ready. 
Modes can be changed with changeMode, the mode names are in the list: self._modes
a bug occurs in some specific Area of Interests, when i continous and singleProcAcuqisition mode!"""

class SoliosMil(Camera):
	def __init__(self,settings):
		Camera.__init__(self)
		#things without sense
		# self.settings = settings
		"""locks sensible camerfunction when acquisition is in progress, 
		no camera-settings should be done when the camera is busy"""
		#self._busyLock = thread.allocate_lock()
		self._busyLock = threading.Lock()
		
		self.settings = settings
		self.MilApplication = C.c_long()
		self.MilSystem = C.c_long()
		self.MilDigitizer = C.c_long()
		self.MilDisplay = C.c_long()
		self.MilImage = C.c_long()
		self.MilImageDisp = C.c_long()
		self.Status = C.c_long()

		self.mil = C.windll.LoadLibrary(self.settings.dllPath)
		#self.mil = C.cdll.LoadLibrary(self.settings.dllPath)
		self.defs = Definitions.Cameras.Mil.V8
		
		self.M_GRAB_TIMEOUT = C.c_long(4127L)
		self.M_INFINITE 	= C.c_double(0xFFFFFFFFL)
		self.M_DEFAULT  	= self.defs.M_DEFAULT
		self.M_GRAB_END 	=C.c_long(3L) 

		#Anmerkung: Timeout der Mil-Bibliothek wird in Cam.Open auf Unendlich gesetzt!!
		
		#Process Definitions:
		self.M_SYNCHRONOUS   = C.c_long(1L)
		self.M_ASYNCHRONOUS  = C.c_long(2L)
		self.M_SEQUENCE  	= C.c_long(0x00000008L)
		self.M_START 		= C.c_long(0x00000002L)
		self.M_STOP  		= C.c_long(0x00000004L)
		self.M_WAIT_STOP 	= C.c_long(0x00000005L)
		self.PicsInBuffer   = 0
		self.BufferLength   = 5
		self.BufferIndex	= 0
		self.MilBufferArray = (C.c_long*self.BufferLength)()   		#Buffer-Array-Pointer for the Pictures made
		self._ProcessAcquisitionReady = False
		
		#definition of Initial Functions
		#~ self.acquireFrame   		= self._acquireSingleFrame
		#~ self.checkAcquisitionReady  = self._checkAcquisitionReady
		#~ self.getData				= self._getData
		#~ self.close  				= self._close
		#~ self.tiffObj = 0
		
		self.LONGFUNC = C.CFUNCTYPE(C.c_long, C.c_long,C.c_long,C.c_voidp)
		
		self.tiffObj = 0
		self._modes = ["singleAcquisition","singleProcessMode","continousProcessMode"]
		self.modeIndx = 2
		self.modeIndxAcq = 2
		self.modeIndxNew = 2
		self.mode = self._modes[self.modeIndx]
		
		self.__HookFunc 					= self.LONGFUNC(self.__ProcessHookHandler)
		self.__HookTiffFunc 				= self.LONGFUNC(self.__ProcessHookHandlerAndTiff)
		self.__ContHookFunc 				= self.LONGFUNC(self.__ContProcessHookHandler)
		self.__ContHookTiffFunc 			= self.LONGFUNC(self.__ContProcessHookHandlerAndTiff)
		self._HookProcFunc  				= self.LONGFUNC(self.__HookProcFunc)
		
		"""for each mode there are specific functions for the camera-manager,
			in the process mode it is important that after acquireFrame with checkAcquisitionReady 
			the thread waits for the image readout
			the faultFunc is a function that does nothing and functions as a place-holder
			"""
		#acquire Functions to ask for a new image
		self._acquireFrameFunc  			= [self._acquireSingleFrame,\
												self._ProcessAcquireSingleFrame,\
												self._ContProcessAcquireSingleFrame,\
													self.faultFunc,self._acquireFrameChange]
		#check acquisition ready functions to ask if a new image/acquisition is
		#done
		self._checkAcquisitionReadyFunc 	= [self._checkAcquisitionReady,\
												self._ProcessCheckAcquisitionReady,\
												self._ProcessCheckAcquisitionReady,\
													self.faultFunc]
		#get Data Functions to get the image as a Numpy N.int16 array
		self._getDataFunc   				= [self._getData,\
												self._ProcessGetData,\
												self._ProcessGetData,\
													self.faultFunc]
		#close functions, who stop the actual running acquisition
		#and deallocate all data
		self._closeFunc 					= [self._closeGeneral,\
												self._closeGeneral,\
												self._ProcessClose,\
													self.faultFunc]
		#open functions to allocate all needed data
		self._openFunc  					= [self._openGeneral,\
												self._openGeneral,\
												self._openGeneral,\
													self.faultFunc]
		
		#initialization functions to start a acquisition mode
		self._InitModeFunc  				= [self._InitSingleGrab,\
												self._InitProcess,\
												self._InitContProcess,\
												self.faultFunc]
		#de initialization functions to stop a acquisition mode
		self._deInitModeFunc				= [self._deInitSingleGrab,\
												self._deInitProcess,\
												self._deInitContProcess,\
												self.faultFunc]
		
		#function, executed in the process-acquisitions callback after 
		#the acquisition of a image
		self._HookFuncFunc  				= [0,\
												self.__HookFunc,\
												self.__ContHookFunc,\
												self.faultFunc]
		
		
		self._cbFktOnReadoutFinished		= 0
		
		
		
	def __HookProcFunc(self,long1,long2,long3):
		self._HookFuncFunc[self.modeIndx](long1,long2,long3)
		return 0
		
	#~ def _HookFunc(self):
		#~ self._HookFuncFunc[self.modeIndx]()
	def __ProcessHookHandlerAndTiff(self,long1,long2,long3):
		self.BufferIndex += 1
		self.tiffObj.addFrame(self.__ProcessGetData(self.MilBufferArray[self.BufferIndex-1]))
				
		if self.BufferIndex >= self.BufferLength:
			self.BufferIndex = 0
		self.mil.MdigProcess(self.MilDigitizer,\
					C.c_long(C.addressof(self.MilBufferArray) + (self.BufferIndex-1)%5*4),\
					C.c_long(1),self.M_WAIT_STOP,self.M_DEFAULT,\
					self._HookProcFunc,C.c_voidp(0))
		self._ProcessAcquisitionReady = True
		return 0
	
	def __ContProcessHookHandlerAndTiff(self,long1,long2,long3):
		self.BufferIndex += 1
		self.tiffObj.addFrame(self.__ProcessGetData(self.MilBufferArray[self.BufferIndex-1]))
				
		if self.BufferIndex >= self.BufferLength:
			self.BufferIndex = 0
		self._ProcessAcquisitionReady = True
		return 0
	
	def __ContProcessHookHandler(self,long1,long2,long3):
		self.BufferIndex += 1
		
#TODO:	copy frame always in self.buffer like in the other cameras!

		ImageValue = self.MilBufferArray[self.BufferIndex-1]
			#copy image into the imageBuffer and give it to the readoutFinishedFunktion
		self.mil.MbufGet2d(C.c_long(ImageValue),0,0,self.width,self.height,\
				C.c_voidp(self.buffer.__array_interface__['data'][0]))
		
		self.frame = N.array(self.buffer[0:self.height*self.width:].\
					reshape(self.height, self.width).copy(),dtype=N.int16)
		
		
		
		if self._cbFktOnReadoutFinished:
			
			#self._cbFktOnReadoutFinished(self.buffer.copy(),(self.height, self.width))
			self._cbFktOnReadoutFinished()
		self._ProcessAcquisitionReady = True
		
		if self.BufferIndex >= self.BufferLength:
			self.BufferIndex = 0
		return 0
	def __ProcessHookHandler(self,long1,long2,long3):
		self.BufferIndex += 1
		#stopping the Process:
		self.mil.MdigProcess(self.MilDigitizer,C.c_long(C.addressof(self.MilBufferArray) + (self.BufferIndex-1)%5*4),\
			C.c_long(1),self.M_WAIT_STOP,self.M_DEFAULT,self._HookProcFunc,C.c_voidp(0))
		
		ImageValue = self.MilBufferArray[self.BufferIndex-1]
			#copy image into the imageBuffer and give it to the readoutFinishedFunktion
		self.mil.MbufGet2d(C.c_long(ImageValue),0,0,self.width,self.height,\
				C.c_voidp(self.buffer.__array_interface__['data'][0]))
		
		self.frame = N.array(self.buffer[0:self.height*self.width:].\
					reshape(self.height, self.width).copy(),dtype=N.int16)
		
		if self._cbFktOnReadoutFinished:
			
			
			self._cbFktOnReadoutFinished(self.buffer.copy,(self.height, self.width))
		
		self._ProcessAcquisitionReady = True
		if self.BufferIndex >= self.BufferLength:
			self.BufferIndex = 0
		####self._busyLock.release()
		return 0
		
	def __ProcessGetData(self,ImageValue):
		
		self.mil.MbufGet2d(C.c_long(ImageValue),0,0,self.width,self.height, C.c_voidp(self.buffer.__array_interface__['data'][0]))
		#return N.resize(self.buffer,(self.width*self.height)).reshape(self.height, self.width)
		return self.buffer[:self.width*self.height:].reshape(self.height, self.width)
		
	"""def __close(self):
		#if (self.MilDigitizer.value != 0):   self.mil.MdigHalt(self.MilDigitizer)
		print "closing"
		if (self.MilDisplay.value != 0):	
			self.mil.MdispFree(self.MilDisplay)
			self.MilDisplay.value = 0
		if (self.MilImage.value != 0): 	
			self.mil.MbufFree(self.MilImage)
			self.MilImage.value = 0
		if (self.MilDigitizer.value != 0):  
			self.mil.MdigFree(self.MilDigitizer)
			self.MilDigitizer.value = 0
		if (self.MilSystem.value != 0): 	
			self.mil.MsysFree(self.MilSystem)
			self.MilSystem.value = 0
		if (self.MilApplication.value != 0):
			self.mil.MappFree(self.MilApplication)
			self.MilApplication.value = 0
		self.opened = False			
		return 0
	"""
	def _acquireFrameChange(self):
		self._deInitModeFunc[self.modeIndx]()
		self.modeIndx  = self.modeIndxNew
		self._InitModeFunc[self.modeIndxNew]()
		self._acquireFrameFunc[self.modeIndxNew]()
		self.modeIndxAcq = self.modeIndxNew
		

		
		
	def _ContProcessAcquireSingleFrame(self):
		return
	
	def _checkAcquisitionReady(self):
		#why that???
		if (self.MilDigitizer.value == 0):
			return False
		return True
	
	def _ProcessAcquireSingleFrame(self):
		#self.mil.MdigProcess(self.MilDigitizer,self.MilBufferArray,C.c_long(self.BufferLength),C.c_long(self.M_SEQUENCE.value + 1) ,self.M_DEFAULT,self.__HookFunc,C.c_voidp(0))
		###self._busyLock.acquire()
		self._ProcessAcquisitionReady = False
		
		#little workaround... Sequence mode doesnt seem to work in Asynchronus mode width a ImageBufferArray...
		self.mil.MdigProcess(self.MilDigitizer,\
				C.c_long(C.addressof(self.MilBufferArray) + self.BufferIndex%5*4),\
				C.c_long(1),self.M_SEQUENCE ,self.M_ASYNCHRONOUS,self._HookProcFunc ,C.c_voidp(0))
		
		
	def _acquireSingleFrame(self):
		####self._busyLock.acquire()
		#acquiring the image in this mode takes the time for exposure and readout
		self.mil.MdigGrab(self.MilDigitizer,self.MilImage)
		#self.mil.MdigGrabContinous(self.MilDigitizer,self.MilImage)
		###self._busyLock.release()
		
		return 0
	
	def _ProcessCheckAcquisitionReady(self):
		if self._ProcessAcquisitionReady == True:
			self._ProcessAcquisitionReady = False
			return True
		return False			
	
	def _getData(self):
		self.mil.MbufGet2d(self.MilImage,0,0,self.width,self.height, C.c_voidp(self.buffer.__array_interface__['data'][0]))
		
		self.frame = N.array(self.buffer[0:self.height*self.width:].\
					reshape(self.height, self.width).copy(),dtype=N.int16)
		
		#return N.array(self.buffer[0:self.height*self.width:].reshape(self.height, self.width).copy(),dtype=N.int16)
		return self.frame.copy()
	
	def _ProcessGetData(self):
		#return N.array(self.__ProcessGetData(self.MilBufferArray[(self.BufferIndex-1)%5]),dtype = N.int16)
		return self.frame.copy()
	
	def _openGeneral(self):
		
		if (self.MilApplication.value == 0):	
			self.mil.MappAlloc(self.defs.M_DEFAULT,C.c_long(C.addressof(self.MilApplication)))
		else:				
			print "There is already a allocated Application!\n Use close() for Deallocate \n"
		
		if (self.MilSystem.value == 0): 		
			self.mil.MsysAlloc(M_SYSTEM_Default,self.defs.M_DEFAULT,\
							self.defs.M_DEFAULT,C.addressof(self.MilSystem))
		else:				
			print "There is already a allocated System!\n Use close() for Deallocate \n"
		
		if (self.MilDigitizer.value == 0):  	
			self.mil.MdigAlloc(self.MilSystem,self.defs.M_DEFAULT,"M_DEFAULT",\
							self.defs.M_DEFAULT,C.addressof(self.MilDigitizer))
			self.width = self.mil.MdigInquire(self.MilDigitizer, \
											self.defs.M_SIZE_X, self.defs.M_NULL)
			self.height = self.mil.MdigInquire(self.MilDigitizer, \
											self.defs.M_SIZE_Y, self.defs.M_NULL)
			self.widthMax = self.width
			self.heightMax = self.height
			self.buffer = N.zeros(self.width * self.height, dtype = N.uint16)  
		else:   				
			print "There is already a allocated Digitizer!\n Use close() for Deallocate \n"
		
		if (self.MilImage.value == 0):  		
			self.mil.MbufAlloc2d(self.MilSystem,self.width,self.height,C.c_long(16)\
								,self.defs.M_IMAGE_GRAB_DISP, C.addressof(self.MilImage))
		else:   				
			print "There is already a allocated Image-Buffer!\n Use close() for Deallocate \n"
		
		
		for i in range(0,self.BufferLength):
			self.mil.MbufAlloc2d(self.MilSystem,self.width,self.height,C.c_long(16),\
								self.defs.M_IMAGE_GRAB_DISP_PROC, C.addressof(self.MilBufferArray) + 4*i)
		self.opened = True
		self.setTimeoutInfinite()
		return 0
	
	def _open(self):
		
		if (self.MilApplication.value == 0):	
			self.mil.MappAlloc(self.defs.M_DEFAULT,C.addressof(self.MilApplication))
		else:   				
			print "There is already a allocated Application!\n Use close() for Deallocate \n"
		
		if (self.MilSystem.value == 0): 		
			self.mil.MsysAlloc(M_SYSTEM_Default,self.defs.M_DEFAULT, \
							self.defs.M_DEFAULT,C.addressof(self.MilSystem))
		else:   				
			print "There is already a allocated System!\n Use close() for Deallocate \n"
		
		if (self.MilDigitizer.value == 0):  	
			self.mil.MdigAlloc(self.MilSystem,self.defs.M_DEFAULT,\
							"M_DEFAULT",self.defs.M_DEFAULT,C.addressof(self.MilDigitizer))
			self.width = self.mil.MdigInquire(self.MilDigitizer, \
											self.defs.M_SIZE_X, self.defs.M_NULL)
			self.height = self.mil.MdigInquire(self.MilDigitizer, \
											self.defs.M_SIZE_Y, self.defs.M_NULL)
			self.widthMax = self.width
			self.heightMax = self.height
			self.buffer = N.zeros(self.width * self.height, dtype = N.uint16)  
		else:   				
			print "There is already a allocated Digitizer!\n Use close() for Deallocate \n"
		
		if (self.MilImage.value == 0):  		
			self.mil.MbufAlloc2d(self.MilSystem,self.width,self.height,C.c_long(16),\
								self.defs.M_IMAGE_GRAB_DISP, C.addressof(self.MilImage))
		else:   				
			print "There is already a allocated Image-Buffer!\n Use close() for Deallocate \n"
		self.opened = True
		self.setTimeoutInfinite()
		return 0
		
	def _ProcessOpen(self):
		
		if (self.MilApplication.value == 0):	
			self.mil.MappAlloc(self.defs.M_DEFAULT,C.addressof(self.MilApplication))
		else:   				
			print "There is already a allocated Application!\n Use close() for Deallocate \n"
		
		if (self.MilSystem.value == 0): 		
			self.mil.MsysAlloc(M_SYSTEM_Default,self.defs.M_DEFAULT,\
							self.defs.M_DEFAULT,C.addressof(self.MilSystem))
		else:   				
			print "There is already a allocated System!\n Use close() for Deallocate \n"
		
		if (self.MilDigitizer.value == 0):  	
			self.mil.MdigAlloc(self.MilSystem,self.defs.M_DEFAULT,\
							"M_DEFAULT",self.defs.M_DEFAULT,C.addressof(self.MilDigitizer))
			self.width = self.mil.MdigInquire(self.MilDigitizer, \
											self.defs.M_SIZE_X, self.defs.M_NULL)
			self.height = self.mil.MdigInquire(self.MilDigitizer, \
											self.defs.M_SIZE_Y, self.defs.M_NULL)
			self.widthMax = self.width
			self.heightMax = self.height
			self.buffer = N.zeros(self.width * self.height, dtype = N.uint16)  
		else:   				
			print "There is already a allocated Digitizer!\n Use close() for Deallocate \n"
		
		self.mil.MdigHalt(self.MilDigitizer)
		
		for i in range(0,self.BufferLength):
			self.mil.MbufAlloc2d(self.MilSystem,self.width,self.height,C.c_long(16),\
								self.defs.M_IMAGE_GRAB_DISP_PROC, C.addressof(self.MilBufferArray) + 4*i)
		
		self.opened = True
		self.setTimeoutInfinite()
		
		#~ for i in range(0,self.BufferLength):
			#~ self.mil.MbufAlloc2d(self.MilSystem,self.width,self.height,C.c_long(16),M.Definitions.Cameras.Mil.M_IMAGE_GRAB_DISP_PROC, C.addressof(self.MilBufferArray) + 4*i)
		
		#~ self.opened = True
		
		return 0
	
	
	def _ContProcessOpen(self):
		self._ProcessOpen()
		self.mil.MdigProcess(self.MilDigitizer,self.MilBufferArray,C.c_long(self.BufferLength),self.M_START,self.M_DEFAULT,self.__HookFunc,C.c_voidp(0))
	
	def _close(self):
		
		self.mil.MdigHalt(self.MilDigitizer)
		if self.tiffObj > 0:
			self.tiffObj.close()
		
		#important self.openedFlag!!
		self.__close()
		
		
		
		
	def _ProcessClose(self):
		if self.opened:	
			self._deInitModeFunc[self.modeIndx]()
			self._closeGeneral()
			self.opened = False
		
	def _closeGeneral(self):
		if self.opened:	
			if (self.MilDisplay.value != 0):	
				self.mil.MdispFree(self.MilDisplay)
				self.MilDisplay.value = 0
			if (self.MilImage.value != 0): 	
				self.mil.MbufFree(self.MilImage)
				self.MilImage.value = 0
				
			for i in range(0,self.BufferLength):
				if self.MilBufferArray[i] != 0:
					self.mil.MbufFree(C.c_long(self.MilBufferArray[i]))	
					self.MilBufferArray[i] = C.c_long(0)
			if (self.MilDigitizer.value != 0):  
				self.mil.MdigFree(self.MilDigitizer)
				self.MilDigitizer.value = 0
			if (self.MilSystem.value != 0): 	
				self.mil.MsysFree(self.MilSystem)
				self.MilSystem.value = 0
			if (self.MilApplication.value != 0):
				self.mil.MappFree(self.MilApplication)
				self.MilApplication.value = 0
			self.opened = False
			if self.tiffObj > 0:
				self.tiffObj.close()		
		return 0
		
		
		
		
	def _InitSingleGrab(self):
		return
	
	def _InitProcess(self):
		return
	
	def _InitContProcess(self):
		self.mil.MdigProcess(self.MilDigitizer,\
			self.MilBufferArray,C.c_long(self.BufferLength),self.M_START,self.M_ASYNCHRONOUS,\
			self._HookProcFunc ,C.c_voidp(0))
		#self.mil.MdigProcess(self.MilDigitizer,self.MilBufferArray,C.c_long(self.BufferLength),self.M_START,self.M_DEFAULT,self._HookProcFunc ,C.c_voidp(0))
	
	def _deInitSingleGrab(self):
		self.mil.MdigHalt(self.MilDigitizer)
		return
		
	def _deInitProcess(self):
		#~ self.mil.MdigHalt(self.MilDigitizer)
		#~ self.mil.MdigProcess(self.MilDigitizer,self.MilBufferArray,C.c_long(self.BufferLength),self.M_STOP,self.M_DEFAULT,self._HookProcFunc,C.c_voidp(0))
		
		#~ self.mil.MdigProcess(self.MilDigitizer,C.c_long(C.addressof(self.MilBufferArray) + (self.BufferIndex-1)%5*4),C.c_long(1),self.M_STOP,self.M_DEFAULT,self._HookProcFunc,C.c_voidp(0))
		#self.mil.MdigGrabWait(self.MilDigitizer,C.c_long(1L))#self.M_GRAB_END)
		#self.mil.MdigProcess(self.MilDigitizer,C.c_long(C.addressof(self.MilBufferArray) + (self.BufferIndex)%5*4),C.c_long(1),self.M_STOP,self.M_DEFAULT,self._HookProcFunc,C.c_voidp(0))
		
		return
		
	def _deInitContProcess(self):
		self.mil.MdigProcess(self.MilDigitizer,self.MilBufferArray,\
			C.c_long(self.BufferLength),self.M_STOP,self.M_DEFAULT,self._HookProcFunc,C.c_voidp(0))
		self.mil.MdigHalt(self.MilDigitizer)
		
	
	def lockCam(self):
		####self._busyLock.acquire()
		self._deInitModeFunc[self.modeIndx]()
		return
	
	def releaseCam(self):
		####self._busyLock.release()
		self._InitModeFunc[self.modeIndxNew]()
		return
	
	def faultFunc(self): 
		return 0
	
	def acquireFrame(self):
		self._acquireFrameFunc[self.modeIndxAcq]()
		
		
	def checkAcquisitionReady(self):
		return self._checkAcquisitionReadyFunc[self.modeIndx]()
	
	def getData(self):
		self.setAcquisitionTime()
		return self._getDataFunc[self.modeIndx]()
	

	
	def close(self):
		self._closeFunc[self.modeIndx]()
	
	def open(self):
		self._openFunc[self.modeIndx]()
		
	
	
	
	
	def changeMode(self,newModeIndx):
		#self.close ()
		
		#oldMode = self.modeIndx
		#self.modeIndx = 3 #fault mode
		
		#self.modeIndx1 = newModeIndx
		self.modeIndxNew	= newModeIndx
		self.modeIndxAcq = 4

	def setMode(self,sequentialMode = False):
		""" changes between normal sequentialMode and faster Continuous Mode,
			the sequential Mode is highly unstable! With some regions the 
			camera-acquisition will crash from time to time
			
			for this reason this function has no effect and is only present 
			as a dummy-function!!!!!
			"""
		self.sequentialMode = sequentialMode
		
		#if self.sequentialMode:
		#	self.changeMode(0)
		#else:
		#	self.changeMode(2)

	def startTiffStream(self, filename):
		self.TiffStreamFilename = filename
		self.tiffObj = TIFFStackWriter(self.TiffStreamFilename, (self.width,self.height), 0.25, dtype = N.uint16)
		self._HookFuncFunc[1]   				= self.__HookTiffFunc
		self._HookFuncFunc[2]   				= self.__ContHookTiffFunc
		#~ self.close()
		#~ self.open()
		
	def stopTiffStream(self):
		self._HookFuncFunc[1]   = self.__HookFunc
		self._HookFuncFunc[2]   = self.__HookFunc

		#~ if self.opened == True:
			#~ self.close()
			#~ self.tiffObj.close()
			#~ self.open()
		#~ else:
		self.tiffObj.close()			
		
			
	
	def setTimeout(self, timeoutTime=60000):
		""" """
		self.mil.MdigControl(self.MilDigitizer, C.c_long(4127L), C.c_double(timeoutTime))
	
	def setTimeoutInfinite(self):   
		self.mil.MdigControl(self.MilDigitizer,self.M_GRAB_TIMEOUT, self.M_INFINITE)
	
	
	def setUserDefinedCBFktOnReadOutFinished(self,fktPointer):
		"""defines a CBFkt which is executed after ReadOut, 
		gives back the frame and the shape as 1d - NumpyArray
		a tuple:  (dimX,dimY)  """
		self._cbFktOnReadoutFinished = fktPointer
		
		
	
	def abortCurrentAcquisition(self):
		""" """
		print 'Current acquisition aborted'
		
	def abort(self):
		pass
	
		
	def setMilRegion(self,width,height):
		if ((width<=self.widthMax)and(height<=self.heightMax)):
			self.width = width
			self.height = height	  
		
		return
	
	
	
class SoliosMilV9(Camera):
	def __init__(self,settings):
		Camera.__init__(self)

		"""locks sensible camerfunction when acquisition is in progress, 
		no camera-settings should be done when the camera is busy"""
		#self._busyLock = thread.allocate_lock()
		self._busyLock = threading.Lock()
		
		self.settings = settings
		self.MilApplication = C.c_longlong()
		self.MilSystem = C.c_longlong()
		self.MilDigitizer = C.c_longlong()
		self.MilDisplay = C.c_longlong()
		self.MilImage = C.c_longlong()
		self.MilImageDisp = C.c_longlong()
		self.Status = C.c_longlong()

		self.mil = C.windll.LoadLibrary(self.settings.dllPath)
		self.defs = Definitions.Cameras.Mil.V9

		#Anmerkung: Timeout der Mil-Bibliothek wird in Cam.Open auf Unendlich gesetzt!!		

		self.PicsInBuffer   = 0
		self.BufferLength   = 5
		self.BufferIndex	= 0
		self.MilBufferArray = (C.c_longlong*self.BufferLength)()   	#Buffer-Array-Pointer for the Pictures made
		self._ProcessAcquisitionReady = False
		
		self.LONGFUNC = C.CFUNCTYPE(C.c_long, C.c_long,C.c_long,C.c_voidp)
		
		self.tiffObj = 0
		self._modes = ["singleAcquisition","singleProcessMode","continousProcessMode"]
		self.modeIndx = 2
		self.modeIndxAcq = 2
		self.modeIndxNew = 2
		self.mode = self._modes[self.modeIndx]
		self.expoTimer = 1
		
		self.__HookFunc 					= self.LONGFUNC(self.__ProcessHookHandler)
		self.__HookTiffFunc 				= self.LONGFUNC(self.__ProcessHookHandlerAndTiff)
		self.__ContHookFunc 				= self.LONGFUNC(self.__ContProcessHookHandler)
		self.__ContHookTiffFunc 			= self.LONGFUNC(self.__ContProcessHookHandlerAndTiff)
		self._HookProcFunc  				= self.LONGFUNC(self.__HookProcFunc) # !! this one is actually 
																				 # used in calls to mil.MdigProcess() !!
		
		"""for each mode there are specific functions for the camera-manager,
			in the process mode it is important that after acquireFrame with checkAcquisitionReady 
			the thread waits for the image readout
			the faultFunc is a function that does nothing and functions as a place-holder
			"""
		#acquire Functions to ask for a new image
		self._acquireFrameFunc  			= [self._acquireSingleFrame,\
												self._ProcessAcquireSingleFrame,\
												self._ContProcessAcquireSingleFrame,\
													self.faultFunc,self._acquireFrameChange]
		#check acquisition ready functions to ask if a new image/acquisition is
		#done
		self._checkAcquisitionReadyFunc 	= [self._checkAcquisitionReady,\
												self._ProcessCheckAcquisitionReady,\
												self._ProcessCheckAcquisitionReady,\
													self.faultFunc]
		#get Data Functions to get the image as a Numpy N.int16 array
		self._getDataFunc   				= [self._getData,\
												self._ProcessGetData,\
												self._ProcessGetData,\
													self.faultFunc]
		#close functions, who stop the actual running acquisition
		#and deallocate all data
		self._closeFunc 					= [self._closeGeneral,\
												self._closeGeneral,\
												self._ProcessClose,\
													self.faultFunc]
		#open functions to allocate all needed data
		self._openFunc  					= [self._openGeneral,\
												self._openGeneral,\
												self._openGeneral,\
													self.faultFunc]
		
		#initialization functions to start a acquisition mode
		self._InitModeFunc  				= [self._InitSingleGrab,\
												self._InitProcess,\
												self._InitContProcess,\
												self.faultFunc]
		#de initialization functions to stop a acquisition mode
		self._deInitModeFunc				= [self._deInitSingleGrab,\
												self._deInitProcess,\
												self._deInitContProcess,\
												self.faultFunc]
		
		#function, executed in the process-acquisitions callback after 
		#the acquisition of a image
		self._HookFuncFunc  				= [0,\
												self.__HookFunc,\
												self.__ContHookFunc,\
												self.faultFunc]
		
		
		self._cbFktOnReadoutFinished		= 0

		
		
	def __HookProcFunc(self,long1,long2,long3):
		self._HookFuncFunc[self.modeIndx](long1,long2,long3)
		return 0
		
	def __ProcessHookHandlerAndTiff(self,long1,long2,long3):
		self.BufferIndex += 1
		self.tiffObj.addFrame(self.__ProcessGetData(self.MilBufferArray[self.BufferIndex-1]))
				
		if self.BufferIndex >= self.BufferLength:
			self.BufferIndex = 0
		
		"""	
		self.mil.MdigProcess(self.MilDigitizer,\
				C.c_long(C.addressof(self.MilBufferArray) + (self.BufferIndex-1)%5*4),\
				C.c_long(1),self.M_WAIT_STOP,self.M_DEFAULT,\
				self._HookProcFunc,C.c_voidp(0))
				"""
			
		#info("Call MdigProcess in __ProcessHookHandlerAndTiff()")
				
		self.mil.MdigProcess(self.MilDigitizer,\
				C.byref(self.MilBufferArray),\
				C.c_long(1),self.defs.M_WAIT_STOP,self.defs.M_DEFAULT,\
				self._HookProcFunc,self.defs.M_NULL)
		
		self._ProcessAcquisitionReady = True
		return 0
	
	def __ContProcessHookHandlerAndTiff(self,long1,long2,long3):
		self.BufferIndex += 1
		self.tiffObj.addFrame(self.__ProcessGetData(self.MilBufferArray[self.BufferIndex-1]))
				
		if self.BufferIndex >= self.BufferLength:
			self.BufferIndex = 0
		self._ProcessAcquisitionReady = True
		return 0
	
	def __ContProcessHookHandler(self,long1,long2,long3):
		self.BufferIndex += 1
		
		#TODO:	copy frame always in self.buffer like in the other cameras!
		ImageValue = self.MilBufferArray[self.BufferIndex-1]
		#copy image into the imageBuffer and give it to the readoutFinishedFunktion
		self.mil.MbufGet2d(C.c_long(ImageValue),C.c_long(0),C.c_long(0),self.width,self.height,\
				C.c_voidp(self.buffer.ctypes.data))
				#C.c_voidp(self.buffer.__array_interface__['data'][0]))
		
		self.frame = N.array(self.buffer[0:self.height*self.width:].\
					reshape(self.height, self.width).copy(),dtype=N.int16)
		
		
		if self._cbFktOnReadoutFinished:
			#self._cbFktOnReadoutFinished(self.buffer.copy(),(self.height, self.width))
			self._cbFktOnReadoutFinished()
		self._ProcessAcquisitionReady = True
		
		if self.BufferIndex >= self.BufferLength:
			self.BufferIndex = 0
		return 0

	
	def __ProcessHookHandler(self,long1,long2,long3):
		self.BufferIndex += 1
		#stopping the Process:
		"""
		self.mil.MdigProcess(self.MilDigitizer,\
				C.c_long(C.addressof(self.MilBufferArray) + (self.BufferIndex-1)%5*4),\
				C.c_long(1),self.M_WAIT_STOP,self.M_DEFAULT,\
				self._HookProcFunc,C.c_voidp(0))"""
				
		#info("Call MdigProcess in __ProcessHookHandler()")		
		
		self.mil.MdigProcess(self.MilDigitizer,\
				C.byref(self.MilBufferArray),\
				C.c_long(1),self.defs.M_WAIT_STOP,self.defs.M_DEFAULT,\
				self._HookProcFunc,self.defs.M_NULL)
		
		ImageValue = self.MilBufferArray[self.BufferIndex-1]
			#copy image into the imageBuffer and give it to the readoutFinishedFunktion
		self.mil.MbufGet2d(C.c_long(ImageValue),0,0,self.width,self.height,\
				C.c_voidp(self.buffer.__array_interface__['data'][0]))
		
		self.frame = N.array(self.buffer[0:self.height*self.width:].\
					reshape(self.height, self.width).copy(),dtype=N.int16)
		
		if self._cbFktOnReadoutFinished:
			
			
			self._cbFktOnReadoutFinished(self.buffer.copy,(self.height, self.width))
		
		self._ProcessAcquisitionReady = True
		if self.BufferIndex >= self.BufferLength:
			self.BufferIndex = 0
		####self._busyLock.release()
		return 0
		
		
	def __ProcessGetData(self,ImageValue):
		
		self.mil.MbufGet2d(C.c_long(ImageValue),0,0,self.width,self.height, \
						C.c_voidp(self.buffer.__array_interface__['data'][0]))
		#return N.resize(self.buffer,(self.width*self.height)).reshape(self.height, self.width)
		return self.buffer[:self.width*self.height:].reshape(self.height, self.width)
	
	
	def _acquireFrameChange(self):
		self._deInitModeFunc[self.modeIndx]()
		self.modeIndx  = self.modeIndxNew
		self._InitModeFunc[self.modeIndxNew]()
		self._acquireFrameFunc[self.modeIndxNew]()
		self.modeIndxAcq = self.modeIndxNew
		
	
	def _checkAcquisitionReady(self):
		#why that???
		if (self.MilDigitizer.value == 0):
			return False
		return True
	
	
	def _ProcessAcquireSingleFrame(self):
		###self._busyLock.acquire()
		self._ProcessAcquisitionReady = False
		
		"""
		#little workaround... Sequence mode doesnt seem to work in Asynchronus mode width a ImageBufferArray...
		self.mil.MdigProcess(self.MilDigitizer,\
				C.c_long(C.addressof(self.MilBufferArray) + self.BufferIndex%5*4),\
				C.c_long(1),self.M_SEQUENCE ,self.M_ASYNCHRONOUS,\
				self._HookProcFunc ,C.c_voidp(0))"""
				
		#info("Call MdigProcess in _ProcessAcquireSingleFrame()")
				
		self.mil.MdigProcess(self.MilDigitizer,\
				C.byref(self.MilBufferArray),\
				C.c_long(1),self.defs.M_SEQUENCE ,self.defs.M_ASYNCHRONOUS,\
				self._HookProcFunc,self.defs.M_NULL)
			
	
	def _ContProcessAcquireSingleFrame(self):
		return
		
	def _acquireSingleFrame(self):
		####self._busyLock.acquire()
		#acquiring the image in this mode takes the time for exposure and readout
		self.mil.MdigGrab(self.MilDigitizer,self.MilImage)
		#self.mil.MdigGrabContinous(self.MilDigitizer,self.MilImage)
		###self._busyLock.release()
		
		return 0
	
	
	def _ProcessCheckAcquisitionReady(self):
		if self._ProcessAcquisitionReady == True:
			self._ProcessAcquisitionReady = False
			return True
		return False			
	
	
	def _getData(self):
		self.mil.MbufGet2d(self.MilImage,0,0,self.width,self.height, \
						C.c_voidp(self.buffer.__array_interface__['data'][0]))
		
		self.frame = N.array(self.buffer[0:self.height*self.width:].\
					reshape(self.height, self.width).copy(),dtype=N.int16)
		
		#return N.array(self.buffer[0:self.height*self.width:].reshape(self.height, self.width).copy(),dtype=N.int16)
		return self.frame.copy()
	
	def _ProcessGetData(self):
		#return N.array(self.__ProcessGetData(self.MilBufferArray[(self.BufferIndex-1)%5]),dtype = N.int16)
		return self.frame.copy()
	
	
	def _openGeneral(self):
		
		if (self.MilApplication.value == 0):	
			self.mil.MappAllocA(self.defs.M_DEFAULT,C.c_long(C.addressof(self.MilApplication)))
		else:
			print "There is already a allocated Application!\n Use close() for Deallocate \n"
		
		if (self.MilSystem.value == 0): 		
			self.mil.MsysAllocA(M_SYSTEM_Default,self.defs.M_DEFAULT,\
							self.defs.M_DEFAULT,C.addressof(self.MilSystem))
		else:
			print "There is already a allocated System!\n Use close() for Deallocate \n"
		
		if (self.MilDigitizer.value == 0):  	
			self.mil.MdigAllocA(self.MilSystem,self.defs.M_DEFAULT,\
							"M_DEFAULT",self.defs.M_DEFAULT,C.addressof(self.MilDigitizer))
			self.width = self.mil.MdigInquire(self.MilDigitizer, \
											self.defs.M_SIZE_X, self.defs.M_NULL)
			self.height = self.mil.MdigInquire(self.MilDigitizer, \
											self.defs.M_SIZE_Y, self.defs.M_NULL)
			self.widthMax = self.width
			self.heightMax = self.height
			self.buffer = N.zeros(self.width * self.height, dtype = N.uint16)  
		else:   				
			print "There is already a allocated Digitizer!\n Use close() for Deallocate \n"
		
		
		if (self.MilImage.value == 0):  		
			self.MilImage.value = self.mil.MbufAlloc2d(self.MilSystem,self.width,\
					self.height,C.c_long(16),self.defs.M_IMAGE_GRAB_DISP_PROC, self.defs.M_NULL)
		else:   				
			print "There is already a allocated Image-Buffer!\n Use close() for Deallocate \n" 
		
		for i in range(0,self.BufferLength):
			self.MilBufferArray[i] = C.c_longlong(self.mil.MbufAlloc2d(self.MilSystem,self.width, \
				self.height,C.c_long(16),self.defs.M_IMAGE_GRAB_DISP_PROC, self.defs.M_NULL))
							
		

		self.opened = True
		self.setTimeoutInfinite()
		return 0
	
	def _open(self):
		
		if (self.MilApplication.value == 0):	
			self.mil.MappAllocA(self.defs.M_DEFAULT,C.addressof(self.MilApplication))
		else:   				
			print "There is already a allocated Application!\n Use close() for Deallocate \n"
		
		if (self.MilSystem.value == 0): 		
			self.mil.MsysAllocA(M_SYSTEM_Default,self.defs.M_DEFAULT,\
							self.defs.M_DEFAULT,C.addressof(self.MilSystem))
		else:   				
			print "There is already a allocated System!\n Use close() for Deallocate \n"
		
		if (self.MilDigitizer.value == 0):  	
			self.mil.MdigAllocA(self.MilSystem,self.defs.M_DEFAULT,"M_DEFAULT",\
							self.defs.M_DEFAULT,C.addressof(self.MilDigitizer))
			self.width = self.mil.MdigInquire(self.MilDigitizer, \
											self.defs.M_SIZE_X, self.defs.M_NULL)
			self.height = self.mil.MdigInquire(self.MilDigitizer,\
											 self.defs.M_SIZE_Y, self.defs.M_NULL)
			self.widthMax = self.width
			self.heightMax = self.height
			self.buffer = N.zeros(self.width * self.height, dtype = N.uint16)  
		else:   				
			print "There is already a allocated Digitizer!\n Use close() for Deallocate \n"
		
		if (self.MilImage.value == 0):  		
			self.mil.MbufAlloc2d(self.MilSystem,self.width,self.height,C.c_long(16),\
								self.defs.M_IMAGE_GRAB_DISP, C.addressof(self.MilImage))
		else:   				
			print "There is already a allocated Image-Buffer!\n Use close() for Deallocate \n"
		self.opened = True
		self.setTimeoutInfinite()
		return 0
		
	def _ProcessOpen(self):
		
		if (self.MilApplication.value == 0):	
			self.mil.MappAllocA(self.defs.M_DEFAULT,C.addressof(self.MilApplication))
		else:   				
			print "There is already a allocated Application!\n Use close() for Deallocate \n"
		
		if (self.MilSystem.value == 0): 		
			self.mil.MsysAllocA(M_SYSTEM_Default,self.defs.M_DEFAULT,\
							self.defs.M_DEFAULT,C.addressof(self.MilSystem))
		else:   				
			print "There is already a allocated System!\n Use close() for Deallocate \n"
		
		if (self.MilDigitizer.value == 0):  	
			self.mil.MdigAllocA(self.MilSystem,self.defs.M_DEFAULT,"M_DEFAULT",\
							self.defs.M_DEFAULT,C.addressof(self.MilDigitizer))
			self.width = self.mil.MdigInquire(self.MilDigitizer,\
											self.defs.M_SIZE_X, self.defs.M_NULL)
			self.height = self.mil.MdigInquire(self.MilDigitizer, \
											self.defs.M_SIZE_Y, self.defs.M_NULL)
			self.widthMax = self.width
			self.heightMax = self.height
			self.buffer = N.zeros(self.width * self.height, dtype = N.uint16)  
		else:   				
			print "There is already a allocated Digitizer!\n Use close() for Deallocate \n"
		
		self.mil.MdigHalt(self.MilDigitizer)
		
		for i in range(0,self.BufferLength):
			self.mil.MbufAlloc2d(self.MilSystem,self.width,self.height,C.c_long(16),\
								self.defs.M_IMAGE_GRAB_DISP_PROC, C.addressof(self.MilBufferArray) + 4*i)
		
		self.opened = True
		self.setTimeoutInfinite()
		
		#~ for i in range(0,self.BufferLength):
			#~ self.mil.MbufAlloc2d(self.MilSystem,self.width,self.height,C.c_long(16),M.Definitions.Cameras.Mil.M_IMAGE_GRAB_DISP_PROC, C.addressof(self.MilBufferArray) + 4*i)
		
		#~ self.opened = True
		
		return 0	
	
	def _ContProcessOpen(self):
		self._ProcessOpen()
		"""self.mil.MdigProcess(self.MilDigitizer,self.MilBufferArray,\
				C.c_long(self.BufferLength),self.M_START,self.M_DEFAULT,\
				self.__HookFunc,C.c_voidp(0))"""
		
		#info("Call MdigProcess in _ContProcessOpen()")	
			
		self.mil.MdigProcess(self.MilDigitizer,C.byref(self.MilBufferArray),\
				C.c_long(self.BufferLength),self.defs.M_START,self.defs.M_DEFAULT,\
				self.__HookFunc,self.defs.M_NULL)
	
	
	def _close(self):
		
		self.mil.MdigHalt(self.MilDigitizer)
		if self.tiffObj > 0:
			self.tiffObj.close()
		
		#important self.openedFlag!!
		self.__close()
			
	def _ProcessClose(self):
		if self.opened:	
			self._deInitModeFunc[self.modeIndx]()
			self._closeGeneral()
			self.opened = False
		
	def _closeGeneral(self):
		if self.opened:	
			if (self.MilDisplay.value != 0):	
				self.mil.MdispFree(self.MilDisplay)
				self.MilDisplay.value = 0
			if (self.MilImage.value != 0): 	
				self.mil.MbufFree(self.MilImage)
				self.MilImage.value = 0
				
			for i in range(0,self.BufferLength):
				if self.MilBufferArray[i] != 0:
					self.mil.MbufFree(C.c_long(self.MilBufferArray[i]))	
					self.MilBufferArray[i] = C.c_longlong(0)
			if (self.MilDigitizer.value != 0):  
				self.mil.MdigFree(self.MilDigitizer)
				self.MilDigitizer.value = 0
			if (self.MilSystem.value != 0): 	
				self.mil.MsysFree(self.MilSystem)
				self.MilSystem.value = 0
			if (self.MilApplication.value != 0):
				self.mil.MappFree(self.MilApplication)
				self.MilApplication.value = 0
			self.opened = False
			if self.tiffObj > 0:
				self.tiffObj.close()		
		return 0
		
		
		
	def _InitSingleGrab(self):
		return
	
	def _InitProcess(self):
		return
	
	def _InitContProcess(self):
		"""
		self.mil.MdigProcess(self.MilDigitizer,\
			self.MilBufferArray,C.c_long(self.BufferLength),self.M_START,self.M_ASYNCHRONOUS,\
			self._HookProcFunc ,C.c_voidp(0))
		#self.mil.MdigProcess(self.MilDigitizer,self.MilBufferArray,C.c_long(self.BufferLength),self.M_START,self.M_DEFAULT,self._HookProcFunc ,C.c_voidp(0))
		"""
		
		#info("Call MdigProcess in _InitContProcess()")	
		
		self.mil.MdigProcess(self.MilDigitizer,\
			C.byref(self.MilBufferArray),C.c_long(self.BufferLength),\
			self.defs.M_START,self.defs.M_ASYNCHRONOUS,\
			self._HookProcFunc, self.defs.M_NULL)
	
	def _deInitSingleGrab(self):
		self.mil.MdigHalt(self.MilDigitizer)
		return
		
	def _deInitProcess(self):
		return
		
	def _deInitContProcess(self):
		"""
		self.mil.MdigProcess(self.MilDigitizer,self.MilBufferArray,\
			C.c_long(self.BufferLength),self.M_STOP,self.M_DEFAULT,\
			self._HookProcFunc,C.c_voidp(0))
			"""
			
		#info("Call MdigProcess in _deInitContProcess()")
		
		self.mil.MdigProcess(self.MilDigitizer,\
			C.byref(self.MilBufferArray),C.c_long(self.BufferLength),\
			self.defs.M_STOP,self.defs.M_DEFAULT,\
			self._HookProcFunc, self.defs.M_NULL)
		
		self.mil.MdigHalt(self.MilDigitizer)
		
	
	def lockCam(self):
		####self._busyLock.acquire()
		self._deInitModeFunc[self.modeIndx]()
		return
	
	def releaseCam(self):
		####self._busyLock.release()
		self._InitModeFunc[self.modeIndxNew]()
		return
	
	def faultFunc(self): 
		return 0
	
	def acquireFrame(self):
		self._acquireFrameFunc[self.modeIndxAcq]()
		
		
	def checkAcquisitionReady(self):
		return self._checkAcquisitionReadyFunc[self.modeIndx]()
	
	def getData(self):
		self.setAcquisitionTime()
		return self._getDataFunc[self.modeIndx]()
	

	
	def close(self):
		self._closeFunc[self.modeIndx]()
	
	def open(self):
		self._openFunc[self.modeIndx]()
		
	
	
	
	
	def changeMode(self,newModeIndx):
		#self.close ()
		
		#oldMode = self.modeIndx
		#self.modeIndx = 3 #fault mode
		
		#self.modeIndx1 = newModeIndx
		self.modeIndxNew	= newModeIndx
		self.modeIndxAcq = 4

	def setMode(self,sequentialMode = False):
		""" changes between normal sequentialMode and faster Continuous Mode,
			the sequential Mode is highly unstable! With some regions the 
			camera-acquisition will crash from time to time
			
			for this reason this function has no effect and is only present 
			as a dummy-function!!!!!
			"""
		self.sequentialMode = sequentialMode
		
		#if self.sequentialMode:
		#	self.changeMode(0)
		#else:
		#	self.changeMode(2)


	def startTiffStream(self, filename):
		self.TiffStreamFilename = filename
		self.tiffObj = TIFFStackWriter(self.TiffStreamFilename, (self.width,self.height), 0.25, dtype = N.uint16)
		self._HookFuncFunc[1]   				= self.__HookTiffFunc
		self._HookFuncFunc[2]   				= self.__ContHookTiffFunc
		#~ self.close()
		#~ self.open()
		
	def stopTiffStream(self):
		self._HookFuncFunc[1]   = self.__HookFunc
		self._HookFuncFunc[2]   = self.__HookFunc

		#~ if self.opened == True:
			#~ self.close()
			#~ self.tiffObj.close()
			#~ self.open()
		#~ else:
		self.tiffObj.close()			
		
			
	
	def setTimeout(self, timeoutTime=60000):
		""" """
		self.mil.MdigControlDouble(self.MilDigitizer, \
					C.c_long(4127L), C.c_double(timeoutTime))
	
	def setTimeoutInfinite(self):   
		self.mil.MdigControlDouble(self.MilDigitizer,\
					self.defs.M_GRAB_TIMEOUT, self.defs.M_INFINITE)
	
	
	def setUserDefinedCBFktOnReadOutFinished(self,fktPointer):
		"""defines a CBFkt which is executed after ReadOut, 
		gives back the frame and the shape as 1d - NumpyArray
		a tuple:  (dimX,dimY)  """
		self._cbFktOnReadoutFinished = fktPointer
		
			
	def abortCurrentAcquisition(self):
		""" """
		print 'Current acquisition aborted'
		
	def abort(self):
		pass
	
	
	def setMilRegion(self,width,height):
		if ((width<=self.widthMax)and(height<=self.heightMax)):
			self.width = width
			self.height = height	  
		
		return
	
	def setTriggerTimer(self, expoTimer):
		"""
		@param expoTimer: which of the digitizer's exposure timers to use. You can manipulate
		the respective timer settings by changing the DCF and/or by MdigControl commands.
		@type: int  
		
		@peter: 		Routes the P0_OPTO_AUX_IN0-Signal (HD15 connector of Solios card,
		see Solios Installation and Hardware Reference for details) to control output 1 (CC1)
		of the CameraLink port which is usually the camera trigger.
		"""
		self.expoTimer = expoTimer
		if self.expoTimer==1:
			self.mil.MdigControlDouble(self.MilDigitizer,\
								self.defs.M_CAMERALINK_CC1_SOURCE,\
								self.defs.M_GRAB_EXPOSURE_TIMER1)
		
		if self.expoTimer==2:
			self.mil.MdigControlDouble(self.MilDigitizer,\
								self.defs.M_CAMERALINK_CC1_SOURCE,\
								self.defs.M_GRAB_EXPOSURE_TIMER2)
			
	def setTimerTimes(self, activeTime, delayTime):
		"""Setting the timing of Timer 1. Before calling this function, make sure 
		there are no grabs pending or continuous grab function active. Otherwise
		calling it may result in unforeseeable behavior. 
		
		@param activeTime: Length of pulse. Depending on the camera's settings this may 
		affect the exposure time. Check the cameras timing diagram for further details!
		@type activeTime: seconds, float 
		
		@param delayTime: Time for which the signal is low. In case of a continuous mode
		timer, activeTimer+delayTime = period. For an externally triggered timer, delayTimer
		is the time from receiving the trigger signal to sending the pulse.
		@type delayTime: seconds, float 
		
		"""


		activeTime = long(activeTime*1e9) #conversion to nanoseconds
		delayTime = long(delayTime*1e9)
		self._deInitContProcess()
		self.mil.MdigControlDouble(self.MilDigitizer,\
								self.defs.M_GRAB_EXPOSURE_TIME_TIMER1,\
								C.c_double(activeTime))
		self.mil.MdigControlDouble(self.MilDigitizer,\
								self.defs.M_GRAB_EXPOSURE_TIME_DELAY_TIMER1,\
								C.c_double(delayTime))
		self._InitContProcess()

		
	def setTimerSource(self, source):
		"""setting the source of digitizer TIMER1. Before calling this function, make sure 
		there are no grabs pending or continuous grab function active. Otherwise
		calling it may result in unforeseeable behavior. 
		
		@param source: 	'continuous' - the timer calls itself after completion
						'external' - the timer is started by an P0_OPTO_AUX_IN0 signal
		@type source: string
		"""
		self._deInitContProcess()
		if source=='continuous':
			self.mil.MdigControlDouble(self.MilDigitizer,\
									self.defs.M_GRAB_EXPOSURE_SOURCE_TIMER1,\
									self.defs.M_CONTINUOUS)
		if source=='external':
			self.mil.MdigControlDouble(self.MilDigitizer,\
									self.defs.M_GRAB_EXPOSURE_SOURCE_TIMER1,\
									self.defs.M_HARDWARE_PORT6)
		self._InitContProcess()	
		
		