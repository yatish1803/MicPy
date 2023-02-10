import	numpy as N
import	matplotlib.pyplot as plt
import	math
import	time as T
import	threading as Th
import	matplotlib.pyplot as P
import	sys, os

import MicroscopyPython as M

from MicroscopyPython import Utilities, NIDAQmx	
from MicroscopyPython.Core import info, warning		

class MiserbMicroscope:

	def __init__(self, gui, piezoPositioner, cameraManager, galvoPositioner, laserUnit, cam):
		'''This is the class to use Miserb Microscope
	
		gui:					the Pyshell, needed for loging the holograms			
		piezoPositioner:	analog Positioner of the probemount
		galvoPositioner:	analog Positioner of the scanmirror
		cameraManager:	controlls ToDo list of camera					
		laserUnit:			controller of the AOTF
		cam:                Camera
		'''
		self.gui=gui
		self.piezoPositioner = piezoPositioner
		self.cameraManager = cameraManager
		self.galvoPositioner = galvoPositioner
		self.laserUnit=laserUnit
		self.cam=cam
		
		#definitions
		self.magnificationMicroscope=0.63
		self.magnificationObjecitve=40.0
		self.magnification=self.magnificationMicroscope*self.magnificationObjecitve
		self.objective=self.magnification # old name
		
		
		# fill itemList of cameraManager
		self.cameraManager.setState('off')
		if not self.cameraManager.todoItems.has_key('startScan'):
			self.cameraManager.insertTodoItem('startScan', 0,self.startScan)	
		self.cameraManager.setState('on')
		
		# measurement started/finished flags
		self.startedLiveImagingConfocal = False
		self.startedImageStackConfocal = False
		
		self.micStateEvents = {
		'micReady' : Th.Event()}
		self.micStateEvents['micReady'].set()
		
				
	def startImageStackConfocal(self, holos, slitWidth=10.0*10**-6, expTime=1.0*0.0083333, yRegion=[0.0,50.0,10.0], mode=1, laserPower=[8.0], laserColor='blue', filename="stack", folder="G:\\Tobias\\Messungen\\newMeasurement", storeData=False, galvoOff=0):
		""" start the confocal stack imaging

		@param slitWidth: width of confocal slit [m] (object plane) (is changed to be exactly a multiple of the pixel size)
		@type slitWidth: float
		@param expTime: [s]
		@type expTime: float
		@param yRegion: height of stack and step size [start position, stop position, step size] [um] (max range: 0-320)
		@type yRegion: float array (size 3)
		@param holo: holograms (already corrected)
		@type holo: list of N.arrays
		@param mode: the mode how the sample is scanned, following are avialable:
			1 -> 	whole sample is scanned by one hologram, then by the next
			2 -> 	every plane scanned by all holograms before changing plane 
		@type mode: integer
		@param laserPower: AOTF Voltage to control laserpower [V] (range: 0-8)
		@type laserPower: float
		@param laserColor: chose 'blue', 'red', 'green' or '2p'
		@type laserColor: string
		@param filename: name of recorded imagestack
		@type filename: string
		@param folder: folder to store imagestack data
		@type folder: string
		@param storeData: set  True to store imaged stack
		@type storeData: bolean
		@param galvoOff: offset of beam 
		@type galvoOff: float
		"""
		
		self.micStateEvents['micReady'].clear()
		
		self._startBasic(expTime,laserColor)
		self._startBasicConfocal(slitWidth,galvoOff)
		self._startBasicImageStack(laserPower, mode, yRegion, holos, filename, folder, storeData)
		
		#set start flag
		self.startedImageStackConfocal = True
		
		#start image stack
		self.runMicroscope()
	
	def stopImageStackConfocal(self):
		
		#switch to normal camera mode
		self.cam.setSensorMode('AREA')
		self.cam.setTrigger(self.cam.settings.defaultTrigger)
		
		#delete NIDAQ tasks
		if self.digOut:
			self.digOut.stop()
			del self.digOut #.clear()
		if self.anaOut:
			self.anaOut.stop()
			del self.anaOut #.clear()
		
		self.piezoPositioner.close()
		self.piezoPositioner.open()
		self.galvoPositioner.close()
		self.galvoPositioner.open()
		self.laserUnit.close()
		self.laserUnit.open()
				
		#switch on cameraManager
		self.cameraManager.setState('on')
		
		#info: Measurement finished
		info("Measurement finished")
		
		if self.storeData==True:
			self.writeImageDataToDiscConfocal()
			info("Data stored")
	
		#unset start flag
		self.startedImageStackConfocal = False
				
		T.sleep(5)
		#set old exposure time -> may cause trouble if cameraMangar hasn't fully restarted 
		self.cam.setExposureTime(self.oldExpTime)
		info("Ready to start Microscope again")
		self.micStateEvents['micReady'].set()
		
	def startLiveImagingConfocal(self, slitWidth=0.00001, expTime=0.0083333, laserColor='blue',galvoOff=0):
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
		
		self.micStateEvents['micReady'].clear()
		
		self._startBasic(expTime,laserColor)
		self._startBasicConfocal(slitWidth,galvoOff)
	
		#switch on cameraManager and change todo items
		self.cameraManager.switchOnTodoItems(['startScan'],True)
		self.cameraManager.switchOnTodoItems(['startAcquisition'],False)	
		self.cameraManager.setState('on')
		
		#set start flag
		self.startedLiveImagingConfocal = True
		
	def stopLiveImagingConfocal(self):
		
		#turn off devices
		self.cameraManager.setState('off')
		
		#switch to normal camera mode
		self.cam.setTrigger(self.cam.settings.defaultTrigger)
		self.cam.setSensorMode('AREA')
		
		#change todo items
		self.cameraManager.switchOnTodoItems(['startScan'],False)	
		self.cameraManager.switchOnTodoItems(['startAcquisition'],True)		
		
		#delete NIDAQ tasks
		if self.digOut:
			self.digOut.stop()
			del self.digOut #.clear()
		if self.anaOut:
			self.anaOut.stop()
			del self.anaOut #.clear()
		
		self.galvoPositioner.close()
		self.galvoPositioner.open()
		self.laserUnit.close()
		self.laserUnit.open()
						
		#switch on cameraManager
		self.cameraManager.setState('on')
				
				
		#unset start flag
		self.startedLiveImagingConfocal = False
		
		T.sleep(5)
		#set old exposure time -> may cause trouble if cameraMangar hasn't fully restarted 
		self.cam.setExposureTime(self.oldExpTime)
		info("Ready to start Microscope again")
		
		self.micStateEvents['micReady'].set()
		
	def calcOutputDataConfocal(self): 
		""" Calculates the output Data for confocal Measurement
		"""
		
		#calculate scan range (for explanation see diagram labbook Tobias Meinert 13/09/25) 
		self.cam.getDataSize()
		self.chipSizeImagePlane=self.cam.dataSize[0]*self.cam.magnification[0]
		self.scanAreaExtention=self.expTimeActual*self.slitSpeedActual/2.0-self.cam.magnification[0]/2.0
		self.scanArea=self.chipSizeImagePlane+2*self.scanAreaExtention
		self.lowerBound=-self.scanArea/2.0
		self.upperBound=self.scanArea/2.0
		
		#calculate time segments and number of samples per time segment (for explanation see diagram labbook Tobias Meinert 13/09/25)  
		self.cam.getLightsheetSpeed(mode='DCAM_IDPROP_INTERNAL_LINEINTERVAL')
		self.timeWait=9.5*self.cam.lightsheetLineinterval
		self.timeScan=(self.scanArea)/self.slitSpeedActual
		self.timeMoveBack=1e-3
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
		
		self.waveGalvoPositionerMeter=N.append(N.append(N.append(self.waveWaitMeter,self.waveScanMeter),self.waveMoveBackMeter),self.waveWaitRestartMeter)+self.galvoOff
		self.waveGalvoPositionerVolt=self.waveGalvoPositionerMeter*self.galvoPositioner.coordinateToChannelMapping[0,0]
		
		#generate camera trigger
		self.camTrigger=N.append(N.ones(self.sampleNumberWait+self.sampleNumberScan),N.zeros(self.sampleNumberMoveBack+self.sampleNumberWaitRestart))
		self.camtriggerVolt=self.camTrigger*self.cam.settings.triggerVoltage
		
		#generate laser trigger
		self.laserTrigger=N.zeros((self.laserUnit.settings.numberOfLaser,self.sampleNumberTotal), dtype=N.uint8)
		if self.laserColor != "2p":
			line = self.laserUnit.settings.lineNames[self.laserColor]
			#self.laserTrigger[line,:]=N.append(N.append(N.zeros(self.sampleNumberWait),N.append(N.ones(N.floor(self.sampleNumberScan/2.0)),N.zeros(N.ceil(self.sampleNumberScan/2.0)))),N.zeros(self.sampleNumberMoveBack+self.sampleNumberWaitRestart))
			self.laserTrigger[line,:]=N.append(N.append(N.zeros(self.sampleNumberWait),N.ones(self.sampleNumberScan)),N.zeros(self.sampleNumberMoveBack+self.sampleNumberWaitRestart))
			
		#combine data
		self.anaOutData=N.array([self.waveGalvoPositionerVolt,self.camtriggerVolt])
		self.digOutData=self.laserTrigger
		
		self.digOut.setData(self.digOutData,autostart=False)
		self.anaOut.setData(self.anaOutData,autostart=False)		
			
	def startScan(self):
		"""This method could replace aquireFrame methode in camerManager to use camera with erxternal trigger
		"""
		
		self.digOut.stop()
		self.anaOut.stop()		
		self.digOut.start()
		self.anaOut.start()
		
	def runMicroscope(self):
		"""This method runs the microscope
		"""
		
		#start list of aquisation times
		self.frameTime=[]
				
		#generate threads
		self.imageThread = Th.Thread(target = self.imageSection, name = 'Send data an wait for image')
		self.changeHoloThread = Th.Thread(target = self.changeHolo, name = 'Change holo if necessary')
		self.changeYPosThread = Th.Thread(target = self.changeYPos, name = 'Change y-position if necessary')
		self.storeDataThread = Th.Thread(target = self.storeDataInRAM, name = 'stores image Data')
		
		#generate events
		self.synchEvents = {
		'imageAquired' : Th.Event(),
		'holoChanged' : Th.Event(),
		'yPosChanged' : Th.Event(),
		'dataStored' : Th.Event(),
		'aquireStack' : Th.Event(),
		'lastDataNotWritten' : Th.Event()}
		
		# set all events to the correct initial state
		self.synchEvents['imageAquired'].set() 	#set by:imageSection	->awaited by:changeHolo		->cleared by:changeHolo
												#						->awaited by:changeYPos		->cleared by:changeYPos
												#						->awaited by:storeDataInRAM	->cleared by:storeDataInRAM
												
		self.synchEvents['holoChanged'].clear() #set by:changeHolo		->awaited by:imageSection	->cleared by:imageSection
		self.synchEvents['yPosChanged'].clear() #set by:changeYPos		->awaited by:imageSection	->cleared by:imageSection
		self.synchEvents['dataStored'].clear()	#set by:storeDataInRAM	->awaited by:imageSection	->cleared by:imageSection
		
		self.synchEvents['aquireStack'].set() 		# set once			->awaited by	changeHolo,changeYPos 	-> cleared once
		self.synchEvents['lastDataNotWritten'].set()# set once			->awaited by	storeDataInRAM			-> cleared once
		
		#start threads
		self.imageThread.start()
		self.changeHoloThread.start()
		self.changeYPosThread.start()
		self.storeDataThread.start()	
		
	def imageSection(self):
		# sets the Output data and waits for the cam to aquire the image of a plane
		while self.synchEvents['aquireStack'].isSet():
			#wait till hologram and y-position are updated and image data is stored and clear corresponding events 
			self.synchEvents['holoChanged'].wait()
			self.synchEvents['yPosChanged'].wait()
			self.synchEvents['dataStored'].wait()
			self.synchEvents['holoChanged'].clear()
			self.synchEvents['yPosChanged'].clear()
			self.synchEvents['dataStored'].clear()
				
			#send data to devices 
			self.digOut.stop()
			self.anaOut.stop()
			self.digOut.start()
			self.anaOut.start()
		
			#wait till camera captured image
			self.cam.waitForAcquisition()
			
			#calculate indices for next hologram and y-pos
			self.updateIndices()
		
			#set imageAquiredEvent
			self.synchEvents['imageAquired'].set()
			
	def changeHolo(self):
		while self.synchEvents['aquireStack'].isSet():
			#wait till image acquired
			self.synchEvents['imageAquired'].wait()
			#change holo if necessary
			if self.indexHolos != self.indexHolosOld:
				self.gui.slmWindow.displayArray(self.holos[self.indexHolos])
				self.laserUnit.setAOTFModulation(self.laserPower[self.indexHolos])
				T.sleep(0.02)
			#set holoChangedEvent
			self.synchEvents['holoChanged'].set()
			#unset imageAquiredEvent
			self.synchEvents['imageAquired'].clear()
		
	def storeDataInRAM(self):			
		while self.synchEvents['lastDataNotWritten'].isSet():
			#wait till image aquired
			self.synchEvents['imageAquired'].wait()
			#store Data if this is not the first call of this method
			if not self.indexHolosOld == -1:
				self.imageData[self.indexHolosOld,self.indexYPosOld,:,:]=self.cam.getData()
				self.frameTime.append(T.clock())
			if not self.synchEvents['aquireStack'].isSet():
				self.synchEvents['lastDataNotWritten'].clear()
			#set dataStoredEvent
			self.synchEvents['dataStored'].set()
			#unset imageAquiredEvent
			self.synchEvents['imageAquired'].clear()	

	def changeYPos(self):
		while self.synchEvents['aquireStack'].isSet():
			#wait till image aquired
			self.synchEvents['imageAquired'].wait()
			#change y-position if necessary
			if self.indexYPos != self.indexYPosOld:
				if self.indexYPos == 0: 
					self.piezoPositioner.moveAbs([self.yRegion[0]*10**-6])
					T.sleep(0.010)
				else:
					self.piezoPositioner.moveRel([self.yRegion[2]*10**-6])
					T.sleep(0.0001)
			#set yPosChangedEvent
			self.synchEvents['yPosChanged'].set()
			#unset imageAquiredEvent
			self.synchEvents['imageAquired'].clear()	
	
	def updateIndices(self):
		self.indexYPosOld=self.indexYPos
		self.indexHolosOld=self.indexHolos
		if self.mode==1:
			if self.indexYPos<self.numberYPos-1:
				self.indexYPos=self.indexYPos+1
			else:
				if self.indexHolos<self.numberHolos-1:
					self.indexHolos=self.indexHolos+1
					self.indexYPos=0
				else:
					self.synchEvents['aquireStack'].clear()
					self.synchEvents['imageAquired'].set()
					self.stopMicroscope()
		elif self.mode==2:
			if self.indexHolos<self.numberHolos-1:
				self.indexHolos=self.indexHolos+1
			else:
				if self.indexYPos<self.numberYPos-1:
					self.indexYPos=self.indexYPos+1
					self.indexHolos=0
				else:
					self.synchEvents['aquireStack'].clear()
					self.synchEvents['imageAquired'].set()
					self.stopMicroscope()
	
	def stopMicroscope(self):
		self.synchEvents['dataStored'].wait()
		if self.startedImageStackConfocal == True:
			self.stopImageStackConfocal()
		del self.imageThread
		del self.changeHoloThread
		del self.changeYPosThread
		del self.storeDataThread
			
	def writeImageDataToDiscConfocal(self):
		for i in range(0,self.numberHolos):
			for j in range(0,self.numberYPos):
				tiffName=self.folder + "/" + self.filename + "_h" + format(i, "02d")  + "_y" + format(j, "03d") 		
				M.Utilities.store(self.imageData[i,j,:,:], tiffName, "TIFF", force = True)
	
		#write file with image information
		measurementInformation = \
		self.folder + '/' + self.filename + "\n" + \
		"\n" + \
		"Mode:" + "\t" + "Confocal" + "\n" + \
		"Exposure time:" + "\t" + format(self.expTimeActual) + "\n" + \
		"Slit width:" + "\t" + format(self.slitWidth) + "\n" + \
		"y Position:" + "\n" + \
		"\t" + "Start:" + "\t" + format(self.yRegion[0]) + "\n" + \
		"\t" + "End:" + "\t" + format(self.yRegion[1]) + "\n" + \
		"\t" + "Step:" + "\t" + format(self.yRegion[2]) + "\n" + \
		"Laser power:" + "\t" + format(self.laserPower) 
	
		M.Utilities.outputAssistant(measurementInformation, "measurementInformation", 0,1,0,\
		folder=self.folder,fileType='txt',time=False,gui=None)
		
		frameTimeStr=""
		for i in range(0, len(self.frameTime)):
			frameTimeStr=frameTimeStr	+ "\n" + format(self.frameTime[i]-self.frameTime[0], "12f") 
		M.Utilities.outputAssistant(frameTimeStr, "frameRateImformation", 0,1,0,folder=self.folder,fileType='txt',time=False,gui=None)
		
	def _startBasic(self, expTime, laserColor):
		""" sets some values needed for all modes (call before _startBasicConfocal or _startBasicNonConfocal)

		@param expTime: [s]
		@type expTime: float
		@param laserColor: chose 'blue', 'red' or 'green'
		@type laserColor: string
		"""		
		self.expTimeSpecified=expTime
		self.laserColor=laserColor
		
		#generate output task
		self.sampleRateSpecified=10000 #period equal to minimum camera readout time #self.galvoPositioner.sampleRate
		self.sampleNumberMax=3*self.sampleRateSpecified  #maximum Length of Sample assumed as 3s (slowest scan=2.048s)
		channels = [self.galvoPositioner.settings.channels[0],self.cam.settings.channels[0]]
		channelRanges = N.array([[-10,10],[-10,10]])
		
		self.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOut", 1, channels,channelRanges, \
			self.sampleRateSpecified,self.sampleNumberMax,False, scopeWindow = None)
		
		device=self.laserUnit.settings.device
		port=self.laserUnit.settings.port
		lines=self.laserUnit.settings.lines
		self.digOut = NIDAQmx.NIDAQmxDigitalOutputTask("digOut", device, port, lines)
		self.digOut.setTiming(self.sampleRateSpecified, self.sampleNumberMax, False, clock='/Dev1/ao/SampleClock')
		
		self.sampleRateActual=self.anaOut.getSampleRate()	
		
		#set exposure time		
		self.cam.getExposureTime()
		self.oldExpTime=self.cam.expTime
		self.cam.setExposureTime(self.expTimeSpecified)
		self.cam.getExposureTime()
		self.expTimeActual=self.cam.expTime
		
	def _startBasicConfocal(self, slitWidth, galvoOff):
		""" sets some values needed for all confocal modes (call after _startBasic)

		@param slitWidth: width of confocal slit [m] (object plane)
		@type slitWidth: float
		"""		

			
		self.slitWidth=N.round(slitWidth/self.cam.magnification[0])*self.cam.magnification[0]
		self.slitSpeedSpecified=self.slitWidth/self.expTimeSpecified
		self.galvoOff=galvoOff
		
		#check values
		if self.slitSpeedSpecified*self.magnification < 0.0065:
			#warning("Speed of confocal slit to low! Increase slitWidth or decrease expTime")
			#delete NIDAQ tasks
			if self.digOut:
				self.digOut.stop()
				del self.digOut #.clear()
			if self.anaOut:
				self.anaOut.stop()
				del self.anaOut #.clear()
			raise Exception("Speed of confocal slit to low! Increase slitWidth or decrease expTime")
			
		if self.slitSpeedSpecified*self.magnification > 0.667:
			#warning("Speed of confocal slit to high! Increase expTime or decrease slitWidth")
			#delete NIDAQ tasks
			if self.digOut:
				self.digOut.stop()
				del self.digOut #.clear()
			if self.anaOut:
				self.anaOut.stop()
				del self.anaOut #.clear()
			raise Exception("Speed of confocal slit to high! Increase expTime or decrease slitWidth")
		
		#turn off devices
		self.galvoPositioner.close()
		self.cameraManager.setState('off')
		
		
		#switch to lightsheet mode
		self.slitSpeedSpecified=self.slitWidth/self.expTimeActual
		self.cam.setSensorMode('PROGRESSIVE')
		self.cam.setLightsheetSpeed(self.slitSpeedSpecified*self.cam.pixelSize/self.cam.magnification[0])
		self.cam.getLightsheetSpeed()
		self.cam.setReadoutDirection('FORWARD')
		self.slitSpeedActual=self.cam.lightsheetSpeed*self.cam.magnification[0]/self.cam.pixelSize
		
		#calculate output Data
		self.calcOutputDataConfocal()

		#switch to external triggering !has do be done after self.calcOutputDataConfocal()!
		self.cam.setTrigger('EXTERNAL')
		
	def _startBasicImageStack(self, laserPower, mode, yRegion, holos, filename, folder, storeData):
		""" sets some values needed for stack Imaging (call after _startBasicConfocal or _startBasicNonConfocal)

		@param yRegion: hight of stack and step size [start position, stop position, setp size] [um] (max range: 0-320)
		@type yRegion: float array (size 3)
		@param holo: holograms
		@type holo: list of N.arrays
		@param mode: the mode how the sample is scanned, following are avialable:
			1 -> 	whole sample is scanned by one hologram, then by the next
			2 -> 	every plane scanned by all holograms before changing plane 
		@type mode: integer
		@param laserPower: AOTF Voltage to control laserpower [V] (range: 0-8)
		@type laserPower: float
		@param filename: name of recorded imagestack
		@type filename: string
		@param folder: folder to store imagestack data
		@type folder: string
		@param storeData: set  True to store imaged stack
		@type storeData: bolean
		"""	
		
		self.filename=filename
		self.folder = folder
		if not os.path.isdir(folder):
			os.mkdir(folder)
		self.storeData = storeData
		
		#store input values
		self.laserPower=N.zeros(len(laserPower))
		for i in range(0,len(laserPower)):
			if laserPower[i]>8:
				self.laserPower[i]=8
			elif laserPower[i]<0:
				self.laserPower[i]=0
			else:
				self.laserPower[i]=laserPower[i]

		self.mode=mode
		self.yRegion=yRegion
		self.holos=holos
		
		#generate stack indices 
		self.indexHolos=0
		self.indexHolosOld=-1
		self.numberHolos=len(self.holos)
		self.indexYPos=0
		self.indexYPosOld=-1
		self.numberYPos=int(N.floor((self.yRegion[1]-self.yRegion[0])/self.yRegion[2]+1))
			
		#generate image stacks to store data
		self.cam.getDataSize()
		self.imageData=N.ndarray((self.numberHolos,self.numberYPos,self.cam.dataSize[0],self.cam.dataSize[1]),dtype=N.uint16)
		
		#start piezoPositioner
		self.piezoPositioner.open()
		
		#info: Measurement started
		info("Measurement started")
	
