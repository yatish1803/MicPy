import numpy as N
import pylab as PL
import ctypes as C
from time import sleep, clock
import threading
import os

from MicroscopyPython import Definitions, Settings
from MicroscopyPython.Cameras import Camera
from MicroscopyPython.Core import info, warning


class OrcaFlash(Camera):
    """Class that represents an Orca Flash camera
    
    """
    
    def __init__(self, settings,expTime=10e-3,region = (0, 1, 0, 1),binning=(1,1)):
        """Constructor.
        
        @param settings: Settings class in L{Settings}"""
        
        Camera.__init__(self)
        
        self.definitions = Definitions.Cameras.OrcaFlash
        self.settings=settings
                
        self.expTime = expTime
        self.binning = N.asarray(binning)
        self.region = N.asarray(region)
        
        self.acqStarted = False
        
        #camera specific parameters, to be read after open()
        self.triggerMode        = None
        self.triggerPolarity    = None
        self.bitsType           = None
        self.dataType          = None
        self.dataSize           = [None, None]
        self.bitsSize            = [None, None]
        self.captureMode     = None
        
        #load .dll
        try:
            self.dll = C.windll.LoadLibrary(self.settings.dllPath)
        except OSError:
            self.dll = None
            warning('Camera: dll could not be opened')
        
        #Initialzes the camera and checks the number of attached cameras 
        nCameraC = C.c_int(0)
