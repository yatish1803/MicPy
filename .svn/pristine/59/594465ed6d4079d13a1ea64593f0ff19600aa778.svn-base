import ctypes as C
import numpy as N
from MicroscopyPython.Core import info, warning

from MicroscopyPython.Cameras.SoliosMil import  SoliosMil,SoliosMilV9
from MicroscopyPython.Cameras.Camera import WaitForAcquisitionThread
class value(C.Union):
		_fields_ = [("i",C.c_long),("f",C.c_float),("p",C.c_void_p)]

	
class PFValue(C.Structure):
	_fields_ = [("value",value),("type",C.c_int),("len",C.c_int)]
	

class PF_DS1_80(SoliosMil):
	
	def __init__(self, settings, expTime = 10e-3, region = [0, 1023, 0, 1023], \
			binning = (1, 1), flipped = (False, False), maxValue = 4095, \
			sequentialMode = True):
		
		SoliosMil.__init__(self,settings)
		self.settings = settings.PF_DS1_80
		self.expTime = expTime
		self.region = region
		self.binning = N.asarray(binning)
		self.flipped = flipped
		self.sequentialMode = sequentialMode
		self.chipSize = [1024,1024]
		
		self.portOpen = False	#port is not open after initialization
		
		self.dll = C.cdll.LoadLibrary(self.settings.dllPath)
		self.v = PFValue()
		self.numOfPorts = C.c_int(0)
		self.PFport = self.settings.port
		self.InitFuncs()
		self.MagnificationObjective = 1
		#self.setParams( self.expTime, self.region, self.binning, self.sequentialMode)
	
	def InitFuncs(self):
		port = self.PFport
		assert self.OpenPort(port), "no camera accessible, check camera cable,\
									the port you are using to access the camera!"
		self.SetPropertyInt(port,"DataOutMode",0)		#OutputMode normal (no test image or sth.)
		self.SetPropertyInt(port,"DataResolution",0)	#10bit
		self.SetPropertyInt(port,"Trigger.Source",0)	#FreeRun
		self.SetPropertyInt(port,"Correction.Mode",2) 	#Offset + HotPixel
		self.setExpTime(self.expTime,wait=True)
		self.ClosePort(port)
		
		
		
	def OpenPort(self,port):
		if not self.portOpen:
			error = self.dll.pfPortInit(C.byref(self.numOfPorts))
			if error < 0:
				print self.HandleError(error)
			error =  self.dll.pfDeviceOpen(C.c_int(port))
			#self.port = C.c_int(port)
			if (error < 0):
				#print (self.HandleError(error)).value
				#this will print a "communication timeout error"
			
				self.portOpen = False
			else:
				self.portOpen = True
		return self.portOpen 
			
	def ClosePort(self,port):
		if self.portOpen:
			error =  self.dll.pfDeviceClose(C.c_int(port))
			if (error < 0):
				print (self.HandleError(error)).value
			self.portOpen = False
			
	def SetPropertyFloat(self,port,prop,val):
		t = self.dll.pfProperty_ParseName(C.c_int(port),C.c_char_p(prop))
		if (t == 0):
			print ("Property not found or bad index\n")
		else :
			self.v.type = self.dll.pfProperty_GetType(C.c_int(port),C.c_int(t))
			self.v.value.f = C.c_float(val)
			error = self.dll.pfDevice_SetProperty(C.c_int(port),C.c_int(t),C.byref(self.v))
			if (error < 0):
				print (self.HandleError(error)).value

	def SetPropertyString(self,port,prop,val):
		t = self.dll.pfProperty_ParseName(C.c_int(port),C.c_char_p(prop))
		if (t == 0):
			print ("Property not found or bad index\n")
		else :
			error = self.dll.pfDevice_SetProperty(C.c_int(port),C.c_char_p(val))
			if (error < 0):
				print (self.HandleError(error)).value

	def SetPropertyInt(self,port, prop, val):
		t = self.dll.pfProperty_ParseName(C.c_int(port),C.c_char_p(prop))
		if (t == 0):
			print ("Property not found or bad index\n")
		else :
			self.v.type = self.dll.pfProperty_GetType(C.c_int(port),C.c_int(t))
			self.v.value.i = C.c_long(val)
			error = self.dll.pfDevice_SetProperty(C.c_int(port),C.c_int(t),C.byref(self.v))
			if (error < 0):
				print (self.HandleError(error)).value

	def GetPropertyString(self,port, prop):
		t = self.dll.pfProperty_ParseName(C.c_int(port),C.c_char_p(prop))
		val = C.create_string_buffer(64)
		if (t == 0):
			print ("Property not found or bad index\n")
		else :
			error = self.dll.pfDevice_GetProperty_String(C.c_int(port),C.c_int(t),val,64)
			if (error < 0):
				print (self.HandleError(error)).value
			return val.value
	
	def GetPropertyInt(self,port,prop):
		t = self.dll.pfProperty_ParseName(C.c_int(0),C.c_char_p(prop))
		val = C.c_long(-1)
		if (t == 0) :
			print ("Property not found or bad index\n")
		else :
			error = self.dll.pfDevice_GetProperty(C.c_int(port),C.c_int(t),C.byref(self.v))
			val = self.v.value.i
			if (error < 0):
				print (self.HandleError(error)).value
			return val
	
	def GetPropertyFloat(self,port,prop):
		t = self.dll.pfProperty_ParseName(C.c_int(0),C.c_char_p(prop))
		val = C.c_float(0)
		if (t == 0) :
			print ("Property not found or bad index\n")
		else :
			error = self.dll.pfDevice_GetProperty(C.c_int(port),C.c_int(t),C.byref(self.v))
			val = self.v.value.f
			if (error < 0):
				print (self.HandleError(error)).value
			return val
			
	def HandleError(self,error):
		return C.c_char_p(self.dll.pfGetErrorString(error))
	
	def setExpTime(self,expTime,wait=True):
		port = self.PFport
		self.OpenPort(port)
		self.SetPropertyFloat(port,"ExposureTime",expTime*1000)#ms
		self.expTime = expTime
		self.ClosePort(port)
		
	def setExposureTime(self,expTime,wait=True):
		self.setExpTime(expTime,wait=wait)
	
	
	def setTrigger(self, waitForTrigger=True, polarity=False, hardwareTrigger = True):
		""" Sets the trigger status
		@param waitForTrigger: if set True, camera uses external \
			trigger signal if 
		@type waitForTrigger: Boolean
		
		@param polarity: TRUE sets the polarity to low level / low edge,
			FALSE sets it to high level / high edge.
		@type polarity: Boolean 
		@param hardwareTrigger: if hardwareTrigger is True, the Camera waits for a 
		external Trigger. Camera waits for a internal trigger Signal => triggerSoftware
		"""
		self.lockCam()
		if waitForTrigger:
			
			if hardwareTrigger:
				self.setTriggerHardware()
			else:
				self.setTriggerSoftware()
			self.setTriggerPolarity(int(polarity))
		else:
			self.setTriggerFreerun()
		
		self.releaseCam()
	def setTriggerPolarity(self,Invert):
		"""Invert specifies the trigger polarity, it can be 1 for inverted
		or 0 for not inverted. At this point I have no idea what is inverted and
		what not!
		this function is only supported with revision/firmware newer than 2"""
		
		if self.settings.version > 2:
			port = self.PFport
			self.OpenPort(port)
			self.SetPropertyInt(port,"Trigger.Invert",Invert)
			self.ClosePort(port)
	
	def setTriggerHardware(self):
		port = self.PFport
		self.OpenPort(port)
		self.SetPropertyInt(port,"Trigger.Source",2)
		self.ClosePort(port)
	
	def setTriggerSoftware(self):
		port = self.PFport
		self.OpenPort(port)
		self.SetPropertyInt(port,"Trigger.Source",1)
		self.ClosePort(port)
	
	def setTriggerFreerun(self):
		port = self.PFport
		self.OpenPort(port)
		self.SetPropertyInt(port,"Trigger.Source",0)
		self.ClosePort(port)
	
	def getReadoutTime(self):
		self.readoutTime = 0.015 #why that??
		return self.readoutTime
		
	def setAOI(self,region):
		self.setPFRegion(region)
		
	
	def setPFRegion(self,region):
		"""checks if version of camera allows specific cameraRegion, 
		if the version is  higher than 2 it is possible to set in the vertical
		every region from 0 to 1023, in horizontal direction only multiplies from 
		4 are possible"""
		if self.settings.version > 2:
		
			port = self.PFport
			self.OpenPort(port)
			
			self.region = N.array(region, dtype = N.int)
			self.cameraRegion = N.array(region, dtype = N.int)
			self.SetPropertyInt(port,"Window.X",region[2])
			#if (error < 0):
			#   print (self.HandleError(error)).value
			
			self.SetPropertyInt(port,"Window.W",(region[3] - region[2]+1))
			#if (error < 0):
			#   print (self.HandleError(error)).value
				
			self.SetPropertyInt(port,"Window.Y",region[0])
			#if (error < 0):
			#  print (self.HandleError(error)).value
			
			self.SetPropertyInt(port,"Window.H",(region[1] - region[0]+1))
			#if (error < 0):
			#   print (self.HandleError(error)).value
			
			
			self.cameraRegion[2]   = self.GetPropertyInt(port,"Window.X")
			self.cameraRegion[0]   = self.GetPropertyInt(port,"Window.Y")
			
			self.width   	= self.GetPropertyInt(port,"Window.W")
			self.height  	= self.GetPropertyInt(port,"Window.H")
			
			self.cameraRegion[3] = (self.cameraRegion[2] + self.width -1)
			self.cameraRegion[1] = (self.cameraRegion[0] + self.height -1)
			self.ClosePort(port)
		
		else:
			
			self.cameraRegion = N.array([0,1023,0,1023])
			self.region		  = N.array([0,1023,0,1023]) 
		#self.setMilRegion(self.width,self.height)
		
		
	
	def setParams(self, expTime, region, binning, sequentialMode):
		"""sets params like exposureTime and region, locks the camera for the time the settings are applied, because
		image and acquisition and settings must not take place in the same time"""
		
		self.lockCam()
		self.setExpTime(expTime,False)
		
		self.setPFRegion(region)
		self.releaseCam()
		return
	
	def setOutputMode(self,mode):
		"""set test output mode for testing purposes:
		mode 0 is normal mode, mode 1 shows stripes and 
		in mode 2 the intensity is incremented by 1 from left to right """
		port = self.PFport
		self.OpenPort(port)
		self.SetPropertyInt(port,"DataOutMode",mode)
		self.ClosePort(port)
		
		
	def setCorrectionMode(self,mode):
		"""
		set the correction mode.
		
		@param mode: 	correction mode, one of the follwing values:
						0 = Off
						1 = Offset
						2 = Offset + Hotpixel
						3 = Hotpixel
						4 = Offset + Gain
						5 = Offset + Gain + HotPixel
		@type mode:		int
		"""
		port = self.PFport
		self.OpenPort(port)
		self.SetPropertyInt(port,"Correction.Mode",mode)
		self.ClosePort(port)



