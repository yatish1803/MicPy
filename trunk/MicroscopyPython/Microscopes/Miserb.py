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

from MicroscopyPython import Utilities, NIDAQmx	
from MicroscopyPython.Core import info, warning		

import MicroscopyPython.DataStructures.HDF5ImageStack as hdf5

from Theory import Physics as Ph
from MicroscopyPython.Displays.Direct2dWindow import numpyArrayToBitmap


class MiserbMicroscopeControler:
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
 		'stackImaging' : Th.Event(),
 		'stackImagingTimer' : Th.Event()}
		
		self.micStateEvents['micInUse'].clear()
		self.micStateEvents['planeImaging'].clear()
		self.micStateEvents['stackImaging'].clear()
		self.micStateEvents['stackImagingTimer'].clear()
		self.micStateEvents['stackImagingStoped'].set()
		self.micStateEvents['stopStackImaging'].clear()
		self.micStateEvents['micOn'].set()
		self.micStateEvents['timedStackImaging'].clear()
		self.micStateEvents['timedStackImagingCanBeStoped'].clear()
		
class MiserbMicroscope:

	def __init__(self, cameraManager, galvoPositioner, cam, AU, MiserbMicroscopeControler, beamControlWindow, settings, laserUnit):
		'''This is the class to use Miserb Microscope
 	
		galvoPositioner:	analog Positioner of the scanmirror
		cameraManager:		controlls ToDo list of camera					
		cam:                Camera
		AU:					Align Unit
		MiserbMicroscopeControler: Controlls the cooperation of instances of different MiserbMicrospoes subclasses 
		beamControlWindow:  Neaded to know the actual beam
		settings:   settings
		laserUnit:  laserUnit
		'''
		self.galvoPositioner = galvoPositioner
		self.cameraManager = cameraManager
		self.cam=cam
		self.AU=AU
		self.MiserbMicroscopeControler=MiserbMicroscopeControler
		self.beamControlWindow=beamControlWindow	
		self.settings=settings
		self.laserUnit=laserUnit
		
		self.liveImage=True
		
	def checkSlitWidth(self, expTime, slitWidth):
		slitSpeedChip=slitWidth*self.cam.pixelSize/expTime
		if slitSpeedChip< self.cam.settings.minSlitSpeed:
			slitWidth2=N.ceil(self.cam.settings.minSlitSpeed/(self.cam.pixelSize/expTime))
		elif slitSpeedChip> self.cam.settings.maxSlitSpeed:	
			slitWidth2=N.floor(self.cam.settings.maxSlitSpeed/(self.cam.pixelSize/expTime))
		else:
			slitWidth2=slitWidth
		return slitWidth2
	
	def checkExpTimeNewSlit(self, expTime, slitWidth):
		slitSpeedChip=slitWidth*self.cam.pixelSize/expTime
		if slitSpeedChip<self.cam.settings.minSlitSpeed:
			expTime2=slitWidth*self.cam.pixelSize/self.cam.settings.minSlitSpeed
		elif slitSpeedChip> self.cam.settings.maxSlitSpeed:	
			expTime2=slitWidth*self.cam.pixelSize/self.cam.settings.maxSlitSpeed
		else:
			expTime2=expTime
		return expTime2
		
	def checkExpTimeNewTime(self, expTime, slitWidth):
		setLineinterval=expTime/slitWidth
		if expTime<setLineinterval:
			expTime2=setLineinterval
		elif expTime>setLineinterval*(self.cam.dataSize[0]+9):
			expTime2=setLineinterval*(self.cam.dataSize[0]+9)
		else:
			expTime2=expTime	
		return expTime2
	
	def setLiveImage(self, liveImage):
		self.liveImage=liveImage
	
	def getLiveImage(self):
		return self.liveImage
	
class MiserbMicroscopeImagePlane(MiserbMicroscope):

	def __init__(self, cameraManager, galvoPositioner, laserUnit, cam, AU, beamController, MiserbMicroscopeControler, beamControlWindow, settings):
		'''This class just scans the Beam syncronized with the camera   		
		
		galvoPositioner:	analog Positioner of the scanmirror
		cameraManager:		controlls ToDo list of camera					
		laserUnit:			controller of the AOTF
		cam:                Camera
		AU:					Align Unit
		beamControlWindow:  Neaded to know the actual beam
		settings:   settings
		laserUnit:  laserUnit
		'''
		
		MiserbMicroscope.__init__(self, cameraManager, galvoPositioner, cam, AU, MiserbMicroscopeControler, beamControlWindow, settings, laserUnit)
		
		# fill itemList of cameraManager
		self.cameraManager.setState('off')
		if not self.cameraManager.todoItems.has_key('startScanPlane'):
			self.cameraManager.insertTodoItem('startScanPlane', 0,self.startScan)	
		self.cameraManager.setState('on')
		
		#init 
		self.exposureTime=0.002  #exposure time in ms
		self.slitWidth=4     #slit width in pixel size
		
		self.error_list=[]
			
	def setExpTime(self, expTime):
		'''Sets the exposure time in s'''
		if expTime<self.cam.settings.minLineInterval:
			expTime2=self.cam.settings.minLineInterval
		else:
			expTime2=expTime
			
		dataCorrect=False
		slitWidthOld=self.slitWidth
		expTimeOld=expTime2
		j=0
		while (dataCorrect==False) & (j<3):
			slitWidthNew=self.checkSlitWidth(expTimeOld, slitWidthOld)
			expTimeNew=self.checkExpTimeNewTime(expTimeOld, slitWidthNew)
			dataCorrect=(slitWidthNew==slitWidthOld)&(expTimeNew==expTimeOld)
			slitWidthOld=slitWidthNew
			expTimeOld=expTimeNew
			if dataCorrect==False: 
				j=j+1
		if j==3:
			info('Microscope: No possible combination of Exposure Time and Slit Width found!')
		else:
			self.exposureTime=expTimeOld
			self.slitWidth=slitWidthOld

		
	def setSlitWidth(self, slitWidth):
		'''Sets the slit width time in pixel'''
		if slitWidth<1:
			slitWidth2=1.0
		elif slitWidth>self.cam.dataSize[0]:
			slitWidth2=self.cam.dataSize[0]
		else:
			slitWidth2=N.round(slitWidth)
		
		dataCorrect=False
		slitWidthOld=slitWidth2
		expTimeOld=self.exposureTime
		j=0
		while (dataCorrect==False) & (j<3):
			expTimeNew1=self.checkExpTimeNewSlit(expTimeOld, slitWidthOld)
			expTimeNew2=self.checkExpTimeNewTime(expTimeNew1, slitWidthOld)
			dataCorrect=(expTimeNew1==expTimeOld)&(expTimeNew1==expTimeOld)
			expTimeOld=expTimeNew2
			if dataCorrect==False: 
				j=j+1
		if j==3:
			info('Microscope: No possible combination of Exposure Time and Slit Width found!')
		else:
			self.exposureTime=expTimeOld
			self.slitWidth=slitWidthOld
								
	def getExpTimeMs(self):
		return self.exposureTime*10**3
	
	def getSlitWidthPix(self):
		return self.slitWidth
	
	def getSlitWidthUm(self):
		return self.slitWidth*self.cam.magnification[0]*10**6
	
	def setAnalogOutputSignal(self, recalcOutputSignal=True):
		""" Calculates the output Data for plane imaging
  		"""
			
		#generate output task
		self.sampleRateSpecified=10000 #period equal to minimum camera readout time #self.galvoPositioner.sampleRate
		self.sampleNumberMax=3*self.sampleRateSpecified  #maximum Length of Sample assumed as 3s (slowest scan=2.048s)
		channels = [self.galvoPositioner.settings.channels[0],self.cam.settings.channels[0]]
		channelRanges = N.array([[-10,10],[-10,10]])
		
		try:
			self.analogOutput = NIDAQmx.NIDAQmxOutputTask("anaOut", 1, channels,channelRanges, self.sampleRateSpecified,self.sampleNumberMax,False, scopeWindow = None)
		except:
			self.analogOutput = NIDAQmx.NIDAQmxOutputTask("anaOut2", 1, channels,channelRanges, self.sampleRateSpecified,self.sampleNumberMax,False, scopeWindow = None)
		device=self.laserUnit.settings.device
		port=self.laserUnit.settings.port
		lines=self.laserUnit.settings.lines
		try:
			self.digitalOutput = NIDAQmx.NIDAQmxDigitalOutputTask("digOut", device, port, lines)
			self.digitalOutput.setTiming(self.sampleRateSpecified, self.sampleNumberMax, False, clock='/Dev1/ao/SampleClock')
		except:
			self.digitalOutput = NIDAQmx.NIDAQmxDigitalOutputTask("digOut", device, port, lines)
			self.digitalOutput.setTiming(self.sampleRateSpecified, self.sampleNumberMax, False, clock='/Dev1/ao/SampleClock')
				
		self.sampleRateActual=self.analogOutput.getSampleRate()	
		
		if recalcOutputSignal:
			self.calcAnalogOutputSignal()
		
		# By unknown reason one in roughly 500 times set data to the outputtask causes a strange error.
		# Deleting and reinitiate the outputtask solves the problem 
		
		try:
			self.digitalOutput.setData(self.digtalOutputData,autostart=False)
		except Exception as err:
			info('MicPlane: New entry in Error list.')	
			self.error_list.append('Error setting yPos:' + str(err))
			if self.digitalOutput:
				self.digitalOutput.stop()
				del self.digitalOutput 
			self.digitalOutput.setData(self.digtalOutputData,autostart=False)
		try:
			self.analogOutput.setData(self.analogOutputData,autostart=False)	
		except Exception as err:
			info('MicPlane: New entry in Error list.')	
			self.error_list.append('Error setting yPos:' + str(err))
			if self.analogOutput:
				self.analogOutput.stop()
				del self.analogOutput 
			self.analogOutput.setData(self.analogOutputData,autostart=False)	

	
	def calcAnalogOutputSignal(self):
		
		#calculate scan range (for explanation see diagram labbook Tobias Meinert 13/09/25) 
		self.scanAreaExtention=self.exposureTimeActual*self.slitSpeedActual/2.0-N.abs(self.cam.magnification[0])/2.0
		self.lowerBound=(self.cam.region[0]-self.cam.chipSize[0]/2)*self.cam.magnification[0]-self.scanAreaExtention
		self.upperBound=((self.cam.region[1]+1)-self.cam.chipSize[0]/2)*self.cam.magnification[0]+self.scanAreaExtention
		self.scanArea=self.upperBound-self.lowerBound
		
		
		folderName,beamName = self.beamControlWindow.actualBeam
		if beamName != None:
			beam=self.beamControlWindow.beamControll.getBeam(folderName, beamName)
			self.wavelength=format(beam.wavelength, "g")
			self.galvoOff=-self.AU.XPos[self.wavelength]
		else:
			self.wavelength=None
			self.galvoOff=0
				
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
		stepSize=(self.scanArea)/(self.sampleNumberScan-1.0)
		self.waitPosition=self.lowerBound-(self.sampleNumberWait)*stepSize
		self.scanArea2=self.upperBound-self.waitPosition
		stepSize2=(self.scanArea2)/(self.sampleNumberMoveBack-1.0)
		
		self.waveWaitMeter=N.arange(self.waitPosition,self.lowerBound-stepSize/2.0,stepSize)
		#self.waveWaitMeter=N.ones(self.sampleNumberWait)*self.lowerBound
		
		self.waveScanMeter=N.arange(self.lowerBound,self.upperBound+stepSize/2.0,stepSize)
		
		self.waveMoveBackMeter=N.arange(self.waitPosition,self.upperBound+stepSize/2.0,stepSize2)[::-1]
		
		self.waveWaitRestartMeter=N.ones(self.sampleNumberWaitRestart)*self.waitPosition
		
		self.waveGalvoPositionerMeter=N.append(N.append(N.append(self.waveWaitMeter,self.waveScanMeter),self.waveMoveBackMeter),self.waveWaitRestartMeter)+self.galvoOff
		self.waveGalvoPositionerVolt=self.waveGalvoPositionerMeter*self.galvoPositioner.coordinateToChannelMapping[0,0]
		
		#generate camera trigger
		self.camTrigger=N.append(N.ones(self.sampleNumberWait+self.sampleNumberScan),N.zeros(self.sampleNumberMoveBack+self.sampleNumberWaitRestart))
		self.camtriggerVolt=self.camTrigger*self.cam.settings.triggerVoltage
		
		#generate laser trigger
		self.laserTrigger=N.zeros((self.laserUnit.settings.numberOfLaser,self.sampleNumberTotal), dtype=N.uint8)
		if self.wavelength in self.settings.wavelengthAOTF:
			line = self.laserUnit.settings.wavelength[self.wavelength]
			#self.laserTrigger[line,:]=N.append(N.append(N.zeros(self.sampleNumberWait),N.ones(self.sampleNumberScan)),N.zeros(self.sampleNumberMoveBack+self.sampleNumberWaitRestart))
			self.laserTrigger[line,:]=N.append(N.append(N.ones(self.sampleNumberWait+self.sampleNumberScan),N.ones(self.sampleNumberMoveBack)),N.ones(self.sampleNumberWaitRestart))
			
		#combine data
		self.analogOutputData=N.array([self.waveGalvoPositionerVolt,self.camtriggerVolt])
		self.digtalOutputData=self.laserTrigger
		
	def prepareCamera(self):
		
		#set exposure time		
		self.exposureTimeOld=self.cam.getExposureTime()
		
		#set camera to light-sheet mode
		self.cam.setSensorMode('PROGRESSIVE')
		self.cam.setReadoutDirection('FORWARD')
		
		self.slitSpeed=self.slitWidth*self.cam.magnification[0]/self.exposureTime
		self.cam.setLightsheetSpeed(self.slitSpeed*self.cam.pixelSize/N.abs(self.cam.magnification[0]))
		
		self.cam.setExposureTime(self.exposureTime)
		self.exposureTimeActual=self.cam.getExposureTime() #this value is changed by setting the light-sheet speed
		
		self.slitSpeed=self.slitWidth*self.cam.magnification[0]/self.exposureTimeActual
		self.cam.setLightsheetSpeed(self.slitSpeed*self.cam.pixelSize/N.abs(self.cam.magnification[0]))
		
		self.exposureTimeActual=self.cam.getExposureTime() #this value is changed by setting the light-sheet speed
				
		self.cam.getLightsheetSpeed()
		self.slitSpeedActual=self.cam.lightsheetSpeed*N.abs(self.cam.magnification[0])/self.cam.pixelSize
		
				
	def startScan(self):
		self.digitalOutput.stop()
		self.analogOutput.stop()
		self.digitalOutput.start()
		self.analogOutput.start()
		
		
	def start(self):
		
		if self.MiserbMicroscopeControler.micStateEvents['micInUse'].isSet(): 
			info('Microscope: Not able to start! Microscope in use!')
		else:
			self.MiserbMicroscopeControler.micStateEvents['micInUse'].set()
			self.MiserbMicroscopeControler.micStateEvents['planeImaging'].set()
			info('Microscope: Plane imaging started!')
			self.cameraManager.setState('off')
			self.galvoPositioner.close()
			self.laserUnit.close()
			self.prepareCamera()
			self.setAnalogOutputSignal()
			#switch to external triggering !hast do be done after self.setAnalogOutputSignal()!
			self.cam.setTrigger('EXTERNAL')
			self.cameraManager.switchOnTodoItems(['startScanPlane'],True)
			self.cameraManager.switchOnTodoItems(['startAcquisition'],False)	
			if self.liveImage==False:
				self.cameraManager.switchOnTodoItems(['updateCameraWindow'],False)
			self.cameraManager.setState('on')
			
	def stop(self):
		
		if self.MiserbMicroscopeControler.micStateEvents['planeImaging'].isSet(): 
			info('Microscope: Plane imaging stopped!')
			self.MiserbMicroscopeControler.micStateEvents['micInUse'].clear()
			self.MiserbMicroscopeControler.micStateEvents['planeImaging'].clear()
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
			self.cameraManager.switchOnTodoItems(['updateCameraWindow'],True)
			self.cameraManager.setState('on')
			self.cameraManager.setExpTime(self.exposureTimeOld,waitForSuccess = False)
			self.galvoPositioner.close()
			self.galvoPositioner.open()
		else:
			info('Microscope: Not able to stop plane imaging! Plane Imaging is not running!')
		
		