#         self.dll.dcam_init(None,C.byref(nCameraC))
        self.dll.dcam_init(None, C.byref(nCameraC), 0)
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
        
        self.opened = True    
        
        self.setParams(self.expTime,self.region,self.binning,True)
        self.setTriggerMode(self.settings.defaultTrigger) #default 'Software'
        self.setTriggerPolarity(self.settings.defaultTriggerPol) #default 'positive'
        self.getParams()
                        
    def close(self):
        """ Close the camera"""
        
        if not self.opened:
            warning('OrcaFlash: Warning, ' + \
                'trying to close non-open camera')
            return
        
        #if self.acqStarted:
        #    self.abortCurrentAcquisition()
            
        self.dll.dcam_close(self.camHandle)
        self.dll.dcam_uninit(None,None)
                
        self.opened = False
    
    def startAcquisition(self):
        """ Start acquisition and allocate first buffer """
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
        
        bufadr = C.c_longlong(0)
        bufsize = C.c_uint(0)
        
        waitStatus = C.c_uint32(self.definitions.enumWaitEvents['DCAM_EVENT_FRAMEEND'])
        waitingTime = C.c_uint32(timeout)
        event = C.c_uint32(0)
        
        #self._errCheck(self.dll.dcam_wait(self.camHandle,C.byref(waitStatus), waitingTime, event ))
        self.acquisitionFailed = not self.dll.dcam_wait(self.camHandle,C.byref(waitStatus), waitingTime, event )
        
        self._errCheck(not self.acquisitionFailed) 
                
        if not self.acquisitionFailed:
            self.setAcquisitionTime()
            #self._queueBuffer(self.buffer, self.imgsb)
            self.acquisitionReadyEvent.set()        
        else:
            if self.acqStarted:
                self.abortCurrentAcquisition()
                info('Orca Flash info: Acquisition aborted, ran into timeout waiting for buffer...')
            self.acquisitionReadyEvent.set()    
    
    def getData(self):
        """Gets the data from the latest acquired image and returns
        a copy of that frame."""
        self.setAcquisitionTime()
        
        source = C.c_voidp()
        sourceRow = C.c_long(0)
        self.frame = N.empty(self.dataSize, dtype = N.int16)
        
        # get address of last frame (index -1):
        self._errCheck(self.dll.dcam_lockdata(self.camHandle, \
            C.byref(source), C.byref(sourceRow), -1))
        
        C.memmove(self.frame.__array_interface__['data'][0], \
            source.value, N.array(self.frame.shape).prod() * 2)
        
        self._errCheck(self.dll.dcam_unlockdata(self.camHandle))
        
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
    
    def setParamsNew(self):
        self.acquisitionReadyEvent.clear()
        self._errCheck(self.dll.dcam_idle(self.camHandle))
        self._errCheck(self.dll.dcam_freeframe(self.camHandle))
        
    def getParams(self):    
        """gets all Camera Parameters (may not all are implemented now)"""
        
        self.getBinning()
        self.getExposureTime()
        self.getTriggerMode()
        self.getTriggerPolarity()
        self.getDataType()
        self.getBitsType()
        self.getDataSize()
        self.getBitsSize()
        
    def setBinning(self, binning):
        """Sets the binning.
        Supported binning modes: (1,1),(2,2) and (4,4)
        
        @param binning: Binning factor.
        @type binning: Int"""
        #if self.acqStarted:
        #    self.abortCurrentAcquisition()
        
        if len(binning) == 2:
            if binning[0] != binning[1]:
                warning('OrcaFlash warning: Different binning' + \
                 'for rows and columns not supported!')
            if not binning[0] in self.definitions.enumAOIBinning:
                warning('OrcaFlash warning: Binning parameter not supported!')
                return
            self._errCheck(self.dll.dcam_setbinning(self.camHandle,C.c_int32(binning[0])))
            self.binning = N.array(binning)
        elif len(binning) == 1:
            self._errCheck(self.dll.dcam_setbinning(self.camHandle,C.c_int32(binning[0])))
            self.binning = N.array((binning[0], binning[0]))
        
        #self.getReadoutTime()
        #self._setBuffer()
    
    def getBinning(self):
        """Gets the binning."""
        binningC=C.c_int32(0)
        self._errCheck(self.dll.dcam_getbinning(self.camHandle,C.byref(binningC)))
        self.binning = N.array((binningC.value,binningC.value))
    
    def setExposureTime(self, expTime):
        """Sets the exposure time.
        
        @param expTime: Exposure time in seconds.
        @type expTime: float
        """
        self._errCheck(self.dll.dcam_setexposuretime(self.camHandle,C.c_double(expTime)))
        self.getExposureTime()
    
    def getExposureTime(self):
        """gets the real exposure time and stores in self.expTime"""
        
        expTimeC=C.c_double(0)
        self._errCheck(self.dll.dcam_getexposuretime(self.camHandle,C.byref(expTimeC)))
        self.expTime = expTimeC.value
    
    def setAOI(self, region):
        """Sets the camera region of interst.
        
        self.region stores [top, bottom, left, right], while Andor Neo 
        needs top, left, width and height seperately.
        @param region: region of interest in pixels
        @type region: 4-tuple Int list or numpy array"""
            
        # adapt image height, image width, top and left pixel
        # in units of superpixel to binning constraints
        # 1 superpixel contains of (binning[0],binning[1]) pixels 
                
        self.imgt = int(N.floor(region[0]/self.binning[0]))
        if self.imgt == 0:
            self.imgt = 1
        self.imgl = int(N.floor(region[2]/self.binning[1]))
        if self.imgl == 0:
            self.imgl = 1
        self.imgh = int(N.floor((region[1]-region[0]+1)/self.binning[0]))
        self.imgw = int(N.floor((region[3]-region[2]+1)/self.binning[1]))
        
        info("self.imgt: " + str(self.imgt) + "\n\t"
            "self.imgl: " + str(self.imgl) + "\n\t"
            "self.imgh: " + str(self.imgh) + "\n\t"
            "self.imgw: " + str(self.imgw) + "\n\t")
        
        
        #self._setInt(self.camHandle, "AOIHeight", self.imgh)
        #self._setInt(self.camHandle, "AOIWidth", self.imgw)
        #self._setInt(self.camHandle, "AOITop", self.imgt)
        #self._setInt(self.camHandle, "AOILeft", self.imgl )
        
        self.region[0] = self.imgt*self.binning[0]
        self.region[1] = self.region[0]+self.imgh*self.binning[0]-1
        self.region[2] = self.imgl*self.binning[1]
        self.region[3] = self.region[2]+self.imgw*self.binning[1]-1
        
        self.cameraRegion = self.region.copy()
        
    
    def setTriggerMode(self, trig):
        """ Set trigger mode of the camera
        
        @param trig: Trigger mode
        @type trig: String or Int
        """        
        if self.acqStarted:
            self.abortCurrentAcquisition()
        
        if type(trig) is str:
            if not trig in self.definitions.enumTriggerModes:
                warning("OrcaFlash warning: Trigger Mode not supported")
                return
            self._errCheck(self.dll.dcam_settriggermode(self.camHandle,C.c_int32(self.definitions.enumTriggerModes[trig])))
            self.triggerMode = trig
        elif type(trig) is int:
            if not trig in self.definitions.enumTriggerModes.values():
                warning("OrcaFlash warning: Trigger Mode not supported")
                return
            self._errCheck(self.dll.dcam_settriggermode(self.camHandle,C.c_int32(trig)))
            self.triggerMode = self.definitions.enumTriggerModes.keys()[self.definitions.enumTriggerModes.values().index(trig)]
        else:
            raise TypeError, "setTriggerMode() requires string argument"
        
        self.acquisitionReadyEvent.clear()
        self.startAcquisition()
            
    def getTriggerMode(self):
        """ Get trigger mode of the camera"""
        triggerModeC=C.c_int32(0)
        self._errCheck(self.dll.dcam_gettriggermode(self.camHandle,C.byref(triggerModeC)))
        self.triggerMode = self.definitions.enumTriggerModes.keys()[self.definitions.enumTriggerModes.values().index(triggerModeC.value)]

    def setTriggerPolarity(self, trigPol):
        """ Set trigger mode of the camera
        
        @param trig: Triggerpolarity
        @type trig: String or Int 
        """        
        if self.acqStarted:
            self.abortCurrentAcquisition()
        
        if type(trigPol) is str:
            if not trigPol in self.definitions.enumTriggerPolarity:
                warning("OrcaFlash warning: Trigger Polarity not supported")
                return
            self._errCheck(self.dll.dcam_settriggerpolarity(self.camHandle,C.c_int32(self.definitions.enumTriggerPolarity[trigPol])))
            self.triggerPolarity = trigPol
        elif type(trigPol) is int:
            if not trigPol in self.definitions.enumTriggerPolarity.values():
                warning("OrcaFlash warning: Trigger Polarity not supported")
                return
            self._errCheck(self.dll.dcam_settriggerpolarity(self.camHandle,C.c_int32(trigPol)))
            self.triggerPolarity = self.definitions.enumTriggerPolarity.keys()[self.definitions.enumTriggerPolarity.values().index(trigPol)]
        else:
            raise TypeError, "setTriggerPoleraty() requires string argument"
        
        self.acquisitionReadyEvent.clear()
        self.startAcquisition()
        
    def getTriggerPolarity(self):
        """ Get trigger mode of the camera"""
        triggerPolarityC=C.c_int32(0)
        self._errCheck(self.dll.dcam_gettriggerpolarity(self.camHandle,C.byref(triggerPolarityC)))
        self.triggerPolarity = self.definitions.enumTriggerPolarity.keys()[self.definitions.enumTriggerPolarity.values().index(triggerPolarityC.value)]    
    
    def getDataType(self):
        """ Get Datatype of the camera"""
        dataTypeC=C.c_int32(0)
        self._errCheck(self.dll.dcam_getdatatype(self.camHandle,C.byref(dataTypeC)))
        self.dataType = dataTypeC.value#self.definitions.enumTriggerPolarity.keys()[self.definitions.enumTriggerPolarity.values().index(triggerPolarityC.value)]    
    
    def getBitsType(self):
        """ Get Bitstype of the camera"""
        bitsTypeC=C.c_int32(0)
        self._errCheck(self.dll.dcam_getbitstype(self.camHandle,C.byref(bitsTypeC)))
        self.bitsType = bitsTypeC.value#self.definitions.enumTriggerPolarity.keys()[self.definitions.enumTriggerPolarity.values().index(triggerPolarityC.value)]    
        
    def getDataSize(self):
        """ Get Datasize of the camera"""
        dataSizeC=(C.c_int*(2))()
        self._errCheck(self.dll.dcam_getdatasize(self.camHandle,C.byref(dataSizeC)))
        self.dataSize[0] = dataSizeC[0]    
        self.dataSize[1] = dataSizeC[1]
        
    def getBitsSize(self):
        """ Get Datasize of the camera"""
        bitsSizeC=(C.c_int*(2))()
        self._errCheck(self.dll.dcam_getbitssize(self.camHandle,C.byref(bitsSizeC)))
        self.bitsSize[0] = bitsSizeC[0]    
        self.bitsSize[1] = bitsSizeC[1]    
        
    def abortCurrentAcquisition(self):
        """Instantly aborts the current acquisition."""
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
        self._errCheck(self.dll.dcam_allocframe(self.camHandle,C.c_int32(1)))
    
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
            self.captureMode = 'snap'
        else:
            self.captureMode = 'sequence'
            # error corrected, sequential means single snaps
        
    #def dispCapability(self):        #I do not understand how this should work
    #    """ Displays the Capabilitys of the Camera in der Log Window"""
    #    self.question=C.c_int32(0)
    #    self.answer=C.c_int32(0)
    #    
    #    
    #    self._errCheck(self.dll.dcam_getcapability(self.camHandle,C.byref(self.answer),self.question))
    #    info('Functions:')
    #    info(self.answer.value)
            
    #    functions = C.c_wchar_p('DCAM_QUERYCAPABILITY_FUNCTIONS')
    #    datatype = C.c_wchar_p('DCAM_QUERYCAPABILITY_DATATYPE')
    #    functions = C.c_wchar_p('DCAM_QUERYCAPABILITY_BITSTYPE')
    
class WaitForAcquisitionThread(threading.Thread):
    def __init__(self, camera, timeout = 10000):
        threading.Thread.__init__(self)
        self.camera = camera
        self.timeout = timeout
    
    def run(self):
        self.camera.checkAcquisitionReady(self.timeout)                    