class MiserbMicroscopeFast:

	def __init__(self, gui, piezoPositioner, cameraManager, galvoPositioner, laserUnit, cam, settings):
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
				
		#definitions
		self.objective=40.0*0.63
					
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
		'imageStackSerial' : Th.Event()}
		
		self.meshStartedEvents['imagePlane'].clear()
		self.meshStartedEvents['imageStack'].clear()
		self.meshStartedEvents['imageStackstoreDataToRAM'].clear()
		self.meshStartedEvents['imageStackstoreDataToHD'].clear()
		self.meshStartedEvents['imageStackSerial'].clear()
		
		#Threads
		self.storeStackDataToRAMThread = Th.Thread(target = self.storeStackDataToRAM, name = 'Store stack data to RAM')
		self.storeStackDataToRAMThread.start()
		self.storeStackDataToHDThread = Th.Thread(target = self.storeStackDataToHD, name = 'Store stack data to HD')
		self.storeStackDataToHDThread.start()
		self.controlImageStackSerialThread = Th.Thread(target = self.controlImageStackSerial, name = 'control imageStackSerial')
		self.controlImageStackSerialThread.start()
		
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
				
	def startImagePlane(self, slitWidth=0.00001, expTime=0.0083333, laserColor='blue',galvoOff=0):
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
		self.slitWidth=N.round(slitWidth/self.cam.magnification[0])*self.cam.magnification[0]
		self.laserColor=laserColor
		self.galvoOff=galvoOff
		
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
	
	def startImageStack(self, holo, slitWidth=10.0*10**-6, expTime=1.0*0.0083333, yRegion=[0.0,50.0,10.0], laserPower=8.0, laserColor='blue', folder="G:\\Tobias\\Messungen\\newMeasurement", storeData=True, showImage=False, galvoOff=0):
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
		
		#store input values 
		self.holo=holo
		self.expTimeSpecified=expTime
		self.slitWidth=N.round(slitWidth/self.cam.magnification[0])*self.cam.magnification[0]
		self.yRegion=list(yRegion)
		self.laserPower=laserPower
		self.laserColor=laserColor
		self.stackFolder=folder
		self.storeData=storeData
		self.showImage=showImage
		self.galvoOff=galvoOff
		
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
	
	def startImageStackSerial(self, holoList, slitWidthList=[10.0*10**-6,], expTimeList=[1.0*0.0083333], yRegionList=[[0.0,50.0,10.0]], laserPowerList=[8.0], laserColorList=['blue'], folderList=['mesh1'], mainFolder="G:\\Tobias\\temp\\newMeasurement", galvoOff=0):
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
		self.galvoOffSerial=galvoOff
		
		#set number of stacks and stack start index
		self.numberStacks=len(self.holoList)
		self.indexStacks=0
		
		self.meshStartedEvents['imageStackSerial'].set()	
		
	def calcOutputData(self, stack):
		""" Calculates the output data for plane measurement
		@param stack: if True data is calculated for imageStack; if False data is calculated for imagePlane
		@type stack: boolean		
		"""
		
		#calculate scan range (for explanation see diagram labbook Tobias Meinert 13/09/25) 
		self.cam.getDataSize()
		self.chipSizeImagePlane=self.cam.dataSize[0]*self.cam.magnification[0]
		self.scanAreaExtention=self.expTimeActual*self.slitSpeedActual/2.0-self.cam.magnification[0]/2.0
		self.scanArea=self.chipSizeImagePlane+2*self.scanAreaExtention
		self.lowerBound=-self.scanArea/2.0
		self.upperBound=self.scanArea/2.0
		
		#calculate time segments and number of samples per time segment (for explanation see diagram labbook Tobias Meinert 13/09/25)  
		self.cam.getLightsheetSpeed(mode='DCAM_IDPROP_INTERNAL_LINEINTERVAL')
		self.timeResetCamTrig=0.5*self.cam.lightsheetLineinterval
		self.timeWait=9.5*self.cam.lightsheetLineinterval
		self.timeScan=float((self.cam.dataSize[0]-1))*self.cam.lightsheetLineinterval+self.expTimeActual
		self.timeMoveBack=1.0*self.cam.lightsheetLineinterval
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
		if stack == True:
			self.piezoTrigger[0,:]=N.append(N.zeros(self.sampleNumberResetCamTrig+self.sampleNumberWait+self.sampleNumberScan),N.ones(self.sampleNumberMoveBack+self.sampleNumberWaitRestart))
		
		#combine analog data
		self.anaOutData=N.array([self.waveGalvoPositionerVolt,self.camtriggerVolt])
		
		#combine digital data
		self.digOutData=N.zeros((self.laserUnit.settings.numberOfLaser+1,self.sampleNumberTotal), dtype=N.uint8)
		self.digOutData[0:self.laserUnit.settings.numberOfLaser,:]=self.laserTrigger
		self.digOutData[self.laserUnit.settings.numberOfLaser,:]=self.piezoTrigger
				
		#send data to task (don't start the task)
		self.digOut.setData(self.digOutData,autostart=False)
		self.anaOut.setData(self.anaOutData,autostart=False)
			
	def startBasic(self, stack):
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
		if stack==False | (stack==True & self.showImage==True):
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
		self.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOutImagePlane", 1, channels,channelRanges, \
			1.05*self.sampleRateSpecified,self.sampleNumberMax, False, scopeWindow = None, clock='/Dev1/Ctr1InternalOutput')	
						
		#generate digital output task for laser modulation 
		device=self.laserUnit.settings.device
		port=self.laserUnit.settings.port
		lines=list(self.laserUnit.settings.lines)
		lines.append(self.piezoPositioner.settings.linesClock[0])
		self.digOut = NIDAQmx.NIDAQmxDigitalOutputTask("digOutImagePlane", device, port, lines)
		#self.digOut.setTiming(self.sampleRateSpecified, self.sampleNumberMax, False, clock='/Dev1/ao/SampleClock')
		self.digOut.setTiming(1.05*self.sampleRateSpecified, self.sampleNumberMax, False, clock='/Dev1/Ctr1InternalOutput')
		
		#set exposure time		
		self.cam.setExposureTime(self.expTimeSpecified)
		self.cam.getExposureTime()
		self.expTimeActual=self.cam.expTime
		
		#switch to lightsheet mode
		self.slitSpeedSpecified=self.slitWidth/self.expTimeActual
		self.cameraManager.camera.setSensorMode('PROGRESSIVE')
		self.cameraManager.camera.setLightsheetSpeed(self.slitSpeedSpecified*self.cam.pixelSize/self.cam.magnification[0])
		self.cameraManager.camera.getLightsheetSpeed()
		self.cameraManager.camera.setReadoutDirection('FORWARD')
		self.slitSpeedActual=self.cameraManager.camera.lightsheetSpeed*self.cam.magnification[0]/self.cam.pixelSize
		
		#switch camera to external triggering 
		self.cameraManager.camera.setTrigger('EXTERNAL')
		
		#calculate output Data
		self.calcOutputData(stack)		
				
		#generate clk to trigger outputtasks
		self.clkSignal=NIDAQmx.NIDAQmxFrequenceGeneration('clkSignal', self.sampleRateSpecified, 0.5, N.int(self.sampleNumberTotal))		
		self.clkSignal.triggerToDigitalInput(1, self.settings.pfiNidaqTrig)		
		
		#set camera output trigger    
		self.cam.setOutputTrigger('READOUTEND', polarity='POSITIVE', delay=2*self.timeMoveBack-1.0*self.cam.settings.readOutTimeLine, period=self.timeResetCamTrig+self.timeWait, kind='PROGRAMABLE', preHsyncCount=0)
		
	def startBasickStack(self):
		
		#correct input values
		if self.laserPower>8:
			self.laserPower=8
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
		self.imageData=N.ndarray((self.numberPlanes,self.cam.dataSize[0],self.cam.dataSize[1]),dtype=N.uint16)
		
		#generate list to store framerate information
		self.frameTime=[]
		
		#setlaser power
		self.laserUnit.setAOTFModulation(self.laserPower)
		
		#set hologram
		self.gui.slmWindow.displayArray(self.holo)
		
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
			
			if self.storeData==True:
				self._storeStackDataToHD()
			
			self.stopImageStack()
	
	def _storeStackDataToHD(self):
		
		self.imageDataFolder=self.stackFolder + '\\imageData'
		if not os.path.isdir(self.imageDataFolder):
			os.mkdir(self.imageDataFolder)
		self.evaluationDataFolder=self.stackFolder + '\\evaluationData'
		if not os.path.isdir(self.evaluationDataFolder):
			os.mkdir(self.evaluationDataFolder)
		self.resultsFolder=self.stackFolder + '\\results'
		if not os.path.isdir(self.resultsFolder):
			os.mkdir(self.resultsFolder)
		
		for i in range(0,self.numberPlanes):
			tiffName=self.imageDataFolder + "/" + "layer" + format(i, "03d") 		
			M.Utilities.store(self.imageData[i,:,:], tiffName, "TIFF", force = True)
	
		#write file with image information
		measurementInformation = ""
		measurementInformation = \
		self.stackFolder + "\n" + \
		"\n" + \
		"Exposure time:" + "\t" + format(self.expTimeActual) + "\n" + \
		"Slit width:" + "\t" + format(self.slitWidth) + "\n" + \
		"y Position:" + "\n" + \
		"\t" + "Start:" + "\t" + format(self.yRegion[0]) + "\n" + \
		"\t" + "End:" + "\t" + format(self.yRegion[1]) + "\n" + \
		"\t" + "Step:" + "\t" + format(self.yRegion[2]) + "\n" + \
		"Laser power:" + "\t" + format(self.laserPower) 
	
		M.Utilities.outputAssistant(measurementInformation, "measurementInformation", 0,1,0,\
		folder=self.resultsFolder,fileType='txt',time=False,gui=None)
	
	def controlImageStackSerial(self):
		while self.microscopStatus['standby'].isSet():
			self.meshStartedEvents['imageStackSerial'].wait()
			folder=self.mainFolder + '\\' + self.folderList[self.indexStacks]
			self.startImageStack(holo=self.holoList[self.indexStacks], slitWidth=self.slitWidthList[self.indexStacks], expTime=self.expTimeList[self.indexStacks], yRegion=self.yRegionList[self.indexStacks], laserPower=self.laserPowerList[self.indexStacks], laserColor=self.laserColorList[self.indexStacks], folder=folder, storeData=True, showImage=False, galvoOff=self.galvoOffSerial)
			self.microscopStatus['ready'].clear()
			self.microscopStatus['ready'].wait()
			self.indexStacks=self.indexStacks+1
			if self.indexStacks==self.numberStacks:
				self.meshStartedEvents['imageStackSerial'].clear()
						