class PF_DS1_80_MIL9(SoliosMilV9):
	
	def __init__(self, settings, expTime = 10e-3, region = [0, 1023, 0, 1023], \
			binning = (1, 1), flipped = (False, False), maxValue = 4095, \
			sequentialMode = True):
		
		SoliosMilV9.__init__(self,settings)
		self.settingsSolios = settings
		self.settings = settings.PF_DS1_80
		self.expTime = expTime
		self.region = region
		self.binning = N.asarray(binning)
		self.flipped = flipped
		self.sequentialMode = sequentialMode
		self.chipSize = [1024,1024]
		
		self.shift=self.settings.shift
				
		self.magnification = self.settings.magnification
		self.magnificationObjective = self.settings.magnificationObjective
		self.magnificationLens = self.settings.magnificationLens
		self.bitDepth = self.settings.bitDepth
		self.maxValue = 2**(self.bitDepth) 
		
		# extra timeout maximum for [freeRun, frameGrabberTrigger, externalTrigger] in s
		self.CameraManagerTimeout = [0,3600,3600]
		
	
		self.portOpen = False	#port is not open after initialization
		
		self.dll = C.cdll.LoadLibrary(self.settings.dllPath)
		self.v = PFValue()
		self.numOfPorts = C.c_int(0)
		self.PFport = self.settings.port
		self.InitFuncs()
		
		#self.waitForAcquisition = self.checkAcquisitionReady
	
	def InitFuncs(self):
		port = self.PFport
		try:
			if not self.OpenPort(port):
				raise EnvironmentError, 'Error opening port of PhotonFocus camera'
			self.SetPropertyInt(port,"DataOutMode",0)		#OutputMode normal (no test image or sth.)
			self.SetPropertyInt(port,"DataResolution",0)	#10bit
			self.SetPropertyInt(port,"Trigger.Source",0)	#FreeRun
			self.SetPropertyInt(port,"Correction.Mode",2) 	#Offset + HotPixel
			self.setExpTime(self.expTime,wait=True)
			self.ClosePort(port)
		except EnvironmentError:
			warning("PhotonFocus warning: Error opening camera -> return!")
			return
		
		
	def OpenPort(self,port):
		if not self.portOpen:
			error = self.dll.pfPortInit(C.byref(self.numOfPorts))
			if error < 0:
				print self.HandleError(error)
			error =  self.dll.pfDeviceOpen(C.c_int(port))
			#self.port = C.c_int(port)
			if (error < 0):
				#print (self.HandleError(error)).value
				#this will print a "communication timeout error"
			
				self.portOpen = False
			else:
				self.portOpen = True
		return self.portOpen 
			
	def ClosePort(self,port):
		if self.portOpen:
			error =  self.dll.pfDeviceClose(C.c_int(port))
			if (error < 0):
				print (self.HandleError(error)).value
			self.portOpen = False
			
	def SetPropertyFloat(self,port,prop,val):
		t = self.dll.pfProperty_ParseName(C.c_int(port),C.c_char_p(prop))
		if (t == 0):
			print ("Property not found or bad index\n")
		else :
			self.v.type = self.dll.pfProperty_GetType(C.c_int(port),C.c_int(t))
			self.v.value.f = C.c_float(val)
			error = self.dll.pfDevice_SetProperty(C.c_int(port),C.c_int(t),C.byref(self.v))
			if (error < 0):
				print (self.HandleError(error)).value

	def SetPropertyString(self,port,prop,val):
		t = self.dll.pfProperty_ParseName(C.c_int(port),C.c_char_p(prop))
		if (t == 0):
			print ("Property not found or bad index\n")
		else :
			error = self.dll.pfDevice_SetProperty(C.c_int(port),C.c_char_p(val))
			if (error < 0):
				print (self.HandleError(error)).value

	def SetPropertyInt(self,port, prop, val):
		t = self.dll.pfProperty_ParseName(C.c_int(port),C.c_char_p(prop))
		if (t == 0):
			print ("Property not found or bad index\n")
		else :
			self.v.type = self.dll.pfProperty_GetType(C.c_int(port),C.c_int(t))
			self.v.value.i = C.c_long(val)
			error = self.dll.pfDevice_SetProperty(C.c_int(port),C.c_int(t),C.byref(self.v))
			if (error < 0):
				print (self.HandleError(error)).value

	def GetPropertyString(self,prop):
		port = self.PFport
		self.OpenPort(port)
		t = self.dll.pfProperty_ParseName(C.c_int(port),C.c_char_p(prop))
		val = C.create_string_buffer(64)
		if (t == 0):
			print ("Property not found or bad index\n")
		else :
			error = self.dll.pfDevice_GetProperty_String(C.c_int(port),C.c_int(t),val,64)
			if (error < 0):
				print (self.HandleError(error)).value
			return val.value
		self.ClosePort(port)
	
	def GetPropertyInt(self,prop):
		port = self.PFport
		self.OpenPort(port)
		t = self.dll.pfProperty_ParseName(C.c_int(port),C.c_char_p(prop))
		val = C.c_long(-1)
		if (t == 0) :
			print ("Property not found or bad index\n")
		else :
			error = self.dll.pfDevice_GetProperty(C.c_int(port),C.c_int(t),C.byref(self.v))
			val = self.v.value.i
			if (error < 0):
				print (self.HandleError(error)).value
			return val
		self.ClosePort(port)
	
	def GetPropertyFloat(self,prop):
		port = self.PFport
		self.OpenPort(port)
		t = self.dll.pfProperty_ParseName(C.c_int(port),C.c_char_p(prop))
		val = C.c_float(0)
		if (t == 0) :
			print ("Property not found or bad index\n")
		else :
			error = self.dll.pfDevice_GetProperty(C.c_int(port),C.c_int(t),C.byref(self.v))
			val = self.v.value.f
			if (error < 0):
				print (self.HandleError(error)).value
			return val
		self.ClosePort(port)
			
	def HandleError(self,error):
		return C.c_char_p(self.dll.pfGetErrorString(error))
	
	def setExpTime(self,expTime,wait=True):
		port = self.PFport
		self.OpenPort(port)
		self.SetPropertyFloat(port,"ExposureTime",expTime*1000)#ms
		self.expTime = expTime
		self.ClosePort(port)
		
	def setExposureTime(self,expTime,wait=True):
		self.setExpTime(expTime,wait=wait)
	
	
	def setTrigger(self, source = 2, interleave=False, polarity=False):
		""" Sets the trigger status
		@param source: 	source, one of the follwing values:
						0 = Free_Running
						1 = Interface_Trigger
						2 = IO_Trigger
		@type source:		int
		@param interleave: TRUE enables simultaneous readout.
		@type polarity: Boolean
		@param polarity: TRUE sets the polarity to low level / low edge,
			FALSE sets it to high level / high edge.
		@type polarity: Boolean
		"""
		
		self.OpenPort(self.PFport)
		self.SetPropertyInt(self.PFport,"Trigger.Source",source)
		self.SetPropertyInt(self.PFport,"Trigger.Interleave",int(interleave)) 
		if self.settings.version > 2:
			self.SetPropertyInt(self.PFport,"Trigger.Invert",int(polarity))
		self.ClosePort(self.PFport)
					
	def getReadoutTime(self):
		self.readoutTime = 0.015 #why that?? -> manual: FullChip readoutTime  is 13.3 ms, 1.7ms is for frame grabber delay 
		return self.readoutTime
		
	def setAOI(self,region):
		self.setPFRegion(region)
		
	def setPFRegion(self,region):
		"""checks if version of camera allows specific cameraRegion, 
		if the version is  higher than 2 it is possible to set in the vertical
		every region from 0 to 1023, in horizontal direction only multiplies from 
		4 are possible
						
		As for version 2 the possibility for choosing a Window.Mode
		is available, but not implemented, as is always starts in the top left 
		corner"""
		
		
		if self.settings.version > 2:
		
			port = self.PFport
			self.OpenPort(port)
			
			self.region = N.array(region, dtype = N.int)
			self.cameraRegion = N.array(region, dtype = N.int)
			self.SetPropertyInt(port,"Window.X",region[2])
			#if (error < 0):
			#   print (self.HandleError(error)).value
			
			self.SetPropertyInt(port,"Window.W",(region[3] - region[2]+1))
			#if (error < 0):
			#   print (self.HandleError(error)).value
				
			self.SetPropertyInt(port,"Window.Y",region[0])
			#if (error < 0):
			#  print (self.HandleError(error)).value
			
			self.SetPropertyInt(port,"Window.H",(region[1] - region[0]+1))
			#if (error < 0):
			#   print (self.HandleError(error)).value
			
			
			self.cameraRegion[2]   = self.GetPropertyInt(port,"Window.X")
			self.cameraRegion[0]   = self.GetPropertyInt(port,"Window.Y")
			