class MiserbMicroscopeImageStack(MiserbMicroscope):

	def __init__(self, piezoPositioner, cameraManager, galvoPositioner, laserUnit, cam, AU, beamController, MiserbMicroscopeControler, beamControlWindow, settings):
		'''This class manages the imaging of Stacks    		
		
		piezoPositioner:	analog Positioner of the probemount
		galvoPositioner:	analog Positioner of the scanmirror
		cameraManager:		controlls ToDo list of camera					
		laserUnit:			controller of the AOTF
		cam:                Camera
		AU:					Align Unit
		beamControlWindow:  Neaded to know the actual beam
		settings:   settings
		laserUnit:  laserUnit
		'''
		
		MiserbMicroscope.__init__(self, cameraManager, galvoPositioner, cam, AU, MiserbMicroscopeControler, beamControlWindow, settings, laserUnit)
		
		self.piezoPositioner = piezoPositioner
		self.beamController=beamController
		
		self.allStacks={}
		self.stacksToImage=[]
		
		if os.path.isfile(self.settings.stackInfoPath + "\iDList.h5"):
			self.iDList=hdf5.openHDF5ImageStack(self.settings.stackInfoPath + "\iDList", mode = 'a')
		else:
			self.iDList=hdf5.HDF5ImageStack(self.settings.stackInfoPath + "\iDList", (2,2))
		self.iDList.close()
		
		self.loadAllStacks()
		
		self.actualStack=None
		self.actualStackiD=None
		
		self.imagingMode=None
		self.setImagingMode(0)
		self.timer=0
		self.stackListName='newStackList'
		
		# fill itemList of cameraManager
		self.cameraManager.setState('off')
		if not self.cameraManager.todoItems.has_key('startScanStack'):
			self.cameraManager.insertTodoItem('startScanStack', 0,self.startScanStack)
		if not self.cameraManager.todoItems.has_key('storeImageStack'):
			self.cameraManager.insertTodoItem('storeImageStack', 9,self.storeImageStack)	
		self.cameraManager.setState('on')	
		
		self.stopStackImageThread = Th.Thread(target = self.stopImaging, name = 'Send data an wait for image')
		self.stopStackImageThread.start()
		
		self.error_list=[]
				
	def start(self):
		
		self.timerSet=self.timer
		if self.MiserbMicroscopeControler.micStateEvents['micInUse'].isSet(): 
			info('Microscope: Not able to start! Microscope in use!')
		elif len(self.stacksToImage)==0:
			info('Microscope: Not able to start! No stacks selected!')
		else:
			if self.timerSet==0:
			
				self.MiserbMicroscopeControler.micStateEvents['micInUse'].set()
				self.MiserbMicroscopeControler.micStateEvents['stackImaging'].set()
				self.MiserbMicroscopeControler.micStateEvents['stackImagingTimer'].set()
				self.MiserbMicroscopeControler.micStateEvents['stackImagingStoped'].clear()
				info('Microscope: Stack imaging started!')
			
				self.timeStart=T.strftime("%Y-%m-%d %H.%M.%S",T.gmtime())
			
				self.cameraManager.setState('off')
			
				self.setDataPath()
				self.checkStacksAndStoreStackData()
			
				self.prepareCamera1()
			
				self.setOutputTask()
				self.calcOutputSignals()
			
				self.prepareHardware()
				self.prepareCamera2()
				
				self.actualYPos=None
				self.lastLaserPower=None
				self.actuallyImagedStackNumber=None
				self.lastBeam=None
				self.lastYPos=None
				self.lastExposureTime=None
				self.lastSlitSpeed=None
				self.lastAnalogOutputData=None
				self.lastDigitalOutputData=None
						
				self.cameraManager.switchOnTodoItems(['startScanStack'],True)
				self.cameraManager.switchOnTodoItems(['storeImageStack'],True)
				self.cameraManager.switchOnTodoItems(['startAcquisition'],False)
				if self.liveImage==False:
					self.cameraManager.switchOnTodoItems(['updateCameraWindow'],False)	
					
				self.cameraManager.setState('on')
			
			else:
				self.startTimedImaging();
				
	def stop(self,button=False):
		if button==False:
			self.MiserbMicroscopeControler.micStateEvents['stackImagingStoped'].set()
			self.MiserbMicroscopeControler.micStateEvents['stopStackImaging'].set()
		else:
			if self.timerSet==0:
				if self.MiserbMicroscopeControler.micStateEvents['stackImaging'].isSet():
					self.MiserbMicroscopeControler.micStateEvents['stackImagingStoped'].set()
					self.MiserbMicroscopeControler.micStateEvents['stopStackImaging'].set()
				else:
					info('Microscope: Not able to stop Stack Imaging! Stack Imaging is not running!')
			else:		
				if self.MiserbMicroscopeControler.micStateEvents['timedStackImaging'].isSet():
					self.MiserbMicroscopeControler.micStateEvents['timedStackImagingCanBeStoped'].set()
				else:
					info('Microscope: Not able to stop timed Stack Imaging! Timed Stack Imaging is not running!')
			
	def stopImaging(self):
		while self.MiserbMicroscopeControler.micStateEvents['micOn'].isSet():
			
			self.MiserbMicroscopeControler.micStateEvents['stopStackImaging'].wait()
			self.MiserbMicroscopeControler.micStateEvents['stopStackImaging'].clear()
				
			self.cameraManager.setState('off')
			
			self.laserUnit.setAOTFModulation(0)
			
			self.deleteOutputTask()
		
			self.resetCamera()
			self.resetHardware()
				
			self.cameraManager.switchOnTodoItems(['startScanStack'],False)
			self.cameraManager.switchOnTodoItems(['storeImageStack'],False)
			self.cameraManager.switchOnTodoItems(['startAcquisition'],True)
			self.cameraManager.switchOnTodoItems(['updateCameraWindow'],True)		

			self.cameraManager.setState('on')
			self.cameraManager.setExpTime(self.exposureTimeOld,waitForSuccess = False)
			
			info('Microscope: Stack imaging stopped!')
		
			self.writeImageData()
		
			if self.timerSet==0:
				self.MiserbMicroscopeControler.micStateEvents['micInUse'].clear()
			else:
				if self.MiserbMicroscopeControler.micStateEvents['timedStackImagingCanBeStoped'].isSet():
					self.timerStackImaging.Stop()
					self.MiserbMicroscopeControler.micStateEvents['timedStackImaging'].clear()
					self.MiserbMicroscopeControler.micStateEvents['micInUse'].clear()
					info('Microscope: Timed Stack Imaging stopped!')
			
			self.MiserbMicroscopeControler.micStateEvents['stackImaging'].clear()
			
				
	def startTimedImaging(self):
		self.MiserbMicroscopeControler.micStateEvents['timedStackImaging'].set()
		self.MiserbMicroscopeControler.micStateEvents['micInUse'].set()
		self.MiserbMicroscopeControler.micStateEvents['timedStackImagingCanBeStoped'].clear()
		
		info('Microscope: Timed Stack Imaging started!')
		
		self.firstTimer=True
		self.timerStackImaging=wx.Timer()
		self.timerStackImaging.Bind(wx.EVT_TIMER, self.timedImaging, self.timerStackImaging) 
		self.timedImaging(event=None)
		self.timerStackImaging.Start(self.timerSet)
	
	def timedImaging(self, event):
		
		if not(self.MiserbMicroscopeControler.micStateEvents['stackImagingTimer'].isSet()):
			
			
			
			if self.firstTimer==True:
				self.firstTimer=False
				self.MiserbMicroscopeControler.micStateEvents['stackImaging'].set()
				self.MiserbMicroscopeControler.micStateEvents['stackImagingTimer'].set()
				self.MiserbMicroscopeControler.micStateEvents['stackImagingStoped'].clear()
				
				self.cameraManager.setState('off')
				
				self.setDataPath(firtstTimedStack=True)
				self.checkStacksAndStoreStackData()
				
				self.prepareCamera1()
			
				self.setOutputTask()
				self.calcOutputSignals()
			
				self.prepareHardware()
				self.prepareCamera2()
			
				self.actualYPos=None
				self.lastLaserPower=None
				self.actuallyImagedStackNumber=None
				self.lastBeam=None
				self.lastYPos=None
				self.lastExposureTime=None
				self.lastSlitSpeed=None
				self.lastAnalogOutputData=None
				self.lastDigitalOutputData=None
						
				self.cameraManager.switchOnTodoItems(['startScanStack'],True)
				self.cameraManager.switchOnTodoItems(['storeImageStack'],True)
				self.cameraManager.switchOnTodoItems(['startAcquisition'],False)
				if self.liveImage==False:
					self.cameraManager.switchOnTodoItems(['updateCameraWindow'],False)	
				
				self.timeStart=T.strftime("%Y-%m-%d %H.%M.%S",T.gmtime())
					
				self.cameraManager.setState('on')
				
			else:
				self.MiserbMicroscopeControler.micStateEvents['stackImaging'].set()
				self.MiserbMicroscopeControler.micStateEvents['stackImagingStoped'].clear()
				self.MiserbMicroscopeControler.micStateEvents['stackImagingTimer'].set()
				
				self.cameraManager.setState('off')
				
				self.setDataPath()
				self.checkStacksAndStoreStackData()
				
				self.prepareCamera1()
			
				self.setOutputTask()
			
				self.prepareHardware()
				self.prepareCamera2()
			
				self.actualYPos=None
				self.lastLaserPower=None
				self.actuallyImagedStackNumber=None
				self.lastBeam=None
				self.lastYPos=None
				self.lastExposureTime=None
				self.lastSlitSpeed=None
				self.lastAnalogOutputData=None
				self.lastDigitalOutputData=None
						
				self.cameraManager.switchOnTodoItems(['startScanStack'],True)
				self.cameraManager.switchOnTodoItems(['storeImageStack'],True)
				self.cameraManager.switchOnTodoItems(['startAcquisition'],False)
				if self.liveImage==False:
					self.cameraManager.switchOnTodoItems(['updateCameraWindow'],False)	
				
				self.timeStart=T.strftime("%Y-%m-%d %H.%M.%S",T.gmtime())
					
				self.cameraManager.setState('on')
	
		else:
			info('Microscope: Stack could not be finished in timer interval')	
	
	def setDataPath(self,firtstTimedStack=False):
		
		
		cwd=os.getcwd()
		dataPathBasic=cwd + '\\'  + self.stackListName
		self.dataPath=cwd + '\\'  + self.stackListName
		i=1
		while os.path.isdir(self.dataPath):
			i=i+1
			self.dataPath=dataPathBasic + '_' + str(i)
		
		if (firtstTimedStack==True) or (self.timerSet==0):
			os.mkdir(self.dataPath)
		
		if self.timerSet!=0:
			
			if firtstTimedStack==True:	
				self.dataPathBasic=self.dataPath + '\\time_'
			
			self.dataPath=self.dataPathBasic + '0'
			
			i=0
			while os.path.isdir(self.dataPath):
				i=i+1
				self.dataPath=self.dataPathBasic + str(i)
		
			os.mkdir(self.dataPath)
			
			
	def checkStacksAndStoreStackData(self):
		self.stacks=[]
		for i in range(len(self.stacksToImage)):
			iD=self.stacksToImage[i]
			stack=self.allStacks[iD]
			self.stacks.append(stack)
			if (stack.getBeamList() == None) or (stack.getBeamName() == None):
				info('No beam given for stack ' + stack.getName())
			else:
				if not(stack.getBeamList() in self.beamController.getFolders()):
					info('Microscope: ' + stack.getName() + ': No beam list with name ' + stack.getBeamList() + ' in Beam Controler')
				else:
					if not(stack.getBeamName() in self.beamController.getBeamsInFolder(stack.getBeamList())): 
						info('Microscope: ' + stack.getName() + ': No beam with name ' + stack.getBeamName() + 'in beam list ' + stack.getBeamList())
					else:
						stack.beam=self.beamController.getBeam(stack.getBeamList(), stack.getBeamName())
			
			stack.yData=[stack.getYStart(), stack.getYStop(), stack.getDy()]
			
			if (self.imagingMode=="Plane by Plane") and i==0:
				self.yData=[stack.getYStart(), stack.getYStop(), stack.getDy()]
				self.yDataDefineStack=stack.getName()
			
			if (self.imagingMode=="Plane by Plane") and i>0:
				if [stack.getYStart(), stack.getYStop(), stack.getDy()] != self.yData:
					info('Microscope: Plane by Plane imaging mode needs same y Settings for all Stacks. ySetting of stack ' + self.yDataDefineStack + ' used for all stacks')
			
			fileName=self.dataPath + '\\' + stack.getName()
			stack.imageData=hdf5.HDF5ImageStack(fileName, self.cam.frame.shape, dtype=N.uint16)
			stack.imageData.createNewDataSet('timeStamp', (0,1,1), dtype=None)
			stack.imageData.createNewDataSet('yPos', (0,1,1), dtype=None)
			
			stack.imageDataRAM=[]
			stack.timeStampRAM=[]
			stack.yPosRAM=[]
				
	
	def prepareCamera1(self):
		self.exposureTimeOld=self.cam.getExposureTime()
		self.cam.setSensorMode('PROGRESSIVE')
		self.cam.setReadoutDirection('FORWARD')
		
	def prepareCamera2(self):	
		self.cam.setTrigger('EXTERNAL')
	
	def setOutputTask(self):
		
		self.sampleRateSpecified=10000 #period equal to minimum camera readout time #self.galvoPositioner.sampleRate
		self.sampleNumberMax=3*self.sampleRateSpecified  #maximum Length of Sample assumed as 3s (slowest scan=2.048s)
		channels = [self.galvoPositioner.settings.channels[0],self.cam.settings.channels[0]]
		channelRanges = N.array([[-10,10],[-10,10]])
		
		try:
			self.analogOutput = NIDAQmx.NIDAQmxOutputTask("anaOut", 1, channels,channelRanges, self.sampleRateSpecified,self.sampleNumberMax,False, scopeWindow = None)
		except:
			self.analogOutput = NIDAQmx.NIDAQmxOutputTask("anaOut", 1, channels,channelRanges, self.sampleRateSpecified,self.sampleNumberMax,False, scopeWindow = None)
					
		device=self.laserUnit.settings.device
		port=self.laserUnit.settings.port
		lines=self.laserUnit.settings.lines
		
		try:
			self.digitalOutput = NIDAQmx.NIDAQmxDigitalOutputTask("digOut", device, port, lines)
			self.digitalOutput.setTiming(self.sampleRateSpecified, self.sampleNumberMax, False, clock='/Dev1/ao/SampleClock')
		except:
			self.digitalOutput = NIDAQmx.NIDAQmxDigitalOutputTask("digOut", device, port, lines)
			self.digitalOutput.setTiming(self.sampleRateSpecified, self.sampleNumberMax, False, clock='/Dev1/ao/SampleClock')
				
		self.sampleRateActual=self.analogOutput.getSampleRate()	
	
	def calcOutputSignals(self):	
		
		for i in range(len(self.stacks)):
			stack=self.stacks[i]
						
			stack.slitSpeed=stack.getSlitWidthPix()*self.cam.magnification[0]/(stack.getExpTimeMs()*10**-3)
			self.cam.setLightsheetSpeed(stack.slitSpeed*self.cam.pixelSize/N.abs(self.cam.magnification[0]))
		
			self.cam.setExposureTime(stack.getExpTimeMs()*10**-3)
			stack.exposureTimeActual=self.cam.getExposureTime()
		
			stack.slitSpeed=stack.getSlitWidthPix()*self.cam.magnification[0]/stack.exposureTimeActual
			self.cam.setLightsheetSpeed(stack.slitSpeed*self.cam.pixelSize/N.abs(self.cam.magnification[0]))
		
			stack.exposureTimeActual=self.cam.getExposureTime() #this value is changed by setting the light-sheet speed
				
			self.cam.getLightsheetSpeed()
			stack.slitSpeedActual=self.cam.lightsheetSpeed*N.abs(self.cam.magnification[0])/self.cam.pixelSize
			
			self.cam.getLightsheetSpeed(mode='DCAM_IDPROP_INTERNAL_LINEINTERVAL')
			stack.lightsheetLineinterval=self.cam.lightsheetLineinterval
						
			#calculate scan range (for explanation see diagram labbook Tobias Meinert 13/09/25) 
			stack.scanAreaExtention=stack.exposureTimeActual*stack.slitSpeedActual/2.0-N.abs(self.cam.magnification[0])/2.0
			stack.lowerBound=(self.cam.region[0]-self.cam.chipSize[0]/2)*self.cam.magnification[0]-stack.scanAreaExtention
			stack.upperBound=((self.cam.region[1]+1)-self.cam.chipSize[0]/2)*self.cam.magnification[0]+stack.scanAreaExtention
			stack.scanArea=stack.upperBound-stack.lowerBound
			
			stack.galvoOff=-self.AU.XPos[stack.getWavelength()]

				
			#calculate time segments and number of samples per time segment (for explanation see diagram labbook Tobias Meinert 13/09/25)  
			
			stack.timeWait=9.5*stack.lightsheetLineinterval
			stack.timeScan=stack.scanArea/stack.slitSpeedActual
			stack.timeMoveBack=2e-3
			stack.timeWaitRestart=0.9
			stack.timeTotal=stack.timeWait+stack.timeScan+stack.timeMoveBack+stack.timeWaitRestart
		
			stack.sampleNumberWait=N.round(stack.timeWait*self.sampleRateActual)
			stack.sampleNumberScan=N.round(stack.timeScan*self.sampleRateActual)
			stack.sampleNumberMoveBack=N.round(stack.timeMoveBack*self.sampleRateActual)
			stack.sampleNumberWaitRestart=N.round(stack.timeWaitRestart*self.sampleRateActual)
			stack.sampleNumberTotal=stack.sampleNumberWait+stack.sampleNumberScan+stack.sampleNumberMoveBack+stack.sampleNumberWaitRestart
		
			#generate mirror wave						
			stepSize=(stack.scanArea)/(stack.sampleNumberScan-1.0)
			stack.waitPosition=stack.lowerBound-(stack.sampleNumberWait)*stepSize
			stack.scanArea2=stack.upperBound-stack.waitPosition
			stepSize2=(stack.scanArea2)/(stack.sampleNumberMoveBack-1.0)
		
			stack.waveWaitMeter=N.arange(stack.waitPosition,stack.lowerBound-stepSize/2.0,stepSize)
					
			stack.waveScanMeter=N.arange(stack.lowerBound,stack.upperBound+stepSize/2.0,stepSize)
		
			stack.waveMoveBackMeter=N.arange(stack.waitPosition,stack.upperBound+stepSize/2.0,stepSize2)[::-1]
			
			stack.waveWaitRestartMeter=N.ones(stack.sampleNumberWaitRestart)*stack.waitPosition
		
			stack.waveGalvoPositionerMeter=N.append(N.append(N.append(stack.waveWaitMeter,stack.waveScanMeter),stack.waveMoveBackMeter),stack.waveWaitRestartMeter)+stack.galvoOff
			stack.waveGalvoPositionerVolt=stack.waveGalvoPositionerMeter*self.galvoPositioner.coordinateToChannelMapping[0,0]
		
			#generate camera trigger
			stack.camTrigger=N.append(N.ones(stack.sampleNumberWait+stack.sampleNumberScan),N.zeros(stack.sampleNumberMoveBack+stack.sampleNumberWaitRestart))
			stack.camtriggerVolt=stack.camTrigger*self.cam.settings.triggerVoltage
		
			#generate laser trigger
			stack.laserTrigger=N.zeros((self.laserUnit.settings.numberOfLaser,stack.sampleNumberTotal), dtype=N.uint8)
			if stack.getWavelength() in self.settings.wavelengthAOTF:
				line = self.laserUnit.settings.wavelength[stack.getWavelength()]
				stack.laserTrigger[line,:]=N.append(N.append(N.ones(stack.sampleNumberWait+stack.sampleNumberScan),N.ones(stack.sampleNumberMoveBack)),N.ones(stack.sampleNumberWaitRestart))
				#stack.laserTrigger[line,:]=N.append(N.append(N.ones(stack.sampleNumberWait+stack.sampleNumberScan),N.ones(stack.sampleNumberMoveBack)),N.ones(stack.sampleNumberWaitRestart))
				
			#combine data
			stack.analogOutputData=N.array([stack.waveGalvoPositionerVolt,stack.camtriggerVolt])
			stack.digitalOutputData=stack.laserTrigger
	
	def prepareHardware(self):
		self.galvoPositioner.close()
		self.piezoPositioner.open()
	
	def deleteOutputTask(self):
		if self.digitalOutput:
			self.digitalOutput.stop()
			del self.digitalOutput 
		if self.analogOutput:
			self.analogOutput.stop()
			del self.analogOutput 
	
	def resetCamera(self):
		self.cam.setTrigger(self.cam.settings.defaultTrigger)
		self.cam.setSensorMode('AREA')
		#set old exposure time after restarting the camerManager 
		#self.cameraManager.setExpTime(self.exposureTimeOld,waitForSuccess = False)
		
	def resetHardware(self):
		self.galvoPositioner.open()
	
	def writeImageData(self):
		
		dataToWriteList=[]
		timeStampList=[]
		yPosList=[]
		stackNameList=[]
		
		for i in range(len(self.stacks)):
			stack=self.stacks[i]
			imageData=stack.imageData
			
			imageData.setMetaData('exposureTime', stack.exposureTimeActual)
			imageData.setMetaData('exposureTimeTotal', stack.timeScan)
			imageData.setMetaData('slitWidthPix', stack.getSlitWidthPix())
			imageData.setMetaData('slitWidthUm', stack.getSlitWidthUm())
			imageData.setMetaData('slitSpeed', stack.slitSpeedActual)
			imageData.setMetaData('beamName', str(stack.getBeamName()))
			imageData.setMetaData('beamList', str(stack.getBeamList()))
			imageData.setMetaData('cameraRegion', self.cam.region)
			imageData.setMetaData('wavelength', stack.getWavelength())
			imageData.setMetaData('laserPower', stack.getLaserPower())
			imageData.setMetaData('dX', self.cam.magnification[0])
			imageData.setMetaData('dZ', self.cam.magnification[1])
			imageData.setMetaData('timeStart',self.timeStart)
			imageData.setMetaData('timeFinish',T.strftime("%Y-%m-%d %H.%M.%S",T.gmtime()))
						
			if self.imagingMode=="Plane by Plane":
				imageData.setMetaData('yStart', self.yData[0])
				imageData.setMetaData('yStop', self.yData[1])
				imageData.setMetaData('dY', self.yData[2])
			elif self.imagingMode=="Stack by Stack":
				imageData.setMetaData('yStart', stack.yData[0])
				imageData.setMetaData('yStop', stack.yData[1])
				imageData.setMetaData('dY', stack.yData[2])
			
			for j in range(len(stack.imageDataRAM)): 
				#imageData.append(stack.imageDataRAM[j])		
				imageData.addToDataSet('timeStamp', (stack.timeStampRAM[j]-stack.timeStampRAM[0])*10**3*N.ones((1,1)).reshape((1,1,1)))
				imageData.addToDataSet('yPos', stack.yPosRAM[j]*N.ones((1,1)).reshape((1,1,1)))
				
			dataToWriteList.append(list(stack.imageDataRAM))
			stackNameList.append(str(stack.getName()))
			
			imageData.close()
			del imageData
			
		self.MiserbMicroscopeControler.micStateEvents['stackImagingTimer'].clear()
		if self.timerSet>0:
			info('Microscope: Ready for next timer event!')
				
		self.storeDataThread = StoreDataThread(dataToWriteList, stackNameList, self.dataPath)
		self.storeDataThread.start()
		
			
			
			
			
			
	def startScanStack(self):
		
		if not(self.MiserbMicroscopeControler.micStateEvents['stackImagingStoped'].isSet()):
			
			if self.imagingMode=="Plane by Plane":
				if self.actuallyImagedStackNumber==None:
					self.actuallyImagedStackNumber=0
					self.actuallyImagedStack=self.stacks[self.actuallyImagedStackNumber]
					self.actualYPos=self.yData[0]
				elif self.actuallyImagedStackNumber==(len(self.stacks)-1):
					self.actuallyImagedStackNumber=0
					self.actuallyImagedStack=self.stacks[self.actuallyImagedStackNumber]
					if self.yData[0]<self.yData[1]:
						if self.actualYPos<self.yData[1]:
							self.actualYPos=self.actualYPos+self.yData[2]
						else:
							self.stop()
					elif self.yData[1]<self.yData[0]:
						if self.actualYPos>self.yData[1]:
							self.actualYPos=self.actualYPos-self.yData[2]
						else:
							self.stop()
					else:
						self.stop()		
				elif self.actuallyImagedStackNumber<(len(self.stacks)-1):
					self.actuallyImagedStackNumber=self.actuallyImagedStackNumber+1
					self.actuallyImagedStack=self.stacks[self.actuallyImagedStackNumber]
				
			elif self.imagingMode=="Stack by Stack":
				if self.actualYPos==None:
					self.actuallyImagedStackNumber=0
					self.actuallyImagedStack=self.stacks[self.actuallyImagedStackNumber]
					self.actualYPos=self.actuallyImagedStack.yData[0]
				elif self.actuallyImagedStack.yData[0]<self.actuallyImagedStack.yData[1]:
					if self.actualYPos<self.actuallyImagedStack.yData[1]:
						self.actualYPos=self.actualYPos+self.actuallyImagedStack.yData[2]
					else:
						if self.actuallyImagedStackNumber==(len(self.stacks)-1):
							self.stop()
						elif self.actuallyImagedStackNumber<(len(self.stacks)-1):
							self.actuallyImagedStackNumber=self.actuallyImagedStackNumber+1
							self.actuallyImagedStack=self.stacks[self.actuallyImagedStackNumber]
							self.actualYPos=self.actuallyImagedStack.yData[0]
				elif self.actuallyImagedStack.yData[1]<self.actuallyImagedStack.yData[0]:
					if self.actualYPos>self.actuallyImagedStack.yData[1]:
						self.actualYPos=self.actualYPos-self.actuallyImagedStack.yData[2]
					else:
						if self.actuallyImagedStackNumber==(len(self.stacks)-1):
							self.stop()
						elif self.actuallyImagedStackNumber<(len(self.stacks)-1):
							self.actuallyImagedStackNumber=self.actuallyImagedStackNumber+1
							self.actuallyImagedStack=self.stacks[self.actuallyImagedStackNumber]
							self.actualYPos=self.actuallyImagedStack.yData[0]
				else:
					if self.actuallyImagedStackNumber==(len(self.stacks)-1):
						self.stop()
					elif self.actuallyImagedStackNumber<(len(self.stacks)-1):
						self.actuallyImagedStackNumber=self.actuallyImagedStackNumber+1
						self.actuallyImagedStack=self.stacks[self.actuallyImagedStackNumber]		
								
			#set yPos
			if self.actualYPos!=self.lastYPos:
				# By unknown reason one in roughly 500 times set data to the outputtask of piezoPositioner generates a strange error.
				# Deleting and reinitiate the outputtask solves the problem 
				try:
					self.piezoPositioner.moveAbs([self.actualYPos])
				except Exception as err:
					info('MicStack: New entry in Error list.')
					self.error_list.append('Error setting yPos:' + str(err))
					self.piezoPositioner.singleOutput.stop()
					del self.piezoPositioner.singleOutput
					nameSuffix = str(self.piezoPositioner.settings.device)
					for ch in self.piezoPositioner.settings.channels:
						nameSuffix += '_' + str(ch) 
					self.piezoPositioner.singleOutput = NIDAQmx.NIDAQmxImmediateSingleOutputTask('laserScannerSingleOutput' + nameSuffix, self.piezoPositioner.settings.device, self.piezoPositioner.settings.channels, self.piezoPositioner.settings.dataRanges.transpose())
					self.piezoPositioner.moveAbs([self.actualYPos])
							
					
				self.lastYPos=self.actualYPos
			
			#setLaserPower
			if self.actuallyImagedStack.getLaserPower()!=self.lastLaserPower:
				# By unknown reason one in roughly 500 times set data to the outputtask of the laserUnit generates a strange error.
				# Deleting and reinitiate the outputtask solves the problem 
				try:
					self.laserUnit.setAOTFModulation(self.actuallyImagedStack.getLaserPower())
				except Exception as err:
					info('MicStack: New entry in Error list.')
					self.error_list.append('Error setting Laser Power:' + str(err))
					self.laserUnit.chAOTFModulation.stop()
					del self.laserUnit.chAOTFModulation
					self.laserUnit.chAOTFModulation =	NIDAQmx.NIDAQmxImmediateSingleOutputTask('AOTF-Modulation', self.laserUnit.settings.device,[self.laserUnit.settings.channel], N.array([[-10,10]]))
					self.laserUnit.setAOTFModulation(self.actuallyImagedStack.getLaserPower())
					
				
				self.lastLaserPower=self.actuallyImagedStack.getLaserPower()		
								
			#setSlitSpeed
			if self.actuallyImagedStack.slitSpeed!=self.lastSlitSpeed:
				self.cam.setLightsheetSpeed(self.actuallyImagedStack.slitSpeed*self.cam.pixelSize/N.abs(self.cam.magnification[0]))
				self.lastSlitSpeed=self.actuallyImagedStack.slitSpeed
							
			#setExposureTime
			if self.actuallyImagedStack.getExpTimeMs()!=self.lastExposureTime:
				self.cam.setExposureTime(self.actuallyImagedStack.getExpTimeMs()*10**-3)
				self.lastExposureTime=self.actuallyImagedStack.getExpTimeMs()
												
			#set NiDAQ Data
			digitalOutputEqual=(self.actuallyImagedStack.digitalOutputData!=self.lastDigitalOutputData)
			self.digitalOutputEqual=digitalOutputEqual
			if isinstance(digitalOutputEqual, (bool)):
				if digitalOutputEqual:
					# By unknown reason one in roughly 500 times set data to the outputtask a strange error.
					# Deleting and reinitiate the outputtask solves the problem 
					try:
						self.digitalOutput.setData(self.actuallyImagedStack.digitalOutputData,autostart=False)
						self.lastDigitalOutputData=self.actuallyImagedStack.digitalOutputData
					except Exception as err:
						info('MicStack: New entry in Error list.')
						self.error_list.append('Error writing digital outputtask:' + str(err))
						self.deleteOutputTask()
						self.setOutputTask()
						self.digitalOutput.setData(self.actuallyImagedStack.digitalOutputData,autostart=False)
						self.lastDigitalOutputData=self.actuallyImagedStack.digitalOutputData
						
			else:
				if digitalOutputEqual.any():
					# By unknown reason one in roughly 500 times set data to the outputtask a strange error.
					# Deleting and reinitiate the outputtask solves the problem 
					try:
						self.digitalOutput.setData(self.actuallyImagedStack.digitalOutputData,autostart=False)
						self.lastDigitalOutputData=self.actuallyImagedStack.digitalOutputData
					except Exception as err:
						info('MicStack: New entry in Error list.')
						self.error_list.append('Error writing digital outputtask:' + str(err))
						self.deleteOutputTask()
						self.setOutputTask()
						self.digitalOutput.setData(self.actuallyImagedStack.digitalOutputData,autostart=False)
						self.lastDigitalOutputData=self.actuallyImagedStack.digitalOutputData
								
			analogOutputEqual=(self.actuallyImagedStack.analogOutputData!=self.lastAnalogOutputData)
			if isinstance(analogOutputEqual, (bool)):
				if analogOutputEqual:
					# By unknown reason one in roughly 500 times set data to the outputtask a strange error.
					# Deleting and reinitiate the outputtask solves the problem 
					try:
						self.analogOutput.setData(self.actuallyImagedStack.analogOutputData,autostart=False)
						self.lastAnalogOutputData=self.actuallyImagedStack.analogOutputData
					except Exception as err:
						info('MicStack: New entry in Error list.')
						self.error_list.append('Error writing analog outputtask:' + str(err))
						self.deleteOutputTask()
						self.setOutputTask()
						self.digitalOutput.setData(self.lastDigitalOutputData,autostart=False)
						self.analogOutput.setData(self.actuallyImagedStack.analogOutputData,autostart=False)
						self.lastAnalogOutputData=self.actuallyImagedStack.analogOutputData
						
			else:		
				if analogOutputEqual.any():
					# By unknown reason one in roughly 500 times set data to the outputtask a strange error.
					# Deleting and reinitiate the outputtask solves the problem 
					try:
						self.analogOutput.setData(self.actuallyImagedStack.analogOutputData,autostart=False)
						self.lastAnalogOutputData=self.actuallyImagedStack.analogOutputData
					except Exception as err:
						info('MicStack: New entry in Error list.')
						self.error_list.append('Error writing analog outputtask:' + str(err))
						self.deleteOutputTask()
						self.setOutputTask()
						self.digitalOutput.setData(self.lastDigitalOutputData,autostart=False)
						self.analogOutput.setData(self.actuallyImagedStack.analogOutputData,autostart=False)
						self.lastAnalogOutputData=self.actuallyImagedStack.analogOutputData
								
			#showBeam
			if (self.actuallyImagedStack.beam!=self.lastBeam) or (self.slmTurnedOff==True):
				self.actuallyImagedStack.beam.show()
				self.actuallyImagedStack.beam.waitTillShowen()	
				self.lastBeam=self.actuallyImagedStack.beam
			
			#start NIDAQ Output
			self.digitalOutput.start()
			self.analogOutput.start()
			
			
				
	def storeImageStack(self):
		
		#turn of Laser by SLM if not done by AOTF
		if not(self.actuallyImagedStack.getWavelength() in self.settings.wavelengthAOTF):
			beam=self.actuallyImagedStack.beam
			beam.slmWindow.displayBitmap(numpyArrayToBitmap(N.zeros(beam.dataArray.shape)))
			self.slmTurnedOff=True 
		else:
			self.slmTurnedOff=False
		
		if not(self.MiserbMicroscopeControler.micStateEvents['stackImagingStoped'].isSet()):
			
			self.actuallyImagedStack.imageDataRAM.append(self.cam.getData())
			self.actuallyImagedStack.timeStampRAM.append(T.time())
			self.actuallyImagedStack.yPosRAM.append(self.actualYPos)
			
			#stop NIDAQ Output
			self.digitalOutput.stop()
			self.analogOutput.stop()
			
			
	def setImagingMode(self, mode):
		modes=["Plane by Plane", "Stack by Stack"]
		if mode in range(len(modes)):
			self.imagingMode=modes[mode]
		else:
			info('Microscope: Unknown imaging mode!')	
	
	def getImagingMode(self):
		return self.imagingMode 
			
	def setTimer(self, time):
		if time>=0:
			self.timer=time
		else:
			info('Microscope: Only positive Timing intervals possible!')
	
	def getTimer(self):
		return self.timer
	
	def setStackListName(self, name):
		self.stackListName=name
		
	def getStackListName(self):
		return self.stackListName
		
	def loadAllStacks(self):
		self.iDList=hdf5.openHDF5ImageStack(self.settings.stackInfoPath + "\iDList", mode = 'a')
		iDs=self.iDList.metaData.keys()	
		for i in range(0,len(iDs)):
			iD=iDs[i]
			if iD!='first_dimension':
				self.allStacks[iD] = MiserbStack(iD, self.settings.stackInfoPath, 'notNeeded', self.piezoPositioner, self.cam, self.beamControlWindow, self.settings, self.laserUnit)
		self.iDList.close()
	
	def getStack(self, iD):
		return self.allStacks[iD] 
	
	def setActualStack(self, iD):
		if iD!=None:
			self.actualStack=self.getStack(iD)		
			self.actualStackiD=iD
		else:
			self.actualStack=None		
			self.actualStackiD=None
		
	def getActualStack(self):
		return self.actualStack
	
	def getActualStackiD(self):
		return self.actualStackiD
	
	def addStackToToImageList(self, iD):
		if iD in self.stacksToImage:
			return
		else:
			self.stacksToImage.append(iD)
		
	def removeStackFromToImageList(self, iD):
		if iD in self.stacksToImage: 
			self.stacksToImage.pop(self.stacksToImage.index(iD))
	
	def getNamesAllStack(self):
		data=[]
		allStacksKeys=self.allStacks.keys()
		for i in range(len(allStacksKeys)):
			data.append(self.getStackName(allStacksKeys[i]))
		return data
		
	def getNamesStacksToImage(self):
		data=[]
		
		for i in range(len(self.stacksToImage)):
			data.append(self.getStackName(self.stacksToImage[i]))
		return data
	
	def getIDByName(self, name):
		allStacksKeys=self.allStacks.keys()
		for i in range(len(allStacksKeys)):
			if self.getStackName(allStacksKeys[i])==name:
				data=allStacksKeys[i]
		return data
		
	def newStack(self):
		iD='s_0'
		i=0
		while self.allStacks.has_key(iD):
			i=i+1
			iD='s_' +str(i)
		
		name='newStack'
		nameToExpand='newStack'
		names=self.getNamesAllStack()
		i=1
		while name in names:
			name=nameToExpand+'_'+str(i)
			i=i+1 
		
		self.allStacks[iD] = MiserbStack(iD, self.settings.stackInfoPath, name, self.piezoPositioner, self.cam, self.beamControlWindow, self.settings, self.laserUnit)
		self.iDList=hdf5.openHDF5ImageStack(self.settings.stackInfoPath + "\iDList", mode = 'a')
		self.iDList.setMetaData(iD, iD)
		self.iDList.close()
		
		return iD
		
	def deleteStack(self, iD):	
		self.allStacks[iD].stackInfo.close()
		del self.allStacks[iD]
		os.remove(self.settings.stackInfoPath + '\\' + iD + ".h5")
		self.iDList=hdf5.openHDF5ImageStack(self.settings.stackInfoPath + "\iDList", mode = 'a')
		self.iDList.delMetaData(iD)
		self.iDList.close()
		if iD in self.stacksToImage:
			self.stacksToImage.pop(self.stacksToImage.index(iD)) 
	
	def setStackName(self, iD, name):
		if name==self.getStackName(iD):
			return
		names=self.getNamesAllStack()
		i=1
		newName=name
		while newName in names:
			newName=name+'_'+str(i)
			i=i+1 
		self.allStacks[iD].setName(newName)
	
	def getStackName(self, iD):
		return self.allStacks[iD].getName()
	
	def setStackYStart(self, iD, yStart):
		self.allStacks[iD].setYStart(yStart)
	
	def getStackYStart(self, iD):
		return self.allStacks[iD].getYStart()
		
	def setStackYStop(self, iD, yStop):
		self.allStacks[iD].setYStop(yStop)
	
	def getStackYStop(self, iD):
		return self.allStacks[iD].getYStop()
		
	def setStackDY(self, iD, dy):
		self.allStacks[iD].setDy(dy)
	
	def getStackDY(self, iD):
		return self.allStacks[iD].getDy()
	
	def setLaserPower(self, iD, laserPower):
		self.allStacks[iD].setLaserPower(laserPower)
	
	def getLaserPower(self, iD):
		return self.allStacks[iD].getLaserPower()
	
	def  getWavelength(self, iD):
		return self.allStacks[iD]. getWavelength()
		
	def setStackBeamList(self, iD, beamList):
		oldList=self.getStackBeamList(iD)
		self.allStacks[iD].setBeamList(beamList)
		if oldList!=beamList:
			self.setStackBeamName(iD, None)
	
	def getStackBeamList(self, iD):
		return self.allStacks[iD].getBeamList()
		
	def setStackBeamName(self, iD, beamName):
		self.allStacks[iD].setBeamName(beamName)
	
	def getStackBeamName(self, iD):
		return self.allStacks[iD].getBeamName()
	
	def setStackExpTime(self, iD, expTime):
		self.allStacks[iD].setExpTime(expTime)
	
	def getStackExpTimeMs(self, iD):
		return self.allStacks[iD].getExpTimeMs()
	
	def setStackSlitWidth(self, iD, slitWidth):
		self.allStacks[iD].setSlitWidth(slitWidth)
	
	def getStackSlitWidthPix(self, iD):
		return self.allStacks[iD].getSlitWidthPix()
	
	def getStackSlitWidthUm(self, iD):
		return self.allStacks[iD].getSlitWidthUm()
			
	
