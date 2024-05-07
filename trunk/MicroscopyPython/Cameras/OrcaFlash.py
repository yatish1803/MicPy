import numpy as N
import ctypes as C
import threading
from time import sleep, clock

from MicroscopyPython import Definitions
from MicroscopyPython.Cameras import Camera
from MicroscopyPython.Core import info, warning
from collections import deque

class OrcaFlash(Camera):
    """Class that represents an Orca Flash camera
    
    """
    
    def __init__(self, settings,expTime=10e-3,region = (0, 2047, 0, 2047),binning=(1,1), flipped = (False, False), objective='40x'):
        """Constructor.
        
        @param settings: Settings class in L{Settings}"""
        
        Camera.__init__(self)
        
        self.definitions = Definitions.Cameras.OrcaFlash
        self.settings=settings
                
        self.expTime = expTime
        self.binning = N.asarray(binning)
        self.region = N.asarray(region)
        #AOI can only be set to specific values which are defined in self.regionCam
        self.regionCam=N.asarray((0, 2047, 0, 2047))
        self.chipSize=N.asarray((2048, 2048))
        self.cameraRegion = self.region.copy()
        self.flipped = flipped
        self.objective = objective
        
        self.magnification=self.settings.defaultMagnification[self.objective]
        self.MagnificationObjective=self.settings.MagnificationObjective[self.objective]
        self.pixelSize=self.settings.pixelSize
        
        self.acqStarted = False
        self.opened = False
        
        #camera specific parameters, to be read after open()
        self.triggerSource      		= None
        self.triggerMode        		= None
        self.triggerActive      		= None
        self.gloabalExposure    		= None
        self.triggerPolarity    		= None
        self.triggerConnector   		= None
        self.triggerTimes       		= None
        self.triggerDelay       		= None
        self.outputTriggerSource		= None
        self.outputTriggerPolarity		= None
        self.outputTriggerDelay			= None
        self.outputTriggerPeriod		= None
        self.outputTriggerKind			= None
        self.outputTriggerPreHsyncCount	= None
        self.bitDepth           		= None
        self.maxValue           		= 2**16
        self.bitsType           		= None
        self.dataType           		= None
        self.dataSize           		= [None, None]
        self.bitsSize           		= [None, None]
        self.captureMode        		= None
        self.sequentialMode             = None
        self.sensorMode         		= None
        self.readoutDirection   		= None
        self.fastReadout        		= None
        self.defectCorrection   		= None
        self.lightsheetSpeed    		= None
        self.lightsheetLineinterval     = None 
        self.lightsheetFrameinterval    = None
        self.lightsheetFramerate        = None
        self.correctionMode				= None
        self.readoutTime				= None
        self.frameBytes					= None
        
        #some parameters for seriesAcquisition
        self.maxSeriesSize =  20E9;	#20GB
        self.numBuffers = 0
        self.currentBuffer = 0
        self.seriesAcquisitionTimes = []
        self.frameBuffer = []
         
        #load .dll
        try:
            self.dll = C.windll.LoadLibrary(self.settings.dllPath)
        except OSError:
            self.dll = None
            warning('Camera: dll could not be opened')
        
        #Initialzes the camera and checks the number of attached cameras 
        nCameraC = C.c_int(0)
        self.dll.dcam_init(None,C.byref(nCameraC))
        self.nCamera=nCameraC.value
    
    def __del__(self):
        if self.opened: 
            self.close()
            
    def _errCheck(self, returnValue):
        """Processes the return value of a called camera method. If 
        an error occurs, an Environment error is raised
        
        @param returnValue: Return value of a camera method.
        @type returnValue: BOOL""" 
        if returnValue == 1:
            return
        
        errorString = C.create_string_buffer(500)
        info(errorString.value)
        self.dll.dcam_getlasterror(self.camHandle,errorString,500)
        
        #info(returnValue)
        #self.test2 = self.dll.dcam_getlasterror(self.camHandle,errorString,500)
        #info(errorString.value)
        #print "%0.8x" % self.test2
        
        raise EnvironmentError, errorString.value
        
    def open(self):
        """opens the camera"""
        
        if self.opened:
            warning('OrcaFlash: Warning, ' + \
                'trying to open an open camera')
            return        
        
        """open the camera and set camera handle"""
        self.camHandle = C.c_int(0)
        self.dll.dcam_open(C.byref(self.camHandle),0,None)  
        
        self.setParams(self.expTime,self.region,self.binning,True)
        self.setTrigger(self.settings.defaultTrigger)
        self.setSensorMode('AREA')        
        self.setOutputTrigger(self.settings.defaultOutputTrigger)
        self.getParams()
        
        self.opened = True
                        
    def close(self):
        """ Close the camera"""
        
        if not self.opened:
            warning('OrcaFlash: Warning, ' + \
                'trying to close non-open camera')
            return
        
        if self.acqStarted:
            self.abortCurrentAcquisition()
            
        self.dll.dcam_close(self.camHandle)
        #self.dll.dcam_uninit(None,None)
               
        self.opened = False
    
    def startAcquisition(self):
        """ Start acquisition and allocate first buffer """
        
        if self.acqStarted == False:
            self.precapture()
            self.allocFrame()
            self._errCheck(self.dll.dcam_capture(self.camHandle))
            self.acqStarted = True
    
    def acquireFrame(self):
        """Initiates the image capturing process.
        
        camera must be in the 'busy' status. 
        dcam_firetrigger() sends the signal to start with the 
        acquisition of an image with the given exposure-time.
        It ensures that the image acquisition starts NOW."""
        
        Camera.acquireFrame(self)
        
        self._errCheck(self.dll.dcam_firetrigger(self.camHandle))
    
    def waitForAcquisition(self):
        """Wait for frame acquisition with timeout.
        
        This method will call self.checkAcquisitionReady() in an extra thread.
        """
        self.waitForAcquisitionThread = WaitForAcquisitionThread(self)
        self.waitForAcquisitionThread.start()
        self.acquisitionReadyEvent.wait()
        self.acquisitionReadyEvent.clear()
        
    def checkAcquisitionReady(self,timeout = 10000):
        """ Call dll.AT_WaitBuffer() with a given timeout.
        If frame was acquired, queue new buffer
        else abort acquisition.
        
        @param timeout: Timeout for AT_WaitBuffer in !!ms!!
        @type timeout:    int"""
        
        
        waitStatus = C.c_uint32(self.definitions.enumWaitEvents['DCAM_EVENT_FRAMEEND'])
        waitingTime = C.c_uint32(timeout)
        event = C.c_uint32(0)
        
        #self._errCheck(self.dll.dcam_wait(self.camHandle,C.byref(waitStatus), waitingTime, event ))
        self.acquisitionFailed = not self.dll.dcam_wait(self.camHandle,C.byref(waitStatus), waitingTime, event )
        
        #self._errCheck(not self.acquisitionFailed) 
                
        if not self.acquisitionFailed:
            #self._queueBuffer(self.buffer, self.imgsb)
            self.acquisitionReadyEvent.set()        
        else:
            if self.acqStarted:
                errorString = C.create_string_buffer(500)
                self.dll.dcam_getlasterror(self.camHandle,errorString,500)
                #self.abortCurrentAcquisition()
                info('Orca Flash info:' + errorString.value)
            self.acquisitionReadyEvent.set()    
    
    def _getData(self):
        """Gets the data from the latest acquired image and returns
        a copy of that frame."""
                
        source = C.c_voidp()
        sourceRow = C.c_long(0)
        self.getDataSize()
        frameAll = N.empty(self.dataSize, dtype = N.uint16)
        
        # get address of last frame (index -1):
        self._errCheck(self.dll.dcam_lockdata(self.camHandle, \
            C.byref(source), C.byref(sourceRow), -1))
        
        C.memmove(frameAll.__array_interface__['data'][0], \
            source.value, N.array(frameAll.shape).prod() * 2)
        
        self._errCheck(self.dll.dcam_unlockdata(self.camHandle))
        
        #AOI can only be set to specific values which are defined in self.regionCam
        self.frame=frameAll[self.region[0]-self.regionCam[0]:self.region[1]+1,self.region[2]:self.region[3]+1]
        
        return self.frame.copy()
    
    def setParams(self, expTime, region, binning, sequentialMode):
        """Set acquisition parameters
                
        @param expTime: exposition time in seconds
        @type expTime: Float
        @param region: region of interest in pixels
        @type region: 4-tuple Int list or numpy array
        @param binning: hardware binning in pixels
        @type binning: 2-tuple Int list or numpy array
        @param sequentialMode: camera mode
        @type sequentialMode: Boolean
        """
        
        if self.acqStarted:
            self.abortCurrentAcquisition()
            
        self.setExposureTime(expTime)
        self.setAOI(region)
        self.setBinning(binning)
        self.setMode(sequentialMode)
        
        self.acquisitionReadyEvent.clear()
        self.startAcquisition()
            
    def getParams(self):    
        """gets all Camera Parameters (may not all are implemented now)"""
        
        self.getBinning()
        self.getExposureTime()
        self.getTrigger()
        self.getDataSize()
                
    def setBinning(self, binning):
        """Sets the binning.
        Supported binning modes: (1,1),(2,2) and (4,4)
        
        @param binning: Binning factor.
        @type binning: Int"""
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_BINNING']
        
        startAgain = False
        if self.acqStarted:
            self.abortCurrentAcquisition()   
            startAgain = True
            
        if len(binning) == 2:
            if binning[0] != binning[1]:
                warning('OrcaFlash warning: Different binning' + \
                 'for rows and columns not supported!')
            if not binning[0] in self.definitions.enumAOIBinning.values():
                warning('OrcaFlash warning: Binning parameter not supported!')
                return
            self.setPropValue(idProp,binning[0])
            self.binning = N.array(binning)
        elif len(binning) == 1:
            self.setPropValue(idProp,binning[0])
            self.binning = N.array((binning[0], binning[0]))
        
        if startAgain == True:
            self.acquisitionReadyEvent.clear()
            self.startAcquisition()
    
    def getBinning(self):
        """Gets the binning."""
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_BINNING']
        self.binning = N.array((self.getPropValue(idProp),self.getPropValue(idProp)))
           
    def setExposureTime(self, expTime):
        """Sets the exposure time.
        
        @param expTime: Exposure time in seconds.
        @type expTime: float
        """
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_EXPOSURETIME']
        self.setPropValue(idProp,expTime)
        self.expTime = self.getPropValue(idProp)

    def getExposureTime(self):
        """gets the real exposure time and stores in self.expTime"""
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_EXPOSURETIME']
        self.expTime = self.getPropValue(idProp)
        return self.expTime
        
    def setLightsheetSpeed(self,value,mode='DCAM_IDPROP_INTERNALLINESPEED'):
        """Sets Speed for the lightsheet-mode
        
        mode: different Values can be chosen:
            'DCAM_IDPROP_INTERNALLINESPEED': value represents speed of lightsheet [m/s]
            'DCAM_IDPROP_INTERNAL_LINEINTERVAL': value represents time between start of exposure of adjacent lines [s]
            'DCAM_IDPROP_INTERNAL_FRAMEINTERVAL': value represents time to acquire one frame (exposure time has to be considered) [s] 
            'DCAM_IDPROP_INTERNALFRAMERATE': value represents framerate (exposure time has to be considered) [1/s]   
        
        @param value: value to define lightsheet speed (speed must be calculated different for every mode)  
        @type value: float
        @param mode: Mode to define lightsheet speed
        @type mode: String
        """
        self.getSensorMode()
        if not self.sensorMode=='PROGRESSIVE':
            warning('OrcaFlash warning: Value only accessible in sensormode PROGRESSIVE')
            return
        
        idProp=self.definitions.enumIdProp[mode]
        self.setPropValue(idProp,value)        
        
        if mode == 'DCAM_IDPROP_INTERNALLINESPEED':
            self.lightsheetSpeed = self.getPropValue(idProp)
        if mode == 'DCAM_IDPROP_INTERNAL_LINEINTERVAL':
            self.lightsheetLineinterval = self.getPropValue(idProp)
        if mode == 'DCAM_IDPROP_INTERNAL_FRAMEINTERVAL':
            self.lightsheetFrameinterval = self.getPropValue(idProp)
        if mode == 'DCAM_IDPROP_INTERNALFRAMERATE':
            self.lightsheetFramerate = self.getPropValue(idProp)
    
    def getLightsheetSpeed(self,mode='DCAM_IDPROP_INTERNALLINESPEED'):
        
        idProp=self.definitions.enumIdProp[mode]
        
        if mode == 'DCAM_IDPROP_INTERNALLINESPEED':
            self.lightsheetSpeed = self.getPropValue(idProp)
        if mode == 'DCAM_IDPROP_INTERNAL_LINEINTERVAL':
            self.lightsheetLineinterval = self.getPropValue(idProp)
        if mode == 'DCAM_IDPROP_INTERNAL_FRAMEINTERVAL':
            self.lightsheetFrameinterval = self.getPropValue(idProp)
        if mode == 'DCAM_IDPROP_INTERNALFRAMERATE':
            self.lightsheetFramerate = self.getPropValue(idProp)
            
    def setAOI(self, region=(0,2047,0,2047)):
        """Sets the camera region of interest.
        
        self.region stores [top, bottom, left, right]
        
        Camera Link interface used --> only vertical sub-array supported
        
        minimum = 0; maximum = 2047; steps of 4
        region[0] is round down to next multiple of 4
        region[1] is round up to next multiple of 4 minus 1 
        
        @param region: region of interest in pixels
        @type region: 4-tuple Int list or numpy array"""
        
        self.region=N.array(region)
                      
        startAgain = False
        if self.acqStarted:
            self.abortCurrentAcquisition()    
            startAgain = True            
        
        if self.region[0]<0:
            self.region[0]=0
        if self.region[1]>2047:
            self.region[1]=2047
        if self.region[2]<0:
            self.region[2]=0
        if self.region[3]>2047:
            self.region[3]=2047
                        
        if not self.region[2]==0:  #Horizontal sub-array not supported by camera
            self.regionCam[2]=0
            #warning("OrcaFlash warning: Horizontal sub-array not supported. Region[2] set to 0.")
            #return
        
        if not self.region[3]==2047:  #Horizontal sub-array not supported by camera
            self.regionCam[3]=2047
            #warning("OrcaFlash warning: Horizontal sub-array not supported. Region[3] set to 2047.")
            #return
        
        self.regionCam[0]=self.region[0]-N.mod(self.region[0],4)
        self.regionCam[1]=self.region[1]-N.mod(self.region[1],4)+4-1
        
        if self.regionCam[1]-self.regionCam[0] < 2047:
            idProp=self.definitions.enumIdProp['DCAM_IDPROP_SUBARRAYMODE']   
            value=self.definitions.enumSubarrayMode['ON']
            self.setPropValue(idProp,value)         
        else:
            idProp=self.definitions.enumIdProp['DCAM_IDPROP_SUBARRAYMODE']   
            value=self.definitions.enumSubarrayMode['OFF']
            self.setPropValue(idProp,value)  
      
        #length of region
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_SUBARRAYVSIZE']
        self.setPropValue(idProp,self.regionCam[1]-self.regionCam[0]+1)   
        #left border
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_SUBARRAYVPOS']
        self.setPropValue(idProp,self.regionCam[0])   
        
        self.cameraRegion = self.region.copy() 
        
        if startAgain == True:
            self.acquisitionReadyEvent.clear()
            self.startAcquisition()
    
    def getAOI(self):
        """Gets the camera region of interest."""
        
        #left border
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_SUBARRAYVPOS']
        self.region[0]=self.getPropValue(idProp)
        
        #length of region
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_SUBARRAYVSIZE']
        self.region[1]=self.region[0]+self.getPropValue(idProp)-1
       
        self.cameraRegion = self.region.copy()
        return self.region
        return self.cameraRegion
       
    def setdefectCorrection(self,defectCorrection):
        """Sets defect correction 'ON' or 'OFF'
        
        @param defectCorrection: defectCorrection
        @type defectCorrection: String
        """
        if not defectCorrection in self.definitions.enumDefectCorrection:
            warning("OrcaFlash warning: Defect correction could not be set to this value")
            return
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_DEFECTCORRECT_MODE']
        value=self.definitions.enumDefectCorrection[defectCorrection]
        self.setPropValue(idProp,value)
        self.defectCorrection = self.definitions.enumDefectCorrection.keys()[self.definitions.enumDefectCorrection.values().index(self.getPropValue(idProp))]  
        
    def getdefectCorrection(self):
        """Sets defect correction"""
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_DEFECTCORRECT_MODE']
        self.defectCorrection = self.definitions.enumDefectCorrection.keys()[self.definitions.enumDefectCorrection.values().index(self.getPropValue(idProp))]
    
    def setTrigger(self, source, polarity='POSITIVE', active='EDGE', times=1, gloabalExposure='DELAYED', delay=0, mode='NORMAL', connector = 'BNC'):
        """ Set all trigger settings of the camera
        
        source: choose 'INTERNAL', 'EXTERNAL' or 'SOFTWARE'
        
        polarity: choose 'NEGATIVE' or 'POSITIVE'
        
        active: choose 'EDGE', 'LEVEL' or 'SYNCREADOUT' 
            'EDGE': exposure starts according to external signal
            'LEVEL': exposure of first row starts with positive edge and ends with negative edge (for polarity=positive)
            'SYNCREADOUT': continuous imaging; exposure starts with next edge (times=1), second next edge (times=2), etc.
        
        times: see active
        
        gloabalExposure: choose 'DELAYED' or 'GLOBALRESET'
            'DELAYED': exposure of next line starts with a delay of one readout time 
            'GLOBALRESET': exposure of all lines start at the same time
        
        delay: trigger delay in sec
        
        mode: choose 'NORMAL' or 'START' 
            ('START': Trigger starts a continuous imaging) 
        
        connector: choose 'INTERFACE' or 'BNC'
        
        @param source: Trigger source
        @type source: String
        @param polarity: Trigger polarity
        @type polarity: String
        @param active: Trigger active
        @type active: String
        @param times: edge count important for active = 'SYNCREADOUT'
        @type times: int
        @param gloabalExposure: same starting time for exposure
        @type gloabalExposure: String
        @param delay: trigger delay [sec]
        @type delay: double
        @param mode: Trigger mode
        @type mode: String
        @param connector: connector for external trigger
        @type connector: String
        """        
        if self.acqStarted:
            self.abortCurrentAcquisition()
        
        if not source in self.definitions.enumTriggerSource:
            warning("OrcaFlash warning: Triggersource not supported")
            return
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGERSOURCE']
        value=self.definitions.enumTriggerSource[source]
        self.setPropValue(idProp,value)
        self.triggerSource = self.definitions.enumTriggerSource.keys()[self.definitions.enumTriggerSource.values().index(self.getPropValue(idProp))]  
        
        if not mode in self.definitions.enumTriggerMode:
            warning("OrcaFlash warning: Triggermode not supported")
            return
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGER_MODE']
        value=self.definitions.enumTriggerMode[mode]
        self.setPropValue(idProp,value)
        self.triggerMode = self.definitions.enumTriggerMode.keys()[self.definitions.enumTriggerMode.values().index(self.getPropValue(idProp))]  
       
        if not self.triggerSource == 'SOFTWARE':
       
            if not active in self.definitions.enumTriggerActive:
                warning("OrcaFlash warning: Triggeractive not supported")
                return
        
            idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGERACTIVE']
            value=self.definitions.enumTriggerActive[active]
            self.setPropValue(idProp,value)
            self.triggerActive = self.definitions.enumTriggerActive.keys()[self.definitions.enumTriggerActive.values().index(self.getPropValue(idProp))]  
        
        if not gloabalExposure in self.definitions.enumGlobalExposure:
            warning("OrcaFlash warning: Global exposure not supported")
            return
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGER_GLOBALEXPOSURE']
        value=self.definitions.enumGlobalExposure[gloabalExposure]
        self.setPropValue(idProp,value)
        self.gloabalExposure = self.definitions.enumGlobalExposure.keys()[self.definitions.enumGlobalExposure.values().index(self.getPropValue(idProp))]  
        
        if not polarity in self.definitions.enumTriggerPolarity:
            warning("OrcaFlash warning: Triggerpolarity not supported")
            return
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGERPOLARITY']
        value=self.definitions.enumTriggerPolarity[polarity]
        self.setPropValue(idProp,value)
        self.triggerPolarity = self.definitions.enumTriggerPolarity.keys()[self.definitions.enumTriggerPolarity.values().index(self.getPropValue(idProp))]
        
        if not self.triggerSource == 'SOFTWARE':
        
            if not connector in self.definitions.enumTriggerConnector:
                warning("OrcaFlash warning: Connector not supported")
                return
        
            idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGER_CONNECTOR']
            value=self.definitions.enumTriggerConnector[connector]
            self.setPropValue(idProp,value)
            self.triggerConnector = self.definitions.enumTriggerConnector.keys()[self.definitions.enumTriggerConnector.values().index(self.getPropValue(idProp))]
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGERTIMES']
        self.setPropValue(idProp,times)
        self.triggerTimes = self.getPropValue(idProp)
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGERDELAY']
        self.setPropValue(idProp,delay)
        self.triggerDelay = self.getPropValue(idProp)
        
        self.acquisitionReadyEvent.clear()
        self.startAcquisition()
            
    def getTrigger(self):
        """ Get trigger mode of the camera"""
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGERSOURCE']
        self.triggerSource = self.definitions.enumTriggerSource.keys()[self.definitions.enumTriggerSource.values().index(self.getPropValue(idProp))]  
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGER_MODE']
        self.triggerMode = self.definitions.enumTriggerMode.keys()[self.definitions.enumTriggerMode.values().index(self.getPropValue(idProp))]  
       
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGERACTIVE']
        self.triggerActive = self.definitions.enumTriggerActive.keys()[self.definitions.enumTriggerActive.values().index(self.getPropValue(idProp))]  
       
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGER_GLOBALEXPOSURE']
        self.gloabalExposure = self.definitions.enumGlobalExposure.keys()[self.definitions.enumGlobalExposure.values().index(self.getPropValue(idProp))]  
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGERPOLARITY']
        self.triggerPolarity = self.definitions.enumTriggerPolarity.keys()[self.definitions.enumTriggerPolarity.values().index(self.getPropValue(idProp))]
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGER_CONNECTOR']
        self.triggerConnector = self.definitions.enumTriggerConnector.keys()[self.definitions.enumTriggerConnector.values().index(self.getPropValue(idProp))]
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGERTIMES']
        self.triggerTimes = self.getPropValue(idProp)
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TRIGGERDELAY']
        self.triggerDelay = self.getPropValue(idProp)
        
    def setOutputTrigger(self, source, polarity='POSITIVE', delay=0.0, period=0.0001, kind='PROGRAMABLE', preHsyncCount=0, portNum=1):
        """ 
        Set all output trigger settings of the camera
        
        source: choose 'READOUTEND', 'VSYNC' or 'HSYNC'
        
        polarity: choose 'NEGATIVE' or 'POSITIVE'
        
        delay: time between trigger event and rising or falling edge
        
        period: time of trigger pulse
        
        kind: choose 'LOW', 'EXPOSURE', 'PROGRAMABLE', 'TRIGGERREADY' or 'HIGH'
        
        preHsyncCount: clk periodes befor HSYNC starts (not clear to me which clk)
        
        portNum: number of output trigger port. I.e. 1 for SMA connector 1, 2 for connector 2 and 3 for connector 3
        
        @param source: outout trigger source
        @type source: String
        @param polarity: output trigger polarity
        @type polarity: String
        @param delay: time between triger event and rising or falling edge
        @type delay: double
        @param period: trigger pulse  
        @type period: double
        @param kind: kind of output trigger  
        @type period: string
        @param preHsyncCount: number of clocks bevor HSYNC  
        @type preHsyncCount: int
        @param portNum: output connector to be configured
        @type portNum: int
        """
        
        if self.acqStarted:
            self.abortCurrentAcquisition()
        
        if not source in self.definitions.enumOutputTriggerSource:
            warning("OrcaFlash warning: output trigger source not supported")
            return
        
        if (not portNum == 1 and not portNum == 2 and not portNum == 3):
            warning("OrcaFlash warning: specified output trigger port not existent")
            return
                   
        if source == 'HSYNC':
            if not self.sensorMode == 'PROGRESSIVE':
                warning("OrcaFlash warning: output trigger source could not be 'HSNYC' if sensor mode is not 'PROGRESSIVE'")
                return
        
        idProp = self.definitions.enumIdProp['DCAM_IDPROP_OUTPUTTRIGGER_SOURCE'] + (portNum-1)* self.definitions.enumIdProp['DCAM_IDPROP__OUTPUTTRIGGER']
        value=self.definitions.enumOutputTriggerSource[source]
        self.setPropValue(idProp,value)
        self.outputTriggerSource = self.definitions.enumOutputTriggerSource.keys()[self.definitions.enumOutputTriggerSource.values().index(self.getPropValue(idProp))]  
                
        if not polarity in self.definitions.enumOutputTriggerPolarity:
            warning("OrcaFlash warning: output trigger polarity not supported")
            return
        
        idProp = self.definitions.enumIdProp['DCAM_IDPROP_OUTPUTTRIGGER_POLARITY'] + (portNum-1)* self.definitions.enumIdProp['DCAM_IDPROP__OUTPUTTRIGGER']
        value=self.definitions.enumOutputTriggerPolarity[polarity]
        self.setPropValue(idProp,value)
        self.outputTriggerPolarity = self.definitions.enumOutputTriggerPolarity.keys()[self.definitions.enumOutputTriggerPolarity.values().index(self.getPropValue(idProp))]
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_OUTPUTTRIGGER_DELAY'] + (portNum-1)* self.definitions.enumIdProp['DCAM_IDPROP__OUTPUTTRIGGER']
        self.setPropValue(idProp,delay)
        self.outputTriggerDelay = self.getPropValue(idProp)
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_OUTPUTTRIGGER_PERIOD'] + (portNum-1)* self.definitions.enumIdProp['DCAM_IDPROP__OUTPUTTRIGGER']
        self.setPropValue(idProp,period)
        self.outputTriggerPeriod = self.getPropValue(idProp)
        
        if not kind in self.definitions.enumOutputTriggerKind:
            warning("OrcaFlash warning: output trigger kind not supported")
            return
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_OUTPUTTRIGGER_KIND'] + (portNum-1)* self.definitions.enumIdProp['DCAM_IDPROP__OUTPUTTRIGGER']
        value=self.definitions.enumOutputTriggerKind[kind]
        self.setPropValue(idProp,value)
        self.outputTriggerKind = self.definitions.enumOutputTriggerKind.keys()[self.definitions.enumOutputTriggerKind.values().index(self.getPropValue(idProp))]
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_OUTPUTTRIGGER_PREHSYNCCOUNT']
        self.setPropValue(idProp,preHsyncCount)
        self.outputTriggerPreHsyncCount = self.getPropValue(idProp)
                    
        self.acquisitionReadyEvent.clear()
        self.startAcquisition()
            
    def getOutputTrigger(self):
        """ Get output trigger mode of the camera"""
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_OUTPUTTRIGGER_SOURCE']
        self.outputTriggerSource = self.definitions.enumOutputTriggerSource.keys()[self.definitions.enumOutputTriggerSource.values().index(self.getPropValue(idProp))]  
                
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_OUTPUTTRIGGER_POLARITY']
        self.outputTriggerPolarity = self.definitions.enumOutputTriggerPolarity.keys()[self.definitions.enumOutputTriggerPolarity.values().index(self.getPropValue(idProp))]
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_OUTPUTTRIGGER_DELAY']
        self.outputTriggerDelay = self.getPropValue(idProp)
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_OUTPUTTRIGGER_PERIOD']
        self.outputTriggerPeriod = self.getPropValue(idProp)
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_OUTPUTTRIGGER_KIND']
        self.outputTriggerKind = self.definitions.enumOutputTriggerKind.keys()[self.definitions.enumOutputTriggerKind.values().index(self.getPropValue(idProp))]
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_OUTPUTTRIGGER_PREHSYNCCOUNT']
        self.outputTriggerPreHsyncCount = self.getPropValue(idProp)
        
    def getDataSize(self):
        """ Get Datasize of the camera"""
        dataSizeC=(C.c_int*(2))()
        self._errCheck(self.dll.dcam_getdatasize(self.camHandle,C.byref(dataSizeC)))
        self.dataSize[1] = dataSizeC[0]    
        self.dataSize[0] = dataSizeC[1]
        
    def getBitDepth(self):
        self.bitDepth = 16 
        return self.bitDepth 
                
    def abortCurrentAcquisition(self):
        """Instantly aborts the current acquisition."""
        if self.acqStarted == True:
            self._errCheck(self.dll.dcam_idle(self.camHandle))
            self.acqStarted = False
            self._errCheck(self.dll.dcam_freeframe(self.camHandle))
        
    def precapture(self):        
        """ Set capture mode of the camera
        """        
        if type(self.captureMode) is str:
            if not self.captureMode in self.definitions.enumCaptureMode:
                warning("OrcaFlash warning: Capture mode not supported")
                return
            self._errCheck(self.dll.dcam_precapture(self.camHandle,C.c_int32(self.definitions.enumCaptureMode[self.captureMode])))
        elif type(self.captureMode) is int:
            if not self.captureMode in self.definitions.enumCaptureMode.values():
                warning("OrcaFlash warning: Capture mode not supported")
                return
            self._errCheck(self.dll.dcam_precapture(self.camHandle,C.c_int32(self.captureMode)))
        else:
            raise TypeError, "self.captureMode must be string argument"
    
    def allocFrame(self):
        """ This function alocates the memory for the next frame 
        """    
        #self.buffer = N.zeros(self.dataSize[0]*self.dataSize[1], dtype=N.uint16)
        self._errCheck(self.dll.dcam_allocframe(self.camHandle,C.c_int32(100)))
    
    def getStatus(self):
        """Returns the status of the DCAM camera as a string."""
        
        status = C.c_uint32() 
        self._errCheck(self.dll.dcam_getstatus(self.camHandle, C.byref(status)))
        return self.definitions.enumStatus[status.value]
    
    def setMode(self, sequentialMode):
        """Sets the camera mode. If sequentialMode is True, single images are
        acquired. If False, images are acquired continuously.
        """
        if sequentialMode == True:
            self.captureMode = 'sequence'
            self.sequentialMode = True
            self.setTrigger(self.settings.defaultTrigger)
        else:
            self.captureMode = 'snap'
            self.setTrigger('INTERNAL')
            self.sequentialMode = False
     
    def setSensorMode(self,sensorMode):
        """
        To switch between 'AREA' and 'PROGRESSIVE'(Lightsheed) Mode
        """
        
        if not sensorMode in self.definitions.enumSensorMode:
            warning("OrcaFlash warning: Sensor mode not supported")
            return
        
        if self.acqStarted:
            self.abortCurrentAcquisition()
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_SENSORMODE']
        value=self.definitions.enumSensorMode[sensorMode]
        self.setPropValue(idProp,value)
        self.sensorMode = self.definitions.enumSensorMode.keys()[self.definitions.enumSensorMode.values().index(self.getPropValue(idProp))]  
    
        self.acquisitionReadyEvent.clear()
        self.startAcquisition()
    
    def getSensorMode(self):
        """gets the Sensormode and stores in self.sensorMode"""
        
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_SENSORMODE']
        self.sensorMode = self.definitions.enumSensorMode.keys()[self.definitions.enumSensorMode.values().index(self.getPropValue(idProp))]  
    
    def setReadoutDirection(self,readoutDirection):
        """
        To switch between 'FORWARD' and 'BACKWARD'
        """
        
        if not readoutDirection in self.definitions.enumReadoutDirection:
            warning("OrcaFlash warning: Direction not supported")
            return
        
        if self.acqStarted:
            self.abortCurrentAcquisition()
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_READOUT_DIRECTION']
        value=self.definitions.enumReadoutDirection[readoutDirection]
        self.setPropValue(idProp,value)
        self.readoutDirection = self.definitions.enumReadoutDirection.keys()[self.definitions.enumReadoutDirection.values().index(self.getPropValue(idProp))]  

        self.acquisitionReadyEvent.clear()
        self.startAcquisition()
        
    def getReadoutDirection(self):
        """gets the Sensormode and stores in self.sensorMode"""
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_READOUT_DIRECTION']
        self.readoutDirection = self.definitions.enumReadoutDirection.keys()[self.definitions.enumReadoutDirection.values().index(self.getPropValue(idProp))]      
    
    def setFastReadout(self,fastReadout):
        """
        To switch between fast and slow readout
        """
        
        if self.acqStarted:
            self.abortCurrentAcquisition()
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_READOUTSPEED']
        if fastReadout:
            value = 2
        else:    
            value = 1
        self.setPropValue(idProp,value)
        self.fastReadout = fastReadout
    
        self.acquisitionReadyEvent.clear()
        self.startAcquisition()
    
    def getFastReadout(self):
        """gets the Sensor mode and stores in self.sensorMode"""
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_READOUTSPEED']
        value = self.getPropValue(idProp)  
        if value == 2:
            self.fastReadout = True
        else:
            self.fastReadout = False   
    
    def setCorrectionMode(self,correctionMode):
        """
        To switch correction ON and OFF
        """
        
        if self.acqStarted:
            self.abortCurrentAcquisition()
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_DEFECTCORRECT_MODE']
        value=self.definitions.enumCorrectionMode[correctionMode]
                
        self.setPropValue(idProp,value)
        self.correctionMode = correctionMode
    
        self.acquisitionReadyEvent.clear()
        self.startAcquisition()
    
    def getCorrectionMode(self):
        """gets the correction mode"""
        
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_DEFECTCORRECT_MODE']
        self.correctionMode = self.definitions.enumCorrectionMode.keys()[self.definitions.enumCorrectionMode.values().index(self.getPropValue(idProp))]           
    
    def turnSensorCoolerOn(self):
                
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_SENSORCOOLER']
        self.setPropValue(idProp,2)            
    
    def turnSensorCoolerOff(self):
                
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_SENSORCOOLER']
        self.setPropValue(idProp,1)
    
    def getReadoutTime(self):
                
        """ Gets the current readout time from the camera
    	and saves it to self.readOutTime (in seconds!)."""      
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_TIMING_READOUTTIME']
        self.readoutTime = self.getPropValue(idProp)
        return self.readoutTime 		
    
    def getFrameBytes(self):
        """Gets the bytes per frame for current setting."""      
        idProp=self.definitions.enumIdProp['DCAM_IDPROP_IMAGE_FRAMEBYTES']
        self.frameBytes = self.getPropValue(idProp)
        return self.frameBytes 	

    def setPropValue(self,idProp,propValue):
        idPropC=C.c_int32(idProp)
        propValueC = C.c_double(propValue)    
        self._errCheck(self.dll.dcam_setpropertyvalue(self.camHandle,idPropC,propValueC))
        
    def getPropValue(self,idProp):    
        idPropC=C.c_int32(idProp)
        propValueC = C.c_double(0)
        self._errCheck(self.dll.dcam_getpropertyvalue(self.camHandle,idPropC,C.byref(propValueC)))
        return propValueC.value
        
    def startAcquisitionSeries(self, numOfFrames):
        """ Queue all buffers needed for acquiring a series of images and start
 			acquisition.
 			Only works if less than 20GB of buffers are acquired.
 			
 			Meant to be used together with waitForAcquisitionSeries() and 
 			checkAcquisitionSeriesReady()
 			
 			 @param numOfFrames: 	number of frames to be  acquired
 			 @type numOfFrames:		int"""
        
        if numOfFrames*self.getFrameBytes() > self.maxSeriesSize:
            warning('Orca Flash WARNING: Trying to acquire too many frames: ' + \
					str(numOfFrames) + '. Currently supported: ' + \
					str(N.floor(self.maxSeriesSize/self.getFrameBytes())))
            return False
        
        self.numBuffers = numOfFrames
        self.currentBuffer = 0
        
        #reset acquisition times
        self.seriesAcquisitionTimes = []
        
        #buffer in RAM to store frames
        self.frameBuffer=[]
        
        self.acqStarted = True
        if self.triggerSource == 'SOFTWARE': 
            self._errCheck(self.dll.dcam_firetrigger(self.camHandle))
        
        return True
     
    def waitForAcquisitionSeries(self, timeout = 1000):
        """ Wait until all frames of a given Acquisition series are ready.
 		
 		For each single acquisition a timeout will be applied (see timeout in 
 		WaitForAcquisitionSeriesThread)
 		
 		This method will call self.checkAcquisitionSeriesReady() in an extra thread.
 				
 		@param timeout:		time to wait for each frame to be acquired in !! ms !!
 		@type timeout:		float"""
        
        self.waitForAcquisitionSeriesThread = WaitForAcquisitionSeriesThread(self, timeout)
        self.waitForAcquisitionSeriesThread.start()
                
    def checkAcquisitionSeriesReady(self, timeout = 3000):
        """ Waits till frame is acquired and stores in self.frameBuffer
 		
		@param timeout: Timeout for waiting till next frame is acquired. It should be larger than
						the time to acquire one frame in a measurement procedure.
         				
        @type timeout:	int"""
        
                
        clk = clock()
        
        while self.currentBuffer < self.numBuffers:
            
            
            
            waitStatus = C.c_uint32(self.definitions.enumWaitEvents['DCAM_EVENT_FRAMEEND'])
            waitingTime = C.c_uint32(timeout)
            event = C.c_uint32(0)
        
            #self._errCheck(self.dll.dcam_wait(self.camHandle,C.byref(waitStatus), waitingTime, event ))
            self.acquisitionFailed = not self.dll.dcam_wait(self.camHandle,C.byref(waitStatus), waitingTime, event )
            
            if not self.acquisitionFailed:                
                self.frameBuffer.append(self.getData())
                self.seriesAcquisitionTimes.append(clock())
                self.setAcquisitionTime()
                self.currentBuffer += 1
                if self.triggerSource == 'SOFTWARE': 
                    self._errCheck(self.dll.dcam_firetrigger(self.camHandle))
                
            else:
                if self.acqStarted:
                    self.abortCurrentAcquisition()
                    info('Orca Flash info: Acquisition aborted, ran into timeout waiting for buffer...')
                self.acquisitionReadyEvent.set()
                return
            
            self.acquisitionReadyEvent.set()
                
    def getDataFromSeries(self, frameNo):
        """ Provides the right part of the buffer as self.frame and 
		returns a copy.
		
		If the desired frame was not read yet it returns None!
		
		@param frameNo:	frameNumber to be returned
		@type frameNo:	int		
		"""
        
        if frameNo >= self.currentBuffer:
            return None 
                   
#        return self.frameBuffer[frameNo].copy()
#        return deque(self.frameBuffer).popleft()
        return self.frameBuffer.pop(0)
                
class WaitForAcquisitionThread(threading.Thread):
    def __init__(self, camera, timeout = 10000):
        threading.Thread.__init__(self)
        self.camera = camera
        self.timeout = timeout
    
    def run(self):
        self.camera.checkAcquisitionReady(self.timeout) 
        
class WaitForAcquisitionSeriesThread(threading.Thread):
    def __init__(self, camera, timeout = 10000):
        threading.Thread.__init__(self)
        self.camera = camera
        self.timeout = timeout
    
    def run(self):
        self.camera.checkAcquisitionSeriesReady(self.timeout)		    