# 			self.width   	= self.GetPropertyInt(port,"Window.W")
			self.height  	= self.GetPropertyInt(port,"Window.H")
			
# 			self.cameraRegion[3] = (self.cameraRegion[2] + self.width -1)
			self.cameraRegion[1] = (self.cameraRegion[0] + self.height -1)
			self.ClosePort(port)
		
		else:
			
			self.cameraRegion = N.array([0,1023,0,1023])
			self.region		  = N.array([0,1023,0,1023]) 
		#self.setMilRegion(self.width,self.height)
				
		
	
	def setParams(self, expTime, region, binning, sequentialMode):
		"""sets params like exposureTime and region, locks the camera for the time the settings are applied, because
		image and acquisition and settings must not take place in the same time"""
		
		self.lockCam()
		self.setExpTime(expTime,False)
		
		self.setPFRegion(region)
		self.releaseCam()
		return
	
	def setOutputMode(self,mode):
		"""set test output mode for testing purposes:
		mode 0 is normal mode, mode 1 shows stripes and 
		in mode 2 the intensity is incremented by 1 from left to right """
		port = self.PFport
		self.OpenPort(port)
		self.SetPropertyInt(port,"DataOutMode",mode)
		self.ClosePort(port)
		
		
	def setCorrectionMode(self,mode):
		"""
		set the correction mode.
		
		@param mode: 	correction mode, one of the follwing values:
						0 = Off
						1 = Offset
						2 = Offset + Hotpixel
						3 = Hotpixel
						4 = Offset + Gain
						5 = Offset + Gain + HotPixel
		@type mode:		int
		"""
		port = self.PFport
		self.OpenPort(port)
		self.SetPropertyInt(port,"Correction.Mode",mode)
		self.ClosePort(port)
			
		