class AllignBeam:

	def __init__(self,cam,hologram,cameraManager,gui):
		self.cam=cam
		self.cameraManager=cameraManager
		self.H=hologram
		self.gui=gui
		self.cam.getDataSize()
		self.dimZ=self.cam.dataSize[1]
		self.dimX=self.cam.dataSize[0]
		self.reducedFOV=400
	
	def setHoloValues(self,p,rin,rout,rlp,px,py,center):
		self.p=p
		self.rin=rin
		self.rout=rout
		self.rlp=rlp
		self.px=px
		self.py=py
		self.center=center
		
		
	def showPlotAll(self):
		self.showXStdPlotXMaxPos()
		self.showYStdPlotYMaxPos()
		
	
	def showXStdPlotXMaxPos(self):
		self.calcXPlaneRms()
		print "Rms of z dependent maximum positions in xz-Plane is: " + format(self.xzPlaneRms, "04f") 
		plt.figure(1)
		plt.plot(self.maxIndexXZPlane)
		plt.ylabel("maxpos x")
		
	def showYStdPlotYMaxPos(self):
		self.calcYPlaneRms()
		print "Rms of z dependent maximum positions in yz-Plane is: " + format(self.yzPlaneRms, "04f")
		plt.figure(2)
		plt.plot(self.maxIndexYZPlane)
		plt.ylabel("maxpos y")
		plt.figure(3)
		plt.imshow(self.xProjection)
		plt.ylabel("xProjection")
		

	def calcXPlaneRms(self):
		self.loadHolo()
		img=self.cam.frame 
		self.maxIndexXZPlane=img.argmax(axis=0)[self.reducedFOV:self.dimZ-self.reducedFOV]
		#self.maxIndexXZPlane[426]=self.maxIndexXZPlane[425]  #dead pixel
		self.xzPlaneRms=self.maxIndexXZPlane.std()

	def calcYPlaneRms(self):
		self.shiftNum=80
		self.generateYShiftedHolos()
		self.get3DImageOfBeam()
		self.maxIndexYZPlane=self.xProjection.argmax(axis=0)[self.reducedFOV:self.dimZ-self.reducedFOV]
		self.yzPlaneRms=self.maxIndexYZPlane.std()	
		self.loadHolo()
	
	def generateYShiftedHolos(self): 
		self.yShiftedHolos=[]
		self.H.miserbAxicon(self.p,self.rin,self.rout,self.rlp,self.px,self.py,self.center)
		length=len(self.H.dataCorr[:,1])
		self.slmArray=self.H.dataCorr
		for i in range(int(-math.floor((self.shiftNum-1)/2)),int(math.ceil((self.shiftNum-1)/2))+1):
			if i<0:
				shiftetArray = N.concatenate((self.slmArray[abs(i):length,:],self.slmArray[0:abs(i),:]),axis=0)
			elif i==0:
				shiftetArray = self.slmArray
			elif i>0:
				shiftetArray = N.concatenate((self.slmArray[length-i:length,:],self.slmArray[0:length-i,:]),axis=0)
			
			self.yShiftedHolos.append(shiftetArray)
	
	def get3DImageOfBeam(self):
		self.cameraManager.setState('off')
		self.xProjection=N.zeros((self.shiftNum, self.dimZ-2*self.reducedFOV))
		for i in range(0,self.shiftNum-1):
			self.gui.slmWindow.displayArray(self.yShiftedHolos[i])
			if i==0:
				T.sleep(0.5)
			else:
				T.sleep(0.05)
			self.cam.acquireFrame()
			self.cam.waitForAcquisition()
			self.cam.getData()
			self.xProjection[i]=self.cam.frame.max(axis=0)[self.reducedFOV:self.dimZ-self.reducedFOV]
		self.cameraManager.setState('on')
	
	def loadHolo(self):
		self.H.miserbAxicon(self.p,self.rin,self.rout,self.rlp,self.px,self.py,self.center)
		self.H.show(self.gui.slmWindow)	
		T.sleep(0.1)
	
	def getXBeamPos(self):
		img=self.cam.frame 
		self.maxIndexXZPlane=img.argmax(axis=0)[self.reducedFOV:self.dimZ-self.reducedFOV]
		print "x beam position is: " + format(self.maxIndexXZPlane.mean()-self.dimX/2.0, "04f")	
		self.xBeamPos=self.maxIndexXZPlane.mean()-self.dimX/2.0-0.5
		
	def prooveDepthOfFiled(self,dof,beamShape,multiPhoton=1):
		"""
		dof: wanted depth of field [um]
		beamShape: 'gauss' or 'bessel'
		"""
		
		#z-profile 
		imag=self.cam.frame #getData()
		maxProjection=imag.max(axis=0)
		maxProjectionIndex=imag.argmax(axis=0)
		xindex=maxProjectionIndex[maxProjection.argmax(axis=0)]


		#wanted profile
		magnification=self.cam.magnification[1]
		maxvalue=imag[xindex,1000:1048].mean()
		x=N.linspace(-(1024-1)*magnification*10**6,1024*magnification*10**6,2048)
		shape_ideal_bessel=maxvalue*N.e**(-(x**2/(dof/1.6651)**2))
		shape_ideal_bessel_2p=maxvalue*(N.e**(-(x**2/(dof/1.6651)**2)))**2
		shape_ideal_gauss=maxvalue*(1/(1+(x)**2/(dof/2)**2))
		shape_ideal_gauss_2p=maxvalue*(1/(1+(x)**2/(dof/2)**2))**2

		P.figure(1)
		P.plot(x,maxvalue/2*N.ones(2048))
		P.plot(x,maxProjection)
		#P.plot(x,a[xindex,:])
		
		if beamShape=='gauss':
			if multiPhoton==1:
				P.plot(x,shape_ideal_gauss)
			elif multiPhoton==2:
				P.plot(x,shape_ideal_gauss_2p)
				
		if beamShape=='bessel':
			if multiPhoton==1:
				P.plot(x,shape_ideal_bessel)
			elif multiPhoton==2:
				P.plot(x,shape_ideal_bessel_2p)
				
		
		