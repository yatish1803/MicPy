import    numpy as N
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt
import math
import time as T
import threading as Th
import    matplotlib.pyplot as P
import    sys, os
import wx
import Theory

import MicroscopyPython as M

from MicroscopyPython import Utilities, NIDAQmx    
from MicroscopyPython.Core import info, warning        

import MicroscopyPython.DataStructures.HDF5ImageStack as hdf5

from Theory import Physics as Ph
from MicroscopyPython.Displays.Direct2dWindow import numpyArrayToBitmap

class LineConfocalMicroscope:

    def __init__(self, cameraManager, beamScanner, cam):
        '''This class just scans the Beam syncronized with the camera           
        
        beamScanner:    analog Positioner of the scanmirror
        cameraManager:        controlls ToDo list of camera                    
        cam:                Camera
        '''
        
        self.beamScanner = beamScanner
        self.cameraManager = cameraManager
        self.cam=cam
                
        # fill itemList of cameraManager
        self.cameraManager.setState('off')
        if not self.cameraManager.todoItems.has_key('startScanPlane'):
            self.cameraManager.insertTodoItem('startScanPlane', 0,self.startScan)    
        self.cameraManager.setState('on')
        
        #init 
        self.exposureTime=0.002  #exposure time in s
        self.slitWidth=4     #slit width in pixel size
        
        self.beamOffsetX=0
        self.beamOffsetY=0
        self.fastScanAmplitude=0
        self.fastScanPeriodPerSlit=1
        self.fastScanFrequency=1/(self.exposureTime/self.fastScanPeriodPerSlit)
        
        self.analogOutputData=None
        
        self.micStateEvents = {
         'micInUse' : Th.Event()}
        
        self.micStateEvents['micInUse'].clear()
            
    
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
    
    def setFastScanAmplitude(self,amp):
        self.fastScanAmplitude=amp
        
    def setFastScanPeriodPerSlit(self,periodPerSlit):
   
        self.fastScanPeriodPerSlit=periodPerSlit
        self.fastScanFrequency=1/(self.exposureTime/self.fastScanPeriodPerSlit)
    
    def getFastScanAmplitude(self):
        return self.fastScanAmplitude
    
    def getFastScanPeriodPerSlit(self):
        return self.fastScanPeriodPerSlit
    
    def getFastScanFrequency(self):
        self.fastScanFrequency=1/(self.exposureTime/self.fastScanPeriodPerSlit)
        return self.fastScanFrequency
    
    def plotScanWave(self):
        if self.analogOutputData!=None:
            P.figure()
            P.plot(self.analogOutputData.T)
            P.draw()
    
    def getBeamOffset(self):
        (xPix,yPix)=N.unravel_index(self.cam.frame.argmax(), self.cam.frame.shape)
        self.beamOffsetX=-(xPix-self.cam.frame.shape[0]/2)*self.cam.magnification[0]
        self.beamOffsetY=-(yPix-self.cam.frame.shape[1]/2)*self.cam.magnification[1]
           
    def getxOffsetUm(self):
        return self.beamOffsetX*10**6
    
    def getyOffsetUm(self):
        return self.beamOffsetY*10**6
    
    def setAnalogOutputSignal(self):
        """ Calculates the output Data for plane imaging
          """
            
        #generate output task
        self.sampleRateSpecified=10000 #period equal to minimum camera readout time #self.galvoPositioner.sampleRate
        self.sampleNumberMax=3*self.sampleRateSpecified  #maximum Length of Sample assumed as 3s (slowest scan=2.048s)
        channels = [self.beamScanner.settings.channels[0],self.beamScanner.settings.channels[1],self.cam.settings.channels[0]]
        channelRanges = N.array([[-10,10],[-10,10],[-10,10]])
        
        self.analogOutput = NIDAQmx.NIDAQmxOutputTask("anaOut", 1, channels,channelRanges, \
              self.sampleRateSpecified,self.sampleNumberMax,False, scopeWindow = None)
        
        #device=self.laserUnit.settings.device
        #port=self.laserUnit.settings.port
        #lines=self.laserUnit.settings.lines
        #self.digitalOutput = NIDAQmx.NIDAQmxDigitalOutputTask("digOut", device, port, lines)
        #self.digitalOutput.setTiming(self.sampleRateSpecified, self.sampleNumberMax, False, clock='/Dev1/ao/SampleClock')
        
        self.sampleRateActual=self.analogOutput.getSampleRate()    
        
        self.calcAnalogOutputSignal()
        
        #self.digitalOutput.setData(self.digtalOutputData,autostart=False)
        self.analogOutput.setData(self.analogOutputData,autostart=False)    

    
    def calcAnalogOutputSignal(self):
        
        #calculate scan range (for explanation see diagram labbook Tobias Meinert 13/09/25) 
        self.scanAreaExtention=self.exposureTimeActual*self.slitSpeedActual/2.0-N.abs(self.cam.magnification[0])/2.0
        self.lowerBound=(self.cam.region[0]-self.cam.chipSize[0]/2)*self.cam.magnification[0]-self.scanAreaExtention
        self.upperBound=((self.cam.region[1]+1)-self.cam.chipSize[0]/2)*self.cam.magnification[0]+self.scanAreaExtention
        self.scanArea=self.upperBound-self.lowerBound
                        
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
        self.waveWaitMeterX=N.ones(self.sampleNumberWait)*self.lowerBound
        
        stepSize=(self.scanArea)/(self.sampleNumberScan-1.0)
        self.waveScanMeterX=N.arange(self.lowerBound,self.upperBound+stepSize/2.0,stepSize)
        
        stepSize=(self.scanArea)/(self.sampleNumberMoveBack-1.0)
        self.waveMoveBackMeterX=N.arange(self.lowerBound,self.upperBound+stepSize/2.0,stepSize)[::-1]
        
        self.waveWaitRestartMeterX=N.ones(self.sampleNumberWaitRestart)*self.lowerBound
        
        self.waveGalvoPositionerMeterX=N.append(N.append(N.append(self.waveWaitMeterX,self.waveScanMeterX),self.waveMoveBackMeterX),self.waveWaitRestartMeterX)-self.beamOffsetX
        
        self.fastScanAmplitudeMeter=10*10**-6
                
        self.waveWaitMeterY=N.ones(self.sampleNumberWait)*self.fastScanAmplitudeMeter
        
        self.fastScanFrequencyActual=1/(self.exposureTimeActual/self.fastScanPeriodPerSlit)
        dt=1/self.sampleRateActual
        t=N.arange(0,self.timeScan,dt)
        self.waveScanMeterY=self.fastScanAmplitudeMeter*N.cos(t*2*N.pi*self.fastScanFrequencyActual)
        
        self.waveMoveBackMeterY=N.ones(self.sampleNumberMoveBack)*self.fastScanAmplitudeMeter
        
        self.waveWaitRestartMeterY=N.ones(self.sampleNumberWaitRestart)*self.fastScanAmplitudeMeter
        
        self.waveGalvoPositionerMeterY=N.append(N.append(N.append(self.waveWaitMeterY,self.waveScanMeterY),self.waveMoveBackMeterY),self.waveWaitRestartMeterY)-self.beamOffsetY
                
        self.waveGalvoPositionerMeter=N.array([self.waveGalvoPositionerMeterX,self.waveGalvoPositionerMeterY])
        
        #self.waveGalvoPositionerVolt=N.dot(self.beamScanner.coordinateToChannelMapping,self.waveGalvoPositionerMeter)
        
        self.waveGalvoPositionerVolt=self.waveGalvoPositionerMeter.copy()
        
        Theory.inplaceDot(self.beamScanner.coordinateToChannelMapping, \
            self.waveGalvoPositionerVolt, 1000)
        
        # set fast scan volage Amplitude
        fastScan=self.waveGalvoPositionerVolt[0,:].copy()
        fastScanMean=(fastScan.max()+fastScan.min())/2
        fastScan=fastScan-fastScanMean
        fastScan=fastScan/fastScan.max()
        fastScan=fastScan*self.fastScanAmplitude
        fastScan=fastScan+fastScanMean
        self.waveGalvoPositionerVolt[0,:]=fastScan
             
        if  (self.waveGalvoPositionerVolt[self.waveGalvoPositionerVolt<-10]).any():
            info('Microscope: Beam scanner voltage out of range! Set to -10V') 
            self.waveGalvoPositionerVolt[self.waveGalvoPositionerVolt<-10]=-10
        if  (self.waveGalvoPositionerVolt[self.waveGalvoPositionerVolt>10]).any():   
            info('Microscope: Beam scanner voltage out of range! Set to 10V')
            self.waveGalvoPositionerVolt[self.waveGalvoPositionerVolt>10]=10
        
        #generate camera trigger
        self.camTrigger=N.append(N.ones(self.sampleNumberWait+self.sampleNumberScan),N.zeros(self.sampleNumberMoveBack+self.sampleNumberWaitRestart))
        self.camtriggerVolt=self.camTrigger*self.cam.settings.triggerVoltage
        
        #generate laser trigger
        #self.laserTrigger=N.zeros((self.laserUnit.settings.numberOfLaser,self.sampleNumberTotal), dtype=N.uint8)
        #if self.wavelength in self.settings.wavelengthAOTF:
        #    line = self.laserUnit.settings.wavelength[self.wavelength]
        #    #self.laserTrigger[line,:]=N.append(N.append(N.zeros(self.sampleNumberWait),N.ones(self.sampleNumberScan)),N.zeros(self.sampleNumberMoveBack+self.sampleNumberWaitRestart))
        #    self.laserTrigger[line,:]=N.append(N.append(N.ones(self.sampleNumberWait+self.sampleNumberScan),N.zeros(self.sampleNumberMoveBack)),N.ones(self.sampleNumberWaitRestart))
            
        #combine data
        self.analogOutputData=N.vstack([self.waveGalvoPositionerVolt,self.camtriggerVolt])
        #self.digtalOutputData=self.laserTrigger
        
    def prepareCamera(self):
        
        #set exposure time        
        self.exposureTimeOld=self.cam.getExposureTime()
        self.cam.setExposureTime(self.exposureTime)
        self.exposureTimeActual=self.cam.getExposureTime()
        #set camera to light-sheet mode
        self.slitSpeed=self.slitWidth*self.cam.magnification[0]/self.exposureTimeActual
        self.cam.setSensorMode('PROGRESSIVE')
        self.cam.setLightsheetSpeed(self.slitSpeed*self.cam.pixelSize/N.abs(self.cam.magnification[0]))
        self.cam.getLightsheetSpeed()
        self.cam.setReadoutDirection('FORWARD')
        self.slitSpeedActual=self.cam.lightsheetSpeed*N.abs(self.cam.magnification[0])/self.cam.pixelSize
                
    def startScan(self):
        self.analogOutput.stop()
        #self.digitalOutput.stop()
        self.analogOutput.start()
        #self.digitalOutput.start()
        
    def start(self):
        
        if self.micStateEvents['micInUse'].isSet(): 
            info('Microscope: Not able to start! Microscope in use!')
        else:
            self.micStateEvents['micInUse'].set()
            info('Microscope: Plane imaging started!')
            self.cameraManager.setState('off')
            self.beamScanner.close()
            self.prepareCamera()
            self.setAnalogOutputSignal()
            #switch to external triggering !hast do be done after self.setAnalogOutputSignal()!
            self.cam.setTrigger('EXTERNAL')
            self.cameraManager.switchOnTodoItems(['startScanPlane'],True)
            self.cameraManager.switchOnTodoItems(['startAcquisition'],False)    
            self.cameraManager.setState('on')
            
    def stop(self):
        
        if self.micStateEvents['micInUse'].isSet(): 
            info('Microscope: Plane imaging stopped!')
            self.micStateEvents['micInUse'].clear()
            self.cameraManager.setState('off')
            #if self.digitalOutput:
            #    self.digitalOutput.stop()
            #    del self.digitalOutput #.clear()
            if self.analogOutput:
                self.analogOutput.stop()
                del self.analogOutput #.clear()
            self.cam.setTrigger(self.cam.settings.defaultTrigger)
            self.cam.setSensorMode('AREA')
            self.cameraManager.switchOnTodoItems(['startScanPlane'],False)
            self.cameraManager.switchOnTodoItems(['startAcquisition'],True)    
            self.cameraManager.setState('on')
            self.cameraManager.setExpTime(self.exposureTimeOld,waitForSuccess = False)
            self.beamScanner.close()
            self.beamScanner.open()
        else:
            info('Microscope: Not able to stop plane imaging! Plane Imaging is not running!')
        