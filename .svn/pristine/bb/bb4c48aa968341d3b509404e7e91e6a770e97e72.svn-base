
from MicroscopyPython.Displays.VTKWindows import VTK1dWindow
from MicroscopyPython.HardwareManagers import HardwareManager
from MicroscopyPython import Definitions, Settings
from MicroscopyPython.Cameras import SoliosMil
import MicroscopyPython as M
import numpy as N
from MicroscopyPython.Core import autoLog, info, warning, atExit
from time import sleep, clock
from MicroscopyPython import Settings, Utilities
from MicroscopyPython.DataStructures.HDF5ScopeLikeData import HDF5ScopeLikeData
from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython.wxGlade import ScopeControlWindow
'''
ToDo:
-So far it is not ensured that the buffer array of self.lineScanCam is empty before
the recording is started. This can lead to an integer multiple of the buffer size
(number of lines in a virtual frame) of lines to be added at the beginning of each *.h5 file
before the actual data starts. Hence scope-data is shifted with respect to spectrometer-data.

    

'''
    
class FastSpecManager(HardwareManager):
    def __init__(self, scopeManager, cameraManager):
            
        HardwareManager.__init__(self)
        
        self.scopeManager = scopeManager
        self.cameraManager = cameraManager
        #self.scopeManager = ScopeManager(device = 1, channels = (0, 1, 2, 3, 4, 5), \
        #                            definitions = Definitions.NIDAQ.PCI6133, sampleRate = 100000, \
        #                            numberOfSamples = 10000)
            

            
        # maximum number of virtual images stored in buffer array of frame grabber
        self.numberOfImages = 5
        self.lineLength = 1024
        self.linesPerImage = 50 
        self.linesPerBuffer =2500
        self.pixelData = N.zeros((self.lineLength, self.linesPerBuffer), dtype=N.int16)
        #self.lamdaRange = (C.c_double * self.numberOfPixels.value )()
        #self.pixelRange = [0:1024]

                
        # Data logging parameters
        self.isLogging = False 
        self.fileIndex = 0
        self.indexing = True  #meaning that your files are given increasing numbers by default, else files are overwritten without prompt!     
        self.names = 'MyDataSets'
        self.specFile = None
        self.time = 5
        self.setFilenames(self.names)
        
        
        # Trigger settings and Timing. The pulse length of the trigger should be short
        # in order to maximize the exposure time. The camera is set to "Trigger and 
        # Integration Time controlled by one Input". See camera datasheet for details.
        self.specFrequency = 1e3
        self.specPeriod = 1/self.specFrequency
        self.triggerPulseLength = 1e-6
        self.triggerDelay = self.specPeriod-self.triggerPulseLength
        self.triggerMode = 1
        self.integrationTime = self.specPeriod # this is not exactly true, see camera spec sheet
        self.linesToRecord = self.specFrequency*self.time
        self.linesRecorded = 0
        
        # A region of the camera managers frame can be recorded simultaneously 
        self.recVideo = False
        self.cameraRegion = None
        
        # only the last line of each image is plotted continuously 
        self.lastLine = N.array([[0]]).astype(N.float32)
        
        # The thread is put to sleep every round to save some resources.
        # The thread sleeps half as long as it usually takes to acquire an image
        self.sleepTime = float(self.specPeriod*self.linesPerImage / 2)
        
        self.todoOften = [ \
            'acquireNewData', \
            'displayData', \
            'streamToHD', \
            'restProcess']
        
        self.todoOnce = []
        
        self.todoItems = {
            'acquireNewData' : [self._getData, False], \
            'displayData' : [self._displayData, False], \
            'streamToHD' : [self._getAndStore, False],\
            'restProcess' : [lambda : sleep(self.sleepTime), False]}
        
    
            
    def open(self):
        #self.todoOnce.append(lambda : self.initCam())
        #self.todoOnce.append(lambda : self.lineScanCam.changeMode(2))
        #self.todoOnce.append(lambda : self.lineScanCam.open())
        #self.todoOnce.append(lambda : self.lineScanCam.setTimerTimes(self.triggerPulseLength, self.triggerDelay))
        #self.todoOnce.append(lambda : self.lineScanCam.acquireFrame())
        self.initCam()
        self.lineScanCam.changeMode(2)
        self.lineScanCam.open()
        self.lineScanCam.setTimerTimes(self.triggerPulseLength, self.triggerDelay)
        self.linesPerImage = self.specFrequency/10 #Ensuring 10 Hz display rate and safe grabing of every line
        self.lineScanCam.setYFrameSize(self.linesPerImage)
        self.lineScanCam.acquireFrame()
        
        
        
        self.switchOnTodoItems('acquireNewData', on=True)
        self.switchOnTodoItems('restProcess', on=True)
        self.start()
    
    def initCam(self):
        self.lineScanCam = SoliosMil.SoliosMilV9(Settings.Cameras.SoliosMil.e2vSm2LineScan)
        
    def setSampFreq(self, freq):
        if not self.isLogging:
            self.specFrequency = float(freq)
            self.linesPerImage = self.specFrequency/10 #Ensuring 10 Hz display rate and safe grabing of every line by changing the size of the virtual frames
            self.specPeriod = 1/self.specFrequency
            self.triggerDelay = self.specPeriod-self.triggerPulseLength
            self.integrationTime = self.specPeriod # this is not exactly true, see camera spec sheet
            self.linesToRecord = self.specFrequency*self.time
            self.lineScanCam.setTimerTimes(self.triggerPulseLength, self.triggerDelay)
            self.sleepTime = float(self.specPeriod*self.linesPerImage / 2)
            
            self.lineScanCam.setYFrameSize(self.linesPerImage)
            return True
        else:
            return False
    
    
    def setFilenames(self, names):
        if self.indexing:
            self.fileIndex += 1            
        if not self.isLogging:
            self.names = names
            indexStr = '%(ind)03d' %{"ind":self.fileIndex}
            self.scopeFileName = names + indexStr + '_qpd'
            self.specFileName = names + indexStr + '_spec'
            self.nameMovieData = names + indexStr + '_movie'
            return True
        else:
            return False
                   
            
        
              
    def startPlotWindow(self):
        self.plot = VTK1dWindow(n = 1, \
            xlabel = 'wavelength [pixel]', ylabels = ['counts'], pos = (0, 0) , \
            size = (800, 400), name = 'LineScanPlot')
        
        
        self.plot.setXRange([0, self.lineLength])
        self.getXData()
        #self.setScopeWindowXAxis()
        #self.plot.setYRange([0,2000])
        self.plot.setXValues(self.xData)
        self.plot.setYValues(self.lastLine)
        
        self.switchOnTodoItems('displayData', on=True)
        
    def _getData(self):
        """ Meant to be placed in todoOften. Do not call this explicitly!
        
        This method is just used when data is not saved. Otherwise use _getAndStore()!
        
        @Peter: make sure it gets always the last data set and no data is copied double!!!
        
        """
        if self.lineScanCam.checkAcquisitionReady():
            self.pixelData = self.lineScanCam.getData()
            self.lastLine = N.array([self.pixelData[self.linesPerImage-1]]).astype(N.float32)
            
    def _getAndStore(self):
        """ Meant to be placed in todoOften. Do not call this explicitly!
        
        Checks if there is new data available and appends self.pixelData to a previously 
        created HDF5 file. The pixel data is appended as a 1D-array in the same maner as
        in the old AvaSpec SpectrometerManager.
        
        @peter: think of a more accurate method to stop the process. Problem: endTime depends on
        startTime and startTime is not matched to the NIDAQ-Tasks starting time but to the creation
        of the file.        
        """
        
        if self.lineScanCam.checkAcquisitionReady():
            
            self.pixelData = self.lineScanCam.getData()
            self.croppedPixels = N.resize(self.pixelData, (self.lineLength, self.linesPerImage))
            self.croppedPixels = N.reshape(self.croppedPixels, (1,self.lineLength*self.linesPerImage)) #this is necessary because the image buffer size remains the same as in the DCF but it is not filled completely. The unfilled part is cut of.
            self.lastLine = N.array([self.pixelData[self.linesPerImage-1]]).astype(N.float32)  
            self.specFile.appendData(self.croppedPixels, index = 0) 
            self.linesRecorded+=self.linesPerImage      
        
        
        # The recording is supposed to stop when the given number of lines is recorded. But this only works
        # if no trigger is missed, which should usually be the case. Otherwise the recording is stopped by
        # the condition below.
        if (self.linesToRecord <= self.linesRecorded):
            self._syncStreamDone()
            self.isLogging = False

        # This is quite dirty. endTime is slightly runtime dependent, so an extra second is added to compensate.         
        if (self.endTime+1) <= M.getApp().getTime():
            self._syncStreamDone()
            self.isLogging = False
            
        
            
        
    def _displayData(self):
        """ Meant to be placed in todoOften. Do not call this explicitly!
        Plot the last line of the last acquired frame to a VTK window. The remaining lines
        are just to be recorded in a file.
        
        """
        #self.plot.setXRange([self.xData[self.pixel_Xmin],  self.xData[self.pixel_Xmax]])
        #self.plot.setXValues(self.xData)
        self.plot.setYValues(self.lastLine)
        self.plot.render()
        
    def getXData(self):
        """Rather a spaceholder so far...
        """
        
        self.xData = N.array(N.arange(0,1024,1)).astype(N.float32)

        
    def ScaleXAxis(self, lamda_Xmin = 200 , lamda_Xmax = 1100 ):
        '''This method calculates the pixelnumbers from the wanted wavelengths
        The pixel numbers are used in self.displayData to scale the X axis of the
        scope window
        
        
        @Peter: copied from SpectrometerManager, see if that works...
        
        
        '''
        self.pixel_Xmin = 0
        self.pixel_Xmax = 100
        
    def setScopeWindowXAxis(self):
        """Initializes the values of the x-axes of the scope window.
        
        This method generates self.xData. The first entry of xData corresponds to the first pixel of
        the spectrometer pixel array. The Array holds the corresponding wavelengths. Therefore each pixel and
        array-entry respectively can be assigned to a Lambda!
       
        
        @Peter: copied from SpectrometerManager, see if that works...
        
                
        """
        
        #self.xData = N.array(self.pixelRange)
        #self.plot.setXValues(self.xData)
        self.plot.setXRange([0, 100])
        #self.plot.setXRange([self.xData[0], self.xData[N.size(self.xData) - 1]])
        self.ScaleXAxis()
        self.plot.render()        
        

    def startSyncedStream(self):
        """Recording scope data and spectra simultaneously. 

        """
        
        self.setFilenames(self.names)     
        self.lineScanCam.setTimerSource('external')
        self.lineScanCam.setTimerTimes(self.triggerPulseLength, 1e-7)
        self.startStream(self.specFileName, forceOverwrite = not self.indexing)
        self.scopeManager.startStreamAddTrigger(self.scopeFileName, self.time, self.triggerPulseLength, self.triggerDelay, 0, channels='gui', round=False, forceOverwrite= not self.indexing, format='MicPyVoltage') #, postProcessing= lambda : self._syncStreamDone()
        if self.recVideo:
            self.cameraManager.startStream(self.cameraRegion, self.nameMovieData, skip=0, average=1, duration=self.time, totalNrOfImages=None, timeStep=0.0, streamAcquisitionTime='end', format='HDF5ImageStack', framesPerFile=1000000, postProcessing = lambda : None)

    def _syncStreamDone(self):
        
        
        self.lineScanCam.setTimerSource('continuous')
        self.lineScanCam.setTimerTimes(self.triggerPulseLength, self.triggerDelay)
  
        self.switchOnTodoItems(['streamToHD'], False)
        self.switchOnTodoItems(['acquireNewData'], True)
        
        if self.specFile:
            self.todoOnce.append(self.specFile.close)
        if self.controlWindow:
            pass           
        
        
    def startFreeRunStream(self):
        self.setFilenames(self.names)
        self.startStream(self.specFileName, forceOverwrite = not self.indexing)
        if self.recVideo:
            self.cameraManager.startStream(self.cameraRegion, self.nameMovieData, skip=0, average=1, duration=self.time, totalNrOfImages=None, timeStep=0.0, streamAcquisitionTime='end', format='HDF5ImageStack', framesPerFile=1000000, postProcessing = lambda : None)
            
        
    def startStream(self, filename, forceOverwrite = False):
        '''Streams acquired spectra to HD'''
        
        self.linesToRecord = self.specFrequency*self.time
        self.linesRecorded = 0
        
        self.isLogging = True
        
        if self.specFile:
            assert self.specFile.closed
        
        self.specFile = M.getApp().openCheckOverwrite( \
            filename + '.h5', mode = 'w', force = forceOverwrite, \
            returnClass = HDF5ScopeLikeData, nChannels = 1, dtype = self.pixelData.dtype)

        if not self.specFile:
            self.stopStream()
            
            return False
        
        self.startTime = M.getApp().getTime() # Careful! This time is not very accurate. It may be some ms earlier than the actual starting time.
        self.endTime = self.startTime + self.time
        self.specFile.setMetaData('x0', self.startTime, index = 0)
        self.specFile.setMetaData('integrationTime', self.integrationTime, index = 0)
        self.switchOnTodoItems(['acquireNewData'], False) #Data is now fetched by streamToHD to ensure integrity
        self.switchOnTodoItems(['streamToHD'], True)
        
        if self.controlWindow:
            pass
        
        return True
    
 

    
        
        
        
    
        
        
        
        
        
        
        
            
            
            
            