class StoreDataThread(Th.Thread):
	def __init__(self, dataToWriteList, stackNameList, dataPath):
		Th.Thread.__init__(self)
		self.dataToWriteList=dataToWriteList
		self.stackNameList=stackNameList
		self.dataPath=dataPath
				
	def run(self):
				
		for i in range(len(self.dataToWriteList)):
			
			path=self.dataPath + '\\' + self.stackNameList[i]
			if not os.path.isdir(path):
				os.mkdir(path)
					
			dataToWrite=self.dataToWriteList[i]
			
			for j in range(len(dataToWrite)): 
				self.filename=path + '/'  + str(j)
				Utilities.store(dataToWrite[j], self.filename, format='TIFF', force=True)
			
		info('Microscope: All stack data saved!')

class MiserbStack:
	
	def __init__(self, iD, folder, name, piezoPositioner, cam, beamControlWindow, settings, laserUnit):
		'''Instances of this class store the information about an image stack. The information is stored on the hard drive via hdf5''' 
		
		if os.path.isfile(folder + '\\' + iD + ".h5"):
			self.stackInfo=hdf5.openHDF5ImageStack(folder + '\\' +iD, mode = 'a')
		else:
			self.stackInfo=hdf5.HDF5ImageStack(folder + '\\' + iD, (2,2))
			self.stackInfo.setMetaData('name', name)
			self.stackInfo.setMetaData('exposureTime', 0.002)
			self.stackInfo.setMetaData('slitWidth', 4)
			self.stackInfo.setMetaData('yStart', 100*10**-6)
			self.stackInfo.setMetaData('yStop', 200*10**-6)
			self.stackInfo.setMetaData('dy', 0.5*10**-6)
			self.stackInfo.setMetaData('laserPower', 0)
			self.stackInfo.setMetaData('beamList', None)
			self.stackInfo.setMetaData('beamName', None)
			self.stackInfo.setMetaData('waveLength', None)
		
		self.folder=folder
		self.iD=iD
		self.cam=cam
		self.piezoPositioner=piezoPositioner
		self.beamControlWindow=beamControlWindow
		self.settings=settings
		self.laserUnit=laserUnit
		
		self.stackInfo.close()
		
	def setName(self, name):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		self.stackInfo.setMetaData('name', name)
		self.stackInfo.close()
		
	def getName(self):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		data=self.stackInfo.getMetaData('name')
		self.stackInfo.close()
		return data
				
	def setYStart(self,yStart):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		minYPos=self.piezoPositioner.settings.coordinateRanges[0][0]
		maxYPos=self.piezoPositioner.settings.coordinateRanges[1][0]
		if minYPos<yStart<maxYPos:
			self.stackInfo.setMetaData('yStart', yStart)
		else:
			info('Microscope: y-Pos out of range!')
		self.stackInfo.close()
			
	def getYStart(self):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		data=self.stackInfo.getMetaData('yStart')	
		self.stackInfo.close()
		return data
		
	def setYStop(self,yStop):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		minYPos=self.piezoPositioner.settings.coordinateRanges[0][0]
		maxYPos=self.piezoPositioner.settings.coordinateRanges[1][0]
		if minYPos<yStop<maxYPos:
			self.stackInfo.setMetaData('yStop', yStop)
		else:
			info('Microscope: y-Pos out of range!')
		self.stackInfo.close()	
			
	def getYStop(self):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		data=self.stackInfo.getMetaData('yStop')
		self.stackInfo.close()
		return data
		
	def setDy(self,dy):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		minYPos=self.piezoPositioner.settings.coordinateRanges[0][0]
		maxYPos=self.piezoPositioner.settings.coordinateRanges[1][0]
		if minYPos<dy<maxYPos:
			self.stackInfo.setMetaData('dy', dy)
		else:
			info('Microscope: dy out of range!')
		self.stackInfo.close()	
			
	def getDy(self):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		data=self.stackInfo.getMetaData('dy')
		self.stackInfo.close()
		return data
	
	def setLaserPower(self,laserPower):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		wavelength=self.stackInfo.getMetaData('waveLength')
		self.stackInfo.close()
		if wavelength in self.settings.wavelengthAOTF:
			line = self.laserUnit.settings.wavelength[wavelength]
			minPower=self.laserUnit.settings.minPower[line]
			maxPower=self.laserUnit.settings.maxPower[line]
			
			self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
			if minPower<laserPower<maxPower:
				self.stackInfo.setMetaData('laserPower', laserPower)
			else:
				info('Microscope: Laser power out of range!')
			self.stackInfo.close()
			
		else:
			info('Microscope: Laser Power can be controled for this wavelength!')
		
			
			
	def getLaserPower(self):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		data=self.stackInfo.getMetaData('laserPower')
		self.stackInfo.close()
		return data
	
	def getWavelength(self):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		data=self.stackInfo.getMetaData('waveLength')
		self.stackInfo.close()
		return data
		
	def setBeamList(self, beamList):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		self.stackInfo.setMetaData('beamList', beamList)
		self.stackInfo.close()
		
	def getBeamList(self):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		data=self.stackInfo.getMetaData('beamList')
		self.stackInfo.close()
		return data
		
	def setBeamName(self, beamName):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		self.stackInfo.setMetaData('beamName', beamName)
		
		folderName=self.stackInfo.getMetaData('beamList')
		beamName=self.stackInfo.getMetaData('beamName')
		if ((beamName!=None) & (folderName!=None)):
			beam=self.beamControlWindow.beamControll.getBeam(folderName, beamName)
			wavelength=format(beam.wavelength, "g")	
			self.stackInfo.setMetaData('waveLength', wavelength)
		
			if wavelength in self.settings.wavelengthAOTF:
				line = self.laserUnit.settings.wavelength[wavelength]
				maxPower=self.laserUnit.settings.maxPower[line]
				self.stackInfo.setMetaData('laserPower', maxPower)
			else:
				self.stackInfo.setMetaData('laserPower', 0)
		else:
			self.stackInfo.setMetaData('waveLength', None)
			self.stackInfo.setMetaData('laserPower', 0)
		
		self.stackInfo.close()
		
		
	def getBeamName(self):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		data=self.stackInfo.getMetaData('beamName')
		self.stackInfo.close()
		return data
		
	def setExpTime(self, expTime):
		'''Sets the exposure time in s'''
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		if expTime<self.cam.settings.minLineInterval:
			expTime2=self.cam.settings.minLineInterval
		else:
			expTime2=expTime
			
		dataCorrect=False
		slitWidthOld=self.stackInfo.getMetaData('slitWidth')
		expTimeOld=expTime2
		j=0
		while (dataCorrect==False) & (j<3):
			slitWidthNew=self.checkSlitWidth(expTimeOld, slitWidthOld)
			expTimeNew=self.checkExpTimeNewTime(expTimeOld, slitWidthNew)
			dataCorrect=(slitWidthNew==slitWidthOld)&(expTimeNew==expTimeOld)
			slitWidthOld=slitWidthNew
			expTimeOld=expTimeNew
			if dataCorrect==False: 
				j=j+1
		if j==3:
			info('Microscope: No possible combination of Exposure Time and Slit Width found!')
		else:
			self.stackInfo.setMetaData('exposureTime', expTimeOld)
			self.stackInfo.setMetaData('slitWidth', slitWidthOld)	
			
	def getExpTimeMs(self):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		data=self.stackInfo.getMetaData('exposureTime')*10**3
		self.stackInfo.close()
		return data
		
	def setSlitWidth(self, slitWidth):
		'''Sets the slit width time in pixel'''
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		if slitWidth<1:
			slitWidth2=1.0
		elif slitWidth>self.cam.dataSize[0]:
			slitWidth2=self.cam.dataSize[0]
		else:
			slitWidth2=N.round(slitWidth)
		
		dataCorrect=False
		slitWidthOld=slitWidth2
		expTimeOld=self.stackInfo.getMetaData('exposureTime')
		j=0
		while (dataCorrect==False) & (j<3):
			expTimeNew1=self.checkExpTimeNewSlit(expTimeOld, slitWidthOld)
			expTimeNew2=self.checkExpTimeNewTime(expTimeNew1, slitWidthOld)
			dataCorrect=(expTimeNew1==expTimeOld)&(expTimeNew1==expTimeOld)
			expTimeOld=expTimeNew2
			if dataCorrect==False: 
				j=j+1
		if j==3:
			info('Microscope: No possible combination of Exposure Time and Slit Width found!')
		else:
			self.stackInfo.setMetaData('exposureTime', expTimeOld)
			self.stackInfo.setMetaData('slitWidth', slitWidthOld)	
			
	def getSlitWidthPix(self):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		data= self.stackInfo.getMetaData('slitWidth')
		self.stackInfo.close()
		return data
		
	def getSlitWidthUm(self):
		self.stackInfo=hdf5.openHDF5ImageStack(self.folder + '\\' +self.iD, mode = 'a')
		data=self.stackInfo.getMetaData('slitWidth')*self.cam.magnification[0]*10**6
		self.stackInfo.close()
		return data
	
	def checkSlitWidth(self, expTime, slitWidth):
		slitSpeedChip=slitWidth*self.cam.pixelSize/expTime
		if slitSpeedChip< self.cam.settings.minSlitSpeed:
			slitWidth2=N.ceil(self.cam.settings.minSlitSpeed/(self.cam.pixelSize/expTime))
		elif slitSpeedChip> self.cam.settings.maxSlitSpeed:	
			slitWidth2=N.floor(self.cam.settings.maxSlitSpeed/(self.cam.pixelSize/expTime))
		else:
			slitWidth2=slitWidth
		return slitWidth2
	
	def checkExpTimeNewSlit(self, expTime, slitWidth):
		slitSpeedChip=slitWidth*self.cam.pixelSize/expTime
		if slitSpeedChip<self.cam.settings.minSlitSpeed:
			expTime2=slitWidth*self.cam.pixelSize/self.cam.settings.minSlitSpeed
		elif slitSpeedChip> self.cam.settings.maxSlitSpeed:	
			expTime2=slitWidth*self.cam.pixelSize/self.cam.settings.maxSlitSpeed
		else:
			expTime2=expTime
		return expTime2
		
	def checkExpTimeNewTime(self, expTime, slitWidth):
		setLineinterval=expTime/slitWidth
		if expTime<setLineinterval:
			expTime2=setLineinterval
		elif expTime>setLineinterval*(self.cam.dataSize[0]+9):
			expTime2=setLineinterval*(self.cam.dataSize[0]+9)
		else:
			expTime2=expTime	
		return expTime2
		
		
