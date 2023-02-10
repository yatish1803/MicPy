'''
Created on 05.10.2016

@author: Anjan

Reference : Confocal
'''


import	numpy as N
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt
import math
import time as T
import threading as Th
import	matplotlib.pyplot as P
import	sys, os
import wx


import MicroscopyPython as M

from MicroscopyPython import Utilities, NIDAQmx, Settings	
from MicroscopyPython.Core import info, warning		

import MicroscopyPython.DataStructures.HDF5ImageStack as hdf5

from Theory import Physics as Ph
from MicroscopyPython.Displays.Direct2dWindow import numpyArrayToBitmap

class ConfocalMicroscopeControler:
	def __init__(self):
		'''This class regulates the cooperation of instances of different MiserbMicrospoes subclasses.  
		'''
	
		self.micStateEvents = {
 		'micOn' : Th.Event(),
 		'micInUse' : Th.Event(),
 		'planeImaging' : Th.Event(),
 		'stopStackImaging' : Th.Event(),
 		'stackImagingStoped' : Th.Event(),
 		'timedStackImaging' : Th.Event(),
 		'timedStackImagingCanBeStoped' : Th.Event(),
 		'stackImaging' : Th.Event()}
		
		self.micStateEvents['micInUse'].clear()
		self.micStateEvents['planeImaging'].clear()
		self.micStateEvents['stackImaging'].clear()
		self.micStateEvents['stackImagingStoped'].set()
		self.micStateEvents['stopStackImaging'].clear()
		self.micStateEvents['micOn'].set()
		self.micStateEvents['timedStackImaging'].clear()
		self.micStateEvents['timedStackImagingCanBeStoped'].clear()

class ConfocalMicroscopeImagePlane:

	def __init__(self, cameraManager, NPFSMPositioner, cam, ConfocalMicroscopeControler):
		'''This class just scans the Beam syncronized with the camera   		
		
		NPFSMPositioner:	analog Positioner of the scanmirror
		cameraManager:		controlls ToDo list of camera					
		laserUnit:			controller of the AOTF
		cam:                Camera
		AU:					Align Unit
		beamControlWindow:  Neaded to know the actual beam
		settings:   settings
		laserUnit:  laserUnit
		'''
		
		self.cameraManager = cameraManager
		self.cam=cam
		self.NPFSMPositioner = NPFSMPositioner
		self.ConfocalMicroscopeControler = ConfocalMicroscopeControler
		
		
		# fill itemList of cameraManager
		self.cameraManager.setState('off')
		if not self.cameraManager.todoItems.has_key('startScanPlane'):
			self.cameraManager.insertTodoItem('startScanPlane', 0,self.startScan)	
		self.cameraManager.setState('on')
		
		#init 
		self.exposureTime=0.002  #exposure time in ms
		self.slitWidth=4     #slit width in pixel size init = 4
		self.error_list=[]

	def setExpTime(self, expTime):
		'''Sets the exposure time in ms'''
		if expTime<self.cam.settings.exposureTimeMin:
			expTime2=self.cam.settings.exposureTimeMin
		elif expTime>self.cam.settings.exposureTimeMax: 
			expTime2=self.cam.settings.exposureTimeMax
		else:	
			expTime2=expTime		
		
		#adapt silt width
		self.slitSpeed=self.slitWidth*self.cam.magnification[0]/expTime2
		self.slitSpeedChip=self.slitWidth*self.cam.pixelSize/expTime2
		if self.slitSpeedChip< 0.006474103585657371:
			slitWidth=N.ceil(0.006474103585657371/(self.cam.pixelSize/self.exposureTime))
			self.exposureTime=expTime2
			self.slitWidth=slitWidth
		elif self.slitSpeed*self.cam.pixelSize/N.abs(self.cam.magnification[0])> 0.667:
			slitWidth=N.floor(0.667/(self.cam.pixelSize/self.exposureTime))
			self.exposureTime=expTime2
			self.slitWidth=slitWidth
		else:
			self.exposureTime=expTime2
		
	def setSlitWidth(self, slitWidth):
		'''Sets the slit width time in pixel'''
		if slitWidth<1:
			slitWidth2=1.0
		else:
			slitWidth2=N.round(slitWidth)
					
		#adapt exposure Time
		self.slitSpeed=slitWidth2*self.cam.magnification[0]/self.exposureTime
		self.slitSpeedChip=slitWidth2*self.cam.pixelSize/self.exposureTime
		if self.slitSpeed*self.cam.pixelSize/N.abs(self.cam.magnification[0])< 0.006474103585657371:
			expTime=slitWidth2*self.cam.pixelSize/0.006474103585657371
			if expTime<self.cam.settings.exposureTimeMin:
				self.exposureTime=self.cam.settings.exposureTimeMin
				self.slitWidth=1
			elif expTime>self.cam.settings.exposureTimeMax: 
				info('Microscope: Slit width to big!') 
			else:
				self.slitWidth=slitWidth2
				self.exposureTime=expTime
		elif self.slitSpeed*self.cam.pixelSize/N.abs(self.cam.magnification[0])> 0.667:
			expTime=slitWidth2*self.cam.pixelSize/0.667
			if expTime<self.cam.settings.exposureTimeMin:
				self.exposureTime=self.cam.settings.exposureTimeMin
				self.slitWidth=1
			elif expTime>self.cam.settings.exposureTimeMax: 
				info('Microscope: Slit width to big!') 
			else:
				self.slitWidth=slitWidth2
				self.exposureTime=expTime
		else:
			self.slitWidth=slitWidth2	
		
			
	def getExpTimeMs(self):
		return self.exposureTime*10**3
	
	def getSlitWidthPix(self):
		return self.slitWidth
	
	def getSlitWidthUm(self):
		return self.slitWidth*self.cam.magnification[0]*10**6
	
	def setAnalogOutputSignal(self):
		""" Calculates the output Data for plane imaging
  		"""
		'Changed the code here'	
		#generate output task
		self.sampleRateSpecified=10000 #period equal to minimum camera readout time #self.galvoPositioner.sampleRate
		self.sampleNumberMax=3*self.sampleRateSpecified  #maximum Length of Sample assumed as 3s (slowest scan=2.048s)
		channels = [self.NPFSMPositioner.settings.channels[0]]
		channelRanges = N.array([[-10,10]])
		device = self.cam.settings.device
		lines= self.cam.settings.channels
		port = self.cam.settings.port
				
		self.analogOutput = NIDAQmx.NIDAQmxOutputTask("anaOut", 1, channels,channelRanges, self.sampleRateSpecified,self.sampleNumberMax,False, scopeWindow = None)
		
		self.digitalOutput = NIDAQmx.NIDAQmxDigitalOutputTask("digOut", device, port, lines)
		self.digitalOutput.setTiming(self.sampleRateSpecified, self.sampleNumberMax, False, clock='/Dev1/ao/SampleClock')		

		self.sampleRateActual=self.analogOutput.getSampleRate()		
		self.calcAnalogOutputSignal()	
		
		self.digitalOutput.setData(self.digtalOutputData,autostart=False)			
		self.analogOutput.setData(self.analogOutputData,autostart=False)
				

	def getNPFSMOffset(self):
		self.camframe = self.cam.frame
		self.sum_in_y = N.sum(self.camframe, axis = 0)
		self.maxpos =self.sum_in_y.index(max(self.sum_in_y))
		self.NPFSMOff = self.maxpos*N.abs(self.cam.magnification[0])-(self.cam.chipSize[0]*self.cam.magnification[0]/2)
		return self.NPFSMOff
		
		
		
	
	def calcAnalogOutputSignal(self):
		
		#calculate scan range (for explanation see diagram labbook Tobias Meinert 13/09/25) 
		self.scanAreaExtention=self.exposureTimeActual*self.slitSpeedActual/2.0-N.abs(self.cam.magnification[0])/2.0
		self.lowerBound=(self.cam.region[0]-self.cam.chipSize[0]/2)*N.abs(self.cam.magnification[0])-self.scanAreaExtention
		self.upperBound=((self.cam.region[1]+1)-self.cam.chipSize[0]/2)*N.abs(self.cam.magnification[0])+self.scanAreaExtention
		self.scanArea=self.upperBound-self.lowerBound
		
		
		self.NPFSMOff=0
		
		
				
		#calculate time segments and number of samples per time segment (for explanation see diagram labbook Tobias Meinert 13/09/25)  
		self.cam.getLightsheetSpeed(mode='DCAM_IDPROP_INTERNAL_LINEINTERVAL')
		self.timeWait=9.5*self.cam.lightsheetLineinterval
		self.timeScan=(self.scanArea)/self.slitSpeedActual
		self.timeMoveBack=2e-3
		self.timeWaitRestart=0.5
		self.timeTotal=self.timeWait+self.timeScan+self.timeMoveBack+self.timeWaitRestart
		
		self.sampleNumberWait=N.round(self.timeWait*self.sampleRateActual)
		self.sampleNumberScan=N.round(self.timeScan*self.sampleRateActual)
		self.sampleNumberMoveBack=N.round(self.timeMoveBack*self.sampleRateActual)
		self.sampleNumberWaitRestart=N.round(self.timeWaitRestart*self.sampleRateActual)
		self.sampleNumberTotal=self.sampleNumberWait+self.sampleNumberScan+self.sampleNumberMoveBack+self.sampleNumberWaitRestart
		
		#generate mirror wave						
		self.waveWaitMeter=N.ones(self.sampleNumberWait)*self.lowerBound
		
		stepSize=(self.scanArea)/(self.sampleNumberScan-1.0)
		self.waveScanMeter=N.arange(self.lowerBound,self.upperBound+stepSize/2.0,stepSize)
		
		
		stepSize=(self.scanArea)/(self.sampleNumberMoveBack-1.0)
		self.waveMoveBackMeter=N.arange(self.lowerBound,self.upperBound+stepSize/2.0,stepSize)[::-1]
		
		self.waveWaitRestartMeter=N.ones(self.sampleNumberWaitRestart)*self.lowerBound
		
		self.waveNPFSMPositionerMeter=N.append(N.append(N.append(self.waveWaitMeter,self.waveScanMeter),self.waveMoveBackMeter),self.waveWaitRestartMeter)+self.NPFSMOff
		
		#Changed the code Here
		
		self.scanMinPos =  self.NPFSMPositioner.settings.coordinateRanges[0][0]
		self.scanMaxPos =  self.NPFSMPositioner.settings.coordinateRanges[1][0]
		
		self.waveNPFSMPositionerMeter_bound =[self.scanMinPos if x<self.scanMinPos else self.scanMaxPos if  x>self.scanMaxPos  else x for x in self.waveNPFSMPositionerMeter]
		
		self.waveNPFSMPositionerVolt=N.zeros((1,self.sampleNumberTotal), dtype=N.float)
		self.waveNPFSMPositionerVolt[0,:]=N.array(self.waveNPFSMPositionerMeter_bound)*self.NPFSMPositioner.coordinateToChannelMapping[0,1]
				
		
		
		#generate camera trigger
		self.camTrigger=N.zeros((1,self.sampleNumberTotal), dtype=N.uint8)
		self.camTrigger[0,:]=N.append(N.ones(self.sampleNumberWait+self.sampleNumberScan),N.zeros(self.sampleNumberMoveBack+self.sampleNumberWaitRestart))
		#self.camtriggerVolt=self.camTrigger*self.cam.settings.triggerVoltage
		
					
		#combine data
		self.analogOutputData=self.waveNPFSMPositionerVolt
		self.digtalOutputData=self.camTrigger

		
	def prepareCamera(self):
		
		#set exposure time		
		self.exposureTimeOld=self.cam.getExposureTime()
		self.cam.setExposureTime(self.exposureTime)
		self.exposureTimeActual=self.cam.getExposureTime()
		#set camera to light-sheet mode
		self.slitSpeed=self.slitWidth*N.abs(self.cam.magnification[0])/self.exposureTimeActual
		self.cam.setSensorMode('PROGRESSIVE')
		self.cam.setLightsheetSpeed(self.slitSpeed*self.cam.pixelSize/N.abs(self.cam.magnification[0]))
		self.cam.getLightsheetSpeed()
		self.cam.setReadoutDirection('FORWARD')
		self.slitSpeedActual=self.cam.lightsheetSpeed*N.abs(self.cam.magnification[0])/self.cam.pixelSize
		self.exposureTimeActual=self.cam.getExposureTime() #this value is changed by setting the light-sheet speed
				
	def startScan(self):
		self.analogOutput.stop()
		self.digitalOutput.stop()
		self.analogOutput.start()
		self.digitalOutput.start()
		
	def start(self):
		
		if self.ConfocalMicroscopeControler.micStateEvents['micInUse'].isSet(): 
			info('Microscope: Not able to start! Microscope in use!')
		else:
			self.ConfocalMicroscopeControler.micStateEvents['micInUse'].set()
			self.ConfocalMicroscopeControler.micStateEvents['planeImaging'].set()
			info('Microscope: Plane imaging started!')
			self.cameraManager.setState('off')
			self.NPFSMPositioner.close()
			#self.laserUnit.close()
			self.prepareCamera()
			self.setAnalogOutputSignal()
			#switch to external triggering !hast do be done after self.setAnalogOutputSignal()!
			self.cam.setTrigger('EXTERNAL')
			self.cameraManager.switchOnTodoItems(['startScanPlane'],True)
			self.cameraManager.switchOnTodoItems(['startAcquisition'],False)	
			self.cameraManager.setState('on')
			
			
	def stop(self):
		
		if self.ConfocalMicroscopeControler.micStateEvents['planeImaging'].isSet(): 
			info('Microscope: Plane imaging stopped!')
			self.ConfocalMicroscopeControler.micStateEvents['micInUse'].clear()
			self.ConfocalMicroscopeControler.micStateEvents['planeImaging'].clear()
			self.cameraManager.setState('off')
			if self.digitalOutput:
				self.digitalOutput.stop()
				del self.digitalOutput #.clear()
			if self.analogOutput:
				self.analogOutput.stop()
				del self.analogOutput #.clear()
			self.cam.setTrigger(self.cam.settings.defaultTrigger)
			self.cam.setSensorMode('AREA')
			self.cameraManager.switchOnTodoItems(['startScanPlane'],False)
			self.cameraManager.switchOnTodoItems(['startAcquisition'],True)	
			self.cameraManager.setState('on')
			self.cameraManager.setExpTime(self.exposureTimeOld,waitForSuccess = False)
			self.NPFSMPositioner.close()
			self.NPFSMPositioner.open()
		else:
			info('Microscope: Not able to stop plane imaging! Plane Imaging is not running!')