class MiserbMicroscopeFast:

	def __init__(self, gui, piezoPositioner, cameraManager, galvoPositioner, laserUnit, cam, settings, AU):
		'''This is the class to use Miserb Microscope
 	
		gui:				the Pyshell, needed for loging the holograms			
		piezoPositioner:	analog Positioner of the probemount
		galvoPositioner:	analog Positioner of the scanmirror
		cameraManager:		controlls ToDo list of camera					
		laserUnit:			controller of the AOTF
		cam:				camera
		settings:			some settings for microscope
		'''
		self.gui=gui
		self.piezoPositioner = piezoPositioner
		self.cameraManager = cameraManager
		self.galvoPositioner = galvoPositioner
		self.laserUnit=laserUnit
		self.cam = cam
		self.settings=settings
		self.AU=AU
				
		#definitions
		self.objective=cam.MagnificationObjective
					
		# microscope status event
		self.microscopStatus = {
 		'standby' : Th.Event(),
 		'ready' : Th.Event()}
		
		self.microscopStatus['standby'].set()
		self.microscopStatus['ready'].set()
		
		# measurement started events
		self.meshStartedEvents = {
 		'imagePlane' : Th.Event(),
 		'imageStack' : Th.Event(),
 		'imageStackstoreDataToRAM' : Th.Event(),
 		'imageStackstoreDataToHD' : Th.Event(),
 		'imageStackSerial' : Th.Event(),
 		'dataToHDFinished' : Th.Event(),
 		'imageSingelPlane' : Th.Event(),
 		'imageSignelPlaneSerial': Th.Event()}
		
		self.meshFinishedEvents = {
 		'imageSignelPlaneSerial' : Th.Event(),
 		'imageStack' : Th.Event()}
		
		self.meshStartedEvents['imagePlane'].clear()
		self.meshStartedEvents['imageStack'].clear()
		self.meshStartedEvents['imageStackstoreDataToRAM'].clear()
		self.meshStartedEvents['imageStackstoreDataToHD'].clear()
		self.meshStartedEvents['imageStackSerial'].clear()
		self.meshStartedEvents['dataToHDFinished'].clear()
		self.meshStartedEvents['imageSingelPlane'].clear()
		self.meshStartedEvents['imageSignelPlaneSerial'].clear()
		
		self.meshFinishedEvents['imageSignelPlaneSerial'].set()
		self.meshFinishedEvents['imageStack'].set()
		
	
		
		#Threads
		self.storeStackDataToRAMThread = Th.Thread(target = self.storeStackDataToRAM, name = 'Store stack data to RAM')
		self.storeStackDataToRAMThread.start()
		self.storeStackDataToHDThread = Th.Thread(target = self.storeStackDataToHD, name = 'Store stack data to HD')
		self.storeStackDataToHDThread.start()
		self.controlImageStackSerialThread = Th.Thread(target = self.controlImageStackSerial, name = 'control imageStackSerial')
		self.controlImageStackSerialThread.start()
		self.storeSinglePlaneDataToRAMThread = Th.Thread(target = self.storeSinglePlaneDataToRAM, name = 'storeSinglePlaneDataToRAM')
		self.storeSinglePlaneDataToRAMThread.start()
		self.controlImageSignelPlaneSerialThread = Th.Thread(target = self.controlImageSignelPlaneSerial, name = 'controlImageSignelPlaneSerial')
		self.controlImageSignelPlaneSerialThread.start()
		
		
		#set some values
		self.showImage=False
		
		#microscope start and stop Task
		device=self.settings.device
		port=self.settings.port
		lines=list(self.settings.linesStopMesh)
		lines.append(self.settings.linesStartMesh[0])
		self.micControl = NIDAQmx.NIDAQmxDigitalOutputTask("microscopeControl", device, port, lines)
		
		self.micStartData=N.ones((2,1000), dtype=N.uint8)
		self.micStartData[1,0]=0
		self.micStartData[1,999]=0
		
		self.micStopData=N.zeros((2,1000), dtype=N.uint8)
			
				
	def startImagePlane(self, slitWidth=0.00001, expTime=0.0083333, laserColor='blue', wavelength=491.5):
		""" start the confocal live imaging
 
 		@param slitWidth: width of confocal slit [m] (object plane) (is changed to be exactly a multiple of the pixel size)
 		@type slitWidth: float
 		@param expTime: [s]
 		@type expTime: float
 		@param laserColor: chose 'blue', 'red', 'green' or '2p'
 		@type laserColor: string
 		@param galvoOff: offset of beam 
 		@type galvoOff: float
 		"""
		
		self.microscopStatus['ready'].clear()
		
		#store input values 
		self.expTimeSpecified=expTime
		self.slitWidth=N.round(slitWidth/N.abs(self.cam.magnification[0]))*N.abs(self.cam.magnification[0])
		self.laserColor=laserColor
		self.galvoOff=-self.AU.XPos[format(wavelength, "g")]
		
		self.showImage=True
		
		self.startBasic(False)
		
		#set measurement started event
		self.meshStartedEvents['imagePlane'].set()
				
		#start measurement
		self.startMicroscope()
		
				
	def stopImagePlane(self):
		
		self.stopBasic()
		
		#clear measurement started event
		self.meshStartedEvents['imagePlane'].clear()
		self.microscopStatus['ready'].set()
	
	def startImageSingelPlane(self, slitWidth=0.00001, expTime=0.0083333, laserColor='blue', laserPower=9.4, holoBitmap=None, wavelength=491.5):
		""" start the confocal live imaging
 
 		@param slitWidth: width of confocal slit [m] (object plane) (is changed to be exactly a multiple of the pixel size)
 		@type slitWidth: float
 		@param expTime: [s]
 		@type expTime: float
 		@param laserColor: chose 'blue', 'red', 'green' or '2p'
 		@type laserColor: string
 		@param galvoOff: offset of beam 
 		@type galvoOff: float
 		"""
		
		self.microscopStatus['ready'].clear()
		
		#store input values 
		self.expTimeSpecified=expTime
		self.slitWidth=N.round(slitWidth/N.abs(self.cam.magnification[0]))*N.abs(self.cam.magnification[0])
		self.laserColor=laserColor
		self.galvoOff=-self.AU.XPos[format(wavelength, "g")]
		self.laserPower=laserPower
		self.holoBitmap=holoBitmap
		
		self.zeroBitmap=numpyArrayToBitmap(N.zeros(self.AU.hologramSettings.dimensions))
		
		self.showImage=False
				
		self.startBasic(False,singlePlane=True)
				
		#set measurement started event
		self.meshStartedEvents['imageSingelPlane'].set()
						
			
	def stopImageSingelPlane(self):
				
				
		#switch to normal camera mode
		self.cam.setTrigger(self.cam.settings.defaultTrigger)
		self.cam.setSensorMode('AREA')
		
		if self.digOut:
			del self.digOut 
		if self.anaOut:
			del self.anaOut 
		if self.clkSignal:
			del self.clkSignal
		
		#events
		self.meshStartedEvents['imagePlane'].clear()
		self.microscopStatus['ready'].set()
	
	def startImageStack(self, holo, slitWidth=10.0*10**-6, expTime=1.0*0.0083333, yRegion=[0.0,50.0,10.0], laserPower=9.4, laserColor='blue', folder="G:\\Tobias\\Messungen\\newMeasurement", storeData=True, showImage=False, wavelength=491.5):
		""" start the confocal stack imaging
 
 		@param slitWidth: width of confocal slit [m] (object plane) (is changed to be exactly a multiple of the pixel size)
 		@type slitWidth: float
 		@param expTime: [s]
 		@type expTime: float
 		@param yRegion: hight of stack and step size [start position, stop position, setp size] [um] (max range: 0-320)
 		@type yRegion: float array (size 3)
 		@param holo: hologram (already corrected)
 		@type holo: N.arrays
 		@param mode: the mode how the sample is scanned, following are avialable:
 			1 -> 	whole sample is scanned by one hologram, then by the next
 			2 -> 	every plane scanned by all holograms before changing plane 
 		@type mode: integer
 		@param laserPower: AOTF Voltage to control laserpower [V] (range: 0-8)
 		@type laserPower: float
 		@param laserColor: chose 'blue', 'red', 'green' or '2p'
 		@type laserColor: string
 		@param folder: folder to store imagestack data
 		@type folder: string
 		@param storeData: set  True to store imaged stack
 		@type storeData: bolean
 		@param showImage: set  True to show image in camera manager
 		@type showImage: bolean
 		@param galvoOff: offset of beam 
 		@type galvoOff: float
 		"""
		
		self.microscopStatus['ready'].clear()
		self.meshFinishedEvents['imageStack'].clear()
		
		#store input values 
		self.holo=holo
		self.expTimeSpecified=expTime
		self.slitWidth=N.round(slitWidth/N.abs(self.cam.magnification[0]))*N.abs(self.cam.magnification[0])
		self.yRegion=list(yRegion)
		self.laserPower=laserPower
		self.laserColor=laserColor
		self.stackFolder=folder
		self.storeData=storeData
		self.showImage=showImage
		self.galvoOff=-self.AU.XPos[format(wavelength, "g")]
		
		self.startBasicStack()
		self.startBasic(True)
		
		#set measurement started event
		self.meshStartedEvents['imageStack'].set()
		self.meshStartedEvents['imageStackstoreDataToRAM'].set()
		
		
		#start measurement
		self.startMicroscope()
		
	def stopImageStack(self):
		self.stopBasic()
		
		#clear measurement started event
		
		self.meshStartedEvents['imageStack'].clear()	
		self.microscopStatus['ready'].set()
		self.meshFinishedEvents['imageStack'].set()
		
	
	def startImageStackSerial(self, holoList, slitWidthList=[10.0*10**-6], expTimeList=[1.0*0.0083333], yRegionList=[[0.0,50.0,10.0]], laserPowerList=[9.4], laserColorList=['blue'], folderList=['mesh1'], mainFolder="G:\\Tobias\\temp\\newMeasurement", wavelengthList=[491.5]):
		""" start measurement of n stacks (n=len(holoList))
 		
 		stack i is measured with the element on position i of the follwoing lists as input:
 			-holoList
 			-slitWidthList
 			-expTimeList
 			-yRegionList
 			-laserPowerList
 			-laserColorList  
 			(see startImageStack)
 		
 		data is stored in the folder mainFolder + folderList[i] 	
 		@type mainFoler: string
 		@type folderList: list of strings	
 		
 		@param galvoOff: offset of beam 
 		@type galvoOff: float
 		"""
		
		self.holoList=holoList
		self.slitWidthList=slitWidthList
		self.expTimeList=expTimeList
		self.yRegionList=yRegionList
		self.laserPowerList=laserPowerList
		self.laserColorList=laserColorList
		self.mainFolder=mainFolder
		self.folderList=folderList
		self.wavelengthList=wavelengthList
		
		if not os.path.isdir(self.mainFolder):
			os.mkdir(self.mainFolder)
		
		#set number of stacks and stack start index
		self.numberStacks=len(self.holoList)
		self.indexStacks=0
		
		self.meshStartedEvents['imageStackSerial'].set()	
	
	def startImageSignelPlaneSerial(self, holoList, slitWidthList=[10.0*10**-6], expTimeList=[1.0*0.0083333], yRegion=[0.0,50.0,10.0], laserPowerList=[9.4], laserColorList=['blue'], folderList=['mesh1'], mainFolder="G:\\Tobias\\temp\\newMeasurement", wavelength=491.5):
		""" start measurement of n*m images (n=len(holoList), m= y Positions)
 		
 		for every y position j
 		image i is measured with the element on position i of the follwoing lists as input:
 			-holoList
 			-slitWidthList
 			-expTimeList
 			-laserPowerList
 			-laserColorList  
 			(see startImageStack)
 		
 		data is stored in the folder mainFolder + folderList[i] 	
 		@type mainFoler: string
 		@type folderList: list of strings	
 		
 		@param galvoOff: offset of beam 
 		@type galvoOff: float
 		"""
		
		self.holoList=holoList
		self.slitWidthList=slitWidthList
		self.expTimeList=expTimeList
		self.laserPowerList=laserPowerList
		self.laserColorList=laserColorList
		self.mainFolder=mainFolder
		self.folderList=folderList
		self.wavelength=wavelength
		
		self.yList=N.arange(yRegion[0],yRegion[1],yRegion[2])
		
		if not os.path.isdir(self.mainFolder):
			os.mkdir(self.mainFolder)
		
		for i in range(len(self.folderList)):
			folder =  self.mainFolder + '\\' + self.folderList[i]
			if not os.path.isdir(folder):
					os.mkdir(folder)
		
		#set number of stacks and stack start index
		self.numberY=len(self.yList)
				
		self.numberHolo=len(self.holoList)
		
		self.meshFinishedEvents['imageSignelPlaneSerial'].clear()		
		self.meshStartedEvents['imageSignelPlaneSerial'].set()
		
	def calcOutputData(self, stack):
		""" Calculates the output data for plane measurement
 		@param stack: if True data is calculated for imageStack; if False data is calculated for imagePlane
 		@type stack: boolean		
 		"""
		
		#calculate scan range (for explanation see diagram labbook Tobias Meinert 13/09/25) 
		self.cam.getDataSize()
		self.chipSizeImagePlane=self.cam.dataSize[0]*N.abs(self.cam.magnification[0])
		self.scanAreaExtention=self.expTimeActual*self.slitSpeedActual/2.0-N.abs(self.cam.magnification[0])/2.0
		self.scanArea=self.chipSizeImagePlane+2*self.scanAreaExtention
		self.lowerBound=-self.scanArea/2.0
		self.upperBound=self.scanArea/2.0
		
		#calculate time segments and number of samples per time segment (for explanation see diagram labbook Tobias Meinert 13/09/25)  
		self.cam.getLightsheetSpeed(mode='DCAM_IDPROP_INTERNAL_LINEINTERVAL')
		self.timeResetCamTrig=0.5*self.cam.lightsheetLineinterval
		self.timeWait=9.5*self.cam.lightsheetLineinterval
		self.timeScan=float((self.cam.dataSize[0]-1))*self.cam.lightsheetLineinterval+self.expTimeActual
		self.timeMoveBack=50.0*self.cam.lightsheetLineinterval
		self.timeWaitRestart=0.0*self.cam.lightsheetLineinterval
		self.timeTotal=self.timeResetCamTrig+self.timeWait+self.timeScan+self.timeMoveBack+self.timeWaitRestart
		
		self.sampleNumberResetCamTrig=N.round(self.timeResetCamTrig*self.sampleRateActual)
		self.sampleNumberWait=N.round(self.timeWait*self.sampleRateActual)
		self.sampleNumberScan=N.round(self.timeScan*self.sampleRateActual)
		self.sampleNumberMoveBack=N.round(self.timeMoveBack*self.sampleRateActual)
		self.sampleNumberWaitRestart=N.round(self.timeWaitRestart*self.sampleRateActual)
		self.sampleNumberTotal=self.sampleNumberResetCamTrig+self.sampleNumberWait+self.sampleNumberScan+self.sampleNumberMoveBack+self.sampleNumberWaitRestart
		
		#generate mirror wave						
		self.waveWaitMeter=N.ones(self.sampleNumberWait+self.sampleNumberResetCamTrig)*self.lowerBound
				
		stepSize=(self.scanArea)/(self.sampleNumberScan-1.0)
		self.waveScanMeter=N.arange(self.lowerBound,self.upperBound+stepSize/2.0,stepSize)
		
		stepSize=(self.scanArea)/(self.sampleNumberMoveBack-1.0)
		self.waveMoveBackMeter=N.arange(self.lowerBound,self.upperBound+stepSize/2.0,stepSize)[::-1]
		
		self.waveWaitRestartMeter=N.ones(self.sampleNumberWaitRestart)*self.lowerBound
		
		self.waveGalvoPositionerMeter=N.append(N.append(N.append(self.waveWaitMeter,self.waveScanMeter),self.waveMoveBackMeter),self.waveWaitRestartMeter)+self.galvoOff
		self.waveGalvoPositionerVolt=self.waveGalvoPositionerMeter*self.galvoPositioner.coordinateToChannelMapping[0,0]
		
		#generate camera trigger
		self.camTrigger=N.append(N.zeros(self.sampleNumberResetCamTrig),N.append(N.ones(self.sampleNumberWait+self.sampleNumberScan),N.zeros(self.sampleNumberMoveBack+self.sampleNumberWaitRestart)))
		self.camtriggerVolt=self.camTrigger*self.cam.settings.triggerVoltage
		
		#generate laser trigger
		self.laserTrigger=N.zeros((self.laserUnit.settings.numberOfLaser,self.sampleNumberTotal), dtype=N.uint8)
		if self.laserColor != "2p":
			line = self.laserUnit.settings.lineNames[self.laserColor]
			self.laserTrigger[line,:]=N.append(N.append(N.zeros(self.sampleNumberWait+self.sampleNumberResetCamTrig),N.ones(self.sampleNumberScan)),N.zeros(self.sampleNumberMoveBack+self.sampleNumberWaitRestart))
		
		#generate piezo trigger
		self.piezoTrigger=N.zeros((1,self.sampleNumberTotal), dtype=N.uint8)	
		self.piezoTrigger[0,:]=N.append(N.zeros(self.sampleNumberResetCamTrig+self.sampleNumberWait+self.sampleNumberScan),N.ones(self.sampleNumberMoveBack+self.sampleNumberWaitRestart))
		
		#combine analog data
		self.anaOutData=N.array([self.waveGalvoPositionerVolt,self.camtriggerVolt])
		
		#combine digital data
		if stack == True:
			self.digOutData=N.zeros((self.laserUnit.settings.numberOfLaser+1,self.sampleNumberTotal), dtype=N.uint8)
			self.digOutData[0:self.laserUnit.settings.numberOfLaser,:]=self.laserTrigger
			self.digOutData[self.laserUnit.settings.numberOfLaser,:]=self.piezoTrigger
		if stack == False:
			self.digOutData=N.zeros((self.laserUnit.settings.numberOfLaser,self.sampleNumberTotal), dtype=N.uint8)
			self.digOutData[0:self.laserUnit.settings.numberOfLaser,:]=self.laserTrigger
							
		#send data to task (don't start the task)
		self.digOut.setData(self.digOutData,autostart=False)
		self.anaOut.setData(self.anaOutData,autostart=False)
	
	
			
	def startBasic(self, stack, singlePlane=False):
		""" set parameters to prepare for measurement
 		@param stack: if True data is calculated for imageStack; if False data is calculated for imagePlane
 		@type stack: boolean		
 		"""
				
		#check input values
		self.slitSpeedSpecified=self.slitWidth/self.expTimeSpecified
		if self.slitSpeedSpecified*self.objective < 0.0065:
			raise Exception("Speed of confocal slit to low! Increase slitWidth or decrease expTime")
			
		if self.slitSpeedSpecified*self.objective > 0.667:
			raise Exception("Speed of confocal slit to high! Increase expTime or decrease slitWidth")
		
		# remove Items from Camera Manager
		self.cameraManager.setState('off')
		self.cameraManager.switchOnTodoItems(['startAcquisition'],False)	
		if self.showImage==True :
			self.cameraManager.setState('on')
		
		#generate Outputtasks
		self.sampleRateSpecified=500000 
		self.sampleNumberMax=3*self.sampleRateSpecified  #maximum Length of Sample assumed as 3s (slowest scan=2.048s)
		self.sampleRateActual=self.sampleRateSpecified			
		
		#generate analog output task for cam trigger and galvo mirror 
		channels = [self.galvoPositioner.settings.channels[0],self.cam.settings.channels[0]]
		channelRanges = N.array([[-10,10],[-10,10]])
				
		#set real analog output task		
		#self.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOutImagePlane", 1, channels,channelRanges, \
		#	self.sampleRateSpecified,self.sampleNumberMax, False, scopeWindow = None)
		
				
		if singlePlane==False:
			self.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOutImagePlane", 1, channels,channelRanges, \
				self.sampleRateSpecified,self.sampleNumberMax, False, scopeWindow = None, clock='/Dev1/Ctr1InternalOutput')	
		else:
			self.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOutImagePlane", 1, channels,channelRanges, \
				self.sampleRateSpecified,self.sampleNumberMax, True, scopeWindow = None)
		
								
		#generate digital output task for laser modulation 
		device=self.laserUnit.settings.device
		port=self.laserUnit.settings.port
		lines=list(self.laserUnit.settings.lines)
		if stack == True:
			lines.append(self.piezoPositioner.settings.linesClock[0])
		self.digOut = NIDAQmx.NIDAQmxDigitalOutputTask("digOutImagePlane", device, port, lines)
		#self.digOut.setTiming(self.sampleRateSpecified, self.sampleNumberMax, False, clock='/Dev1/ao/SampleClock')
		if singlePlane==False:
			self.digOut.setTiming(self.sampleRateSpecified, self.sampleNumberMax, False, clock='/Dev1/Ctr1InternalOutput')
		else:
			self.digOut.setTiming(self.sampleRateSpecified, self.sampleNumberMax, True, clock='/Dev1/ao/SampleClock')
		#set exposure time		
		self.cam.setExposureTime(self.expTimeSpecified)
		self.cam.getExposureTime()
		self.expTimeActual=self.cam.expTime
		
		#switch to lightsheet mode
		self.slitSpeedSpecified=self.slitWidth/self.expTimeActual
		self.cameraManager.camera.setSensorMode('PROGRESSIVE')
		self.cameraManager.camera.setLightsheetSpeed(self.slitSpeedSpecified*self.cam.pixelSize/N.abs(self.cam.magnification[0]))
		self.cameraManager.camera.getLightsheetSpeed()
		self.cameraManager.camera.setReadoutDirection('FORWARD')
		self.slitSpeedActual=self.cameraManager.camera.lightsheetSpeed*N.abs(self.cam.magnification[0])/self.cam.pixelSize
		
		#switch camera to external triggering 
		self.cameraManager.camera.setTrigger('EXTERNAL')
		
		#calculate output Data
		self.calcOutputData(stack)		
				
		#generate clk to trigger outputtasks
		self.clkSignal=NIDAQmx.NIDAQmxFrequenceGeneration('clkSignal', self.sampleRateSpecified, 0.5, N.int(self.sampleNumberTotal))		
		self.clkSignal.triggerToDigitalInput(1, self.settings.pfiNidaqTrig)		
		
		#set camera output trigger    
		self.cam.setOutputTrigger('READOUTEND', polarity='POSITIVE', delay=2*self.timeMoveBack-1.0*self.cam.settings.readOutTimeLine, period=self.timeResetCamTrig+self.timeWait, kind='PROGRAMABLE', preHsyncCount=0)
	
	
	def startBasicStack(self):
		
		#correct input values
		if self.laserPower>self.laserUnit.settings.maxPower[0]:
			self.laserPower=self.laserUnit.settings.maxPower[0]
		elif self.laserPower<0:
			self.laserPower=0
		
		#set piezo to start position and set relative move to required value
		self.piezoPositioner.open()
		self.piezoPositioner.moveAbs([self.yRegion[0]*10**-6-self.yRegion[2]*10**-6])
		self.piezoPositioner.moveAbs([self.yRegion[0]*10**-6])
		self.piezoPositioner.close()
		
		#calculate number of planes and set plane start index
		self.numberPlanes=int(N.floor((self.yRegion[1]-self.yRegion[0])/self.yRegion[2]+1))
		self.indexPlanes=0
		
		#generate imagestacks to store data
		self.cam.getDataSize()
		self.imageData=N.ndarray((self.numberPlanes,self.cam.getData().shape[0],self.cam.getData().shape[0]),dtype=N.uint16)
		
		#generate list to store framerate information
		self.frameTime=[]
		
		#setlaser power
		self.laserUnit.setAOTFModulation(self.laserPower)
		
		#set hologram
		self.gui.slmWindow.displayBitmap(self.holo.SLMBitmap)
		
	def stopBasic(self):
		""" set parameters after measurement
		@param stack: if True data is calculated for imageStack; if False data is calculated for imagePlane
		@type stack: boolean		
		"""
		
		#stop camera manager
		self.cameraManager.setState('off')
		
		self.stopMicroscope()
		
		
		self.meshStartedEvents['imagePlane'].clear()
		
		#switch to normal camera mode
		self.cam.setTrigger(self.cam.settings.defaultTrigger)
		self.cam.setSensorMode('AREA')
		
		#delete NIDAQ tasks
		if self.digOut:
			del self.digOut 
		if self.anaOut:
			del self.anaOut 
		if self.clkSignal:
			del self.clkSignal
		
		#reset galvo and laser unit
		self.galvoPositioner.close()
		self.galvoPositioner.open()
		self.laserUnit.close()
		self.laserUnit.open()
		
		#reset piezo
		self.piezoPositioner.open()
		self.piezoPositioner.moveAbs([0])
		T.sleep(0.5)
		self.piezoPositioner.setPosZero()
		self.piezoPositioner.close()
				
		# insert Items to Camera Manager
		self.cameraManager.switchOnTodoItems(['startAcquisition'],True)	
		self.cameraManager.setState('on')	
		
	def startMicroscope(self):
		self.digOut.start()
		self.anaOut.start()
		self.clkSignal.start()
		
		T.sleep(0.1)
		
		self.micControl.setData(self.micStartData)
		
	def stopMicroscope(self):	
		
		self.micControl.setData(self.micStopData)
				
		self.clkSignal.stop()
		self.digOut.stop()
		self.anaOut.stop()
	
	def storeStackDataToRAM(self):
		while self.microscopStatus['standby'].isSet():
			self.meshStartedEvents['imageStackstoreDataToRAM'].wait()
			
			#wait till camera captured image
			self.cam.waitForAcquisition()
			
			#store image to RAM
			self.imageData[self.indexPlanes,:,:]=self.cam.getData()
			
			#save frame time
			self.frameTime.append(T.clock())
			
			#change index
			self.indexPlanes=self.indexPlanes+1
			
			#stop if stack is finished
			if self.indexPlanes==self.numberPlanes:
				self.meshStartedEvents['imageStackstoreDataToRAM'].clear()
				self.meshStartedEvents['imageStackstoreDataToHD'].set()
	
	def storeStackDataToHD(self):
		while self.microscopStatus['standby'].isSet():
			self.meshStartedEvents['imageStackstoreDataToHD'].wait()
			self.meshStartedEvents['imageStackstoreDataToHD'].clear()
			
						
			self.stopImageStack()			
			self._storeStackDataToHD(self.stackFolder, self.imageData, self.expTimeActual, self.slitWidth, self.yRegion, self.laserPower, self.frameTime)
			
			
	
	def _storeStackDataToHD(self, stackFolder, imageData, expTimeActual, slitWidth, yRegion, laserPower, frameTime):
		
		if self.storeData==True:
		
			if not os.path.isdir(stackFolder):
				os.mkdir(stackFolder)
		
			imageDataFolder=stackFolder + '\\imageData'
			if not os.path.isdir(imageDataFolder):
				os.mkdir(imageDataFolder)
			evaluationDataFolder=stackFolder + '\\evaluationData'
			if not os.path.isdir(evaluationDataFolder):
				os.mkdir(evaluationDataFolder)
			resultsFolder=stackFolder + '\\results'
			if not os.path.isdir(resultsFolder):
				os.mkdir(resultsFolder)
			infoFolder=stackFolder + '\\measureInfo'
			if not os.path.isdir(infoFolder):
				os.mkdir(infoFolder)
		
			for i in range(0,self.numberPlanes):
				tiffName=imageDataFolder + "/" + "layer" + format(i, "03d") 		
				M.Utilities.store(imageData[i,:,:], tiffName, "TIFF", force = True)
	
				#write file with image information
				measurementInformation = ""
				measurementInformation = \
				stackFolder + "\n" + \
				"\n" + \
				"Exposure time:" + "\t" + format(expTimeActual) + "\n" + \
				"Slit width:" + "\t" + format(slitWidth) + "\n" + \
				"y Position:" + "\n" + \
				"\t" + "Start:" + "\t" + format(yRegion[0]) + "\n" + \
				"\t" + "End:" + "\t" + format(yRegion[1]) + "\n" + \
				"\t" + "Step:" + "\t" + format(yRegion[2]) + "\n" + \
				"Laser power:" + "\t" + format(laserPower) 
	
				M.Utilities.outputAssistant(measurementInformation, "measurementInformation", 0,1,0,\
										folder=infoFolder,fileType='txt',time=False,gui=None)
		
				frameTimeStr=""
				for i in range(0, len(frameTime)):
					frameTimeStr=frameTimeStr	+ "\n" + format(frameTime[i]-frameTime[0], "12f") 
				M.Utilities.outputAssistant(frameTimeStr, "frameRateImformation", 0,1,0,folder=infoFolder,fileType='txt',time=False,gui=None)
	
	def storeSinglePlaneDataToRAM(self):
		while self.microscopStatus['standby'].isSet():
			self.meshStartedEvents['imageSingelPlane'].wait()
			
			#prepareImaging
			self.laserUnit.setAOTFModulation(self.laserPower)
			self.gui.slmWindow.displayBitmap(self.holoBitmap)
			
			T.sleep(0.2)
			
			#startImaging
			self.digOut.start()
			self.anaOut.start()
			
			#wait till camera captured image
			self.cam.waitForAcquisition()
			
			#stop illumination
			self.laserUnit.setAOTFModulation(0)
			self.gui.slmWindow.displayBitmap(self.zeroBitmap)
			
			self.singlePlaneImageData=self.cam.getData()		
			
			
			self.meshStartedEvents['imageSingelPlane'].clear()
			self.stopImageSingelPlane()	
			
		
	def controlImageStackSerial(self):
		while self.microscopStatus['standby'].isSet():
			self.meshStartedEvents['imageStackSerial'].wait()
			folder=self.mainFolder + '\\' + self.folderList[self.indexStacks]
			self.startImageStack(holo=self.holoList[self.indexStacks], slitWidth=self.slitWidthList[self.indexStacks], expTime=self.expTimeList[self.indexStacks], yRegion=self.yRegionList[self.indexStacks], laserPower=self.laserPowerList[self.indexStacks], laserColor=self.laserColorList[self.indexStacks], folder=folder, storeData=True, showImage=False, wavelength=self.wavelengthList[self.indexStacks])
			self.microscopStatus['ready'].clear()
			self.microscopStatus['ready'].wait()
			self.indexStacks=self.indexStacks+1
			if self.indexStacks==self.numberStacks:
				self.meshStartedEvents['imageStackSerial'].clear()
	
	def controlImageSignelPlaneSerial(self):
		while self.microscopStatus['standby'].isSet():
			self.meshStartedEvents['imageSignelPlaneSerial'].wait()
			self.piezoPositioner.open()
			self.cameraManager.setState('off')
			for j in range(self.numberY):
				self.piezoPositioner.moveAbs([self.yList[j]*10**-6])
				T.sleep(0.01)				
				for i in range(self.numberHolo):
					folder=self.mainFolder + '\\' + self.folderList[i]	
					T.sleep(0.2)			
					self.startImageSingelPlane(slitWidth=self.slitWidthList[i], expTime=self.expTimeList[i], laserColor=self.laserColorList[i], laserPower=self.laserPowerList[i], holoBitmap=self.holoList[i], wavelength=self.wavelength)
					self.microscopStatus['ready'].clear()
					self.microscopStatus['ready'].wait()
					tiffName=folder + "/" + "layer" + format(j, "03d") 		
					M.Utilities.store(self.singlePlaneImageData, tiffName, "TIFF", force = True)
					
			self.meshStartedEvents['imageSignelPlaneSerial'].clear()
			self.meshFinishedEvents['imageSignelPlaneSerial'].set()
			self.cameraManager.switchOnTodoItems(['startAcquisition'],True)
			self.cameraManager.setState('on')
	
	
	