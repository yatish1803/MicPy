#***** FLIR.py *****

# This file contains the definition of the FLIR/Point Grey Research class that can be
# used to interface to PGR/FLIR cameras.

# based on the AxioCam Class. Adapted and rewritten by Yatish for FLIR Grasshopper3: GS3-U3-23S6M-C

# python libraries:
import numpy as N
from time import strftime, sleep, clock, localtime
import threading
# import time as T
# 3rd party libraries
import PySpin
import os
#import h5py
# MicPy imports:
from MicroscopyPython import Definitions, Settings
from MicroscopyPython.Core import info, warning
from MicroscopyPython.Cameras import Camera
from collections import deque


class FLIRCam(Camera):
    """Class that represents a FLIR/PGR camera.
    Mainly written for the Grasshopper3 camera.
    Problems might occur with other camera models!
    expTime in ms
    The methods open() and
    close() have to be called before and after use."""
    
    def __init__(self, settings, expTime = 0.03*1e+3, binning = (1, 1), flipped = (False, False), sequentialMode = False): # initially: region = (0, 1199, 0, 1919) region = (300, 900, 660, 1260)
        """Constructor.
        note: it's in micro seconds
        @param settings: Settings class in L{Settings}"""
        
        # Initialize the base classs
        Camera.__init__(self)
    
        self.settings = settings
        self.definitions = Definitions.Cameras.Grasshopper3
        self.chipSize = self.definitions.chipSize
        self.magnification = settings.magnification
        self.mode = settings.mode        
        self.camIndex = settings.index        
        self.expTime = expTime
#        self.height = int(32*37) # was 20 instead of 37
#        self.width = int(32*37)
        self.height = int(1200) # was changed for binning with 2 pixels along both axes
        self.width = int(1216)
        self.offsetY = int(1200/2 - self.height/2)
        self.offsetX = int(1920/2 - self.width/2)
        self.region = N.array([self.offsetY, self.offsetY + self.height - 1, self.offsetX, self.offsetX + self.width - 1])
        self.binning = N.asarray(binning)
        self.sequentialMode = sequentialMode
        self.flipped = flipped
        self.frameRate = settings.frameRate
        self.bitDepth = self.definitions.bitDepth
        self.time = 0
        self.acqStarted = False
        self.currentFrame = 0
        self.lastFrame = 0
        self.parentPath = 'E://Yatish//MicPy_Data_Yatish//'
        self.numFlirBuffers = 0
        self.currentFlirBuffer = 0
        self.flirFrameBuffer = []
        self.camState = 0
        
    def defineCamera(self):
        self.cam_system = PySpin.System.GetInstance()
        
#        self.chosenTrigger = 'software' # or hardware
        
        # Get current library version
        self.cam_version = self.cam_system.GetLibraryVersion()
        info('Library version: %d.%d.%d.%d' % (self.cam_version.major, self.cam_version.minor, self.cam_version.type, self.cam_version.build))
        
        # Retrieve list of cameras from the system
        self.cam_list = self.cam_system.GetCameras()
        
        self.num_cameras = self.cam_list.GetSize()
        
        info('Number of cameras detected: %d' % self.num_cameras)
        
        # Finish if there are no cameras
        if self.num_cameras == 0:
        
            # Clear camera list before releasing system
            self.cam_list.Clear()
        
            # Release system instance
            self.cam_system.ReleaseInstance()
        
            info('Not enough cameras!')
        for i, cam in enumerate(self.cam_list):
            self.cam = cam    
#        self.cam = self.camPtr
    def getCamPointer(self):
        return self.cam
    
    def open(self):
        """Initialize the camera.
        
        This method has to be called before the camera can be
        used to acquire frames.
        It sets the values defined in the settings file."""
#        if self.opened:
#            warning('FLIRCam: Warning, ' + \
#                'trying to open an open camera')
#            return
        
            
        self.nodemap_tldevice = self.cam.GetTLDeviceNodeMap()

#            self.print_device_info()
        
        # Initialize camera
        self.cam.Init()
        # Retrieve GenICam nodemap
        self.nodemap = self.cam.GetNodeMap()
        # Retrieve transport layer Node Map
        self.nodemapTL = self.cam.GetTLDeviceNodeMap()
        # In order to access the node entries, they have to be casted to a pointer type (CEnumerationPtr here)
        self.setMode(acquisitionMode=1)
    
        # self.uid = self.bus.getCameraFromIndex(self.index)        
        # self.cam.connect(self.uid)
        # self.printCameraInfo()
        self.opened = True
        info('FLIR is open')
        
    def close(self):
        """Close and deinitialize the camera.
        
        This method has to be called before the application
        exits."""
        
        if not self.opened:
            warning('FLIRCamera: Warning, ' + \
                'trying to close non-open camera')
            return
        
        try:
            self.result = True
            #  End acquisition
            #
            #  *** NOTES ***
            #  Ending acquisition appropriately helps ensure that devices clean up
            #  properly and do not need to be power-cycled to maintain integrity.
            self.cam.EndAcquisition()
        
        except PySpin.SpinnakerException as ex:
            print('Error: %s' % ex)
            
#        self.cam.DeInit()            
        # Deinitialize camera
        self.opened = False
        info('FLIR is closed')
        
    def initFlirAcquisition(self):
        self.defineCamera()
        self.open()
#        self.setBinningMode()
        self.setExposureTime(self.expTime)
#        self.setBitDepth('Mono8')
        self.setBitDepth()
        self.setBufferHandling()
        self.setAOI(self.region)
        self.setBinningValues()
        
        
    def prepareFlirAcquisition(self):
#        self.setAOI(self.region)
        self.setTriggerOn()
        self.cam.BeginAcquisition()
        self.camState = 1
    
        
    def startFlirAcquisition(self):
        self.cam.BeginAcquisition()
        
    def finaliseFlirAcquisition(self):
#        self.image.Release()
        self.setTriggerOff()
        self.cam.EndAcquisition()
#        self.cam.DeInit()
#        del self.cam
#        # Clear camera list before releasing system
#        self.cam_list.Clear()
        # Release system instance
#        self.cam_system.ReleaseInstance()
    def setTriggerMode(self, mode):
        if self.camState != 0:
            self.finaliseFlirAcquisition()
            
        if mode=='software':
            self.chosenTrigger = 'software' 
        else:
            self.chosenTrigger = 'hardware' 
            
        self.prepareFlirAcquisition()
        
    def setExposureTime(self, exposureTime):
        """Sets the exposure time.
        
        @param expTime: Exposure time in seconds.
        @type expTime: Int
        """
        if self.cam.ExposureAuto.GetAccessMode() != PySpin.RW:
            info('Unable to disable automatic exposure. Aborting...')

        self.cam.ExposureAuto.SetValue(PySpin.ExposureAuto_Off)
        info('Automatic exposure disabled...')

        # Set exposure time manually; exposure time recorded in microseconds
        #
        # *** NOTES ***
        # Notice that the node is checked for availability and writability
        # prior to the setting of the node. In QuickSpin, availability and
        # writability are ensured by checking the access mode.
        #
        # Further, it is ensured that the desired exposure time does not exceed
        # the maximum. Exposure time is counted in microseconds - this can be
        # found out either by retrieving the unit with the GetUnit() method or
        # by checking SpinView.

        if self.cam.ExposureTime.GetAccessMode() != PySpin.RW:
            info('Unable to set exposure time. Aborting...')

        # Ensure desired exposure time does not exceed the maximum
#        exposure_time_to_set = 500000.0
        self.expTime = min(self.cam.ExposureTime.GetMax(), exposureTime)
        info('exposure time(us) put for setting ='+str(exposureTime))
        self.cam.ExposureTime.SetValue(self.expTime)
        info('Shutter time set to %s us...\n' % self.expTime) 
        return self.expTime
#        self.expTime = expTime*1.e-03
    
    def setAOI(self,region):
        """Sets the camera region of interest.
        
        self.region stores [top, bottom, left, right], while FLIR camera
        needs offsetX, offsetY, width and height( camRegion)
        Origin of the FLIR coordinate system is top-left
        @param region: region of interest in pixels
        @type region: 4-tuple Int list or numpy array"""
        
        offsetX = region[2]
        offsetY = region[0]
        width =  region[3] - region[2]+1
        height = region[1] - region[0]+1
        
        camRegion = [offsetX, offsetY, width, height]
#            self.region = N.array((camRegion[1], camRegion[3]+camRegion[1], camRegion[0], camRegion[2] + camRegion[0]), dtype = N.int)
        offsetX = camRegion[0]
        offsetY = camRegion[1]
        self.width = camRegion[2]
        self.height = camRegion[3]

        # *** NOTES ***
        # Other nodes, such as those corresponding to image width and height,
        # might have an increment other than 1. In these cases, it can be
        # important to check that the desired value is a multiple of the
        # increment. However, as these values are being set to the maximum,
        # there is no reason to check against the increment.
        node_width = PySpin.CIntegerPtr(self.nodemap.GetNode('Width'))
        info('width can be multiples of %i...' % node_width.GetInc())
        if PySpin.IsAvailable(node_width) and PySpin.IsWritable(node_width):
            node_width.SetValue(self.width)
            info('Width set to %i...' % node_width.GetValue() )
        else:
            info('Width not available...')

        # *** NOTES ***
        # A maximum is retrieved with the method GetMax(). A node's minimum and
        # maximum should always be a multiple of its increment.
        node_height = PySpin.CIntegerPtr(self.nodemap.GetNode('Height'))
        info('height can be multiples of %i...' % node_width.GetInc())
        if PySpin.IsAvailable(node_height) and PySpin.IsWritable(node_height):
            node_height.SetValue(self.height)
            info('Height set to %i...' % node_height.GetValue())
        else:
            info('Height not available...')

        # *** NOTES ***
        # Numeric nodes have both a minimum and maximum. A minimum is retrieved
        # with the method GetMin(). Sometimes it can be important to check
        # minimums to ensure that your desired value is within range.
        node_offset_x = PySpin.CIntegerPtr(self.nodemap.GetNode('OffsetX'))
        if PySpin.IsAvailable(node_offset_x) and PySpin.IsWritable(node_offset_x):
            node_offset_x.SetValue(offsetX)
            info('Offset X set to %i...' % offsetX)
        else:
            info('Offset X not available...')
            
#        if self.cam.OffsetX.GetAccessMode() == PySpin.RW:
#            self.cam.OffsetX.SetValue(self.cam.OffsetX.GetMin())
#            self.cam.OffsetX.SetValue(offsetX)
        # *** NOTES ***
        # It is often desirable to check the increment as well. The increment
        # is a number of which a desired value must be a multiple of. Certain
        # nodes, such as those corresponding to offsets X and Y, have an
        # increment of 1, which basically means that any value within range
        # is appropriate. The increment is retrieved with the method GetInc().
        node_offset_y = PySpin.CIntegerPtr(self.nodemap.GetNode('OffsetY'))
        if PySpin.IsAvailable(node_offset_y) and PySpin.IsWritable(node_offset_y):
            node_offset_y.SetValue(offsetY)
            info('Offset Y set to %i...' % offsetY)
        else:
            info('Offset Y not available...')
            
    def setBinningValues(self):
        """
        Sets the binning values for the camera.
        """
        try:    
            # Get binning horizontal node
            node_binning_h = PySpin.CIntegerPtr(self.nodemap.GetNode('BinningHorizontal'))
            if PySpin.IsAvailable(node_binning_h) and PySpin.IsWritable(node_binning_h):
                node_binning_h.SetValue(self.binning[0])
                info('Binning Horizontal set to %i...' % node_binning_h.GetValue())
            else:
                info('Binning Horizontal not available...')
    
            # Get binning vertical node
            node_binning_v = PySpin.CIntegerPtr(self.nodemap.GetNode('BinningVertical'))
            if PySpin.IsAvailable(node_binning_v) and PySpin.IsWritable(node_binning_v):
                node_binning_v.SetValue(self.binning[1])
                info('Binning Vertical set to %i...' % node_binning_v.GetValue())
            else:
                info('Binning Vertical not available...')
    
        except PySpin.SpinnakerException as ex:
            info("Error: ", ex)
            
    def setBinningMode(self):
        """
        Configures the camera to use Average binning or Sum binning.
        Not possible to select with flir grasshopper3
        """
        try:
            node_binning_mode = PySpin.CEnumerationPtr(self.nodemap.GetNode('BinningControl'))
            
            for entry in node_binning_mode.GetEntries():
                entry_name = PySpin.CEnumEntryPtr(entry).GetSymbolic()
                info('Available binning mode:' + str(entry_name))
                    
            binning_mode_entry = PySpin.CEnumEntryPtr(node_binning_mode.GetEntryByName('Additive'))

            node_binning_mode.SetIntValue(binning_mode_entry.GetValue())
#            info('Binning mode set to Average')
    
        except PySpin.SpinnakerException as ex:
            info("Error:", ex)
        
    def getBinning(self):
        """
        NOT USED BY THE GRASSHOPPER3
        
        Reads the current binning factor from the camera.
        
        @return: binning factor
        @rtype: Int"""
        info('Get binning is not implemented for this camera type')
    
    def setParams(self, expTime, region, binning, acquisitionMode):
        """Set acquisition parameters.
        
        In continious mode, acquisition of images is started 
        automatically. Method acquireFrame() must not be called.
        @param expTime: exposition time in seconds
        @type expTime: Float
        @param region: region of interest in pixels
        @type region: 4-tuple Int list or numpy array
        @param binning: hardware binning in pixels
        @type binning: 2-tuple Int list or numpy array
        @param acquisitionMode: camera mode"""
        
        if not self.opened:
            warning('FLIRCam: Warning, ' + \
                'trying to set parameters of a ' + \
                'non-open camera')
            return
        
        # Need to stop acquisition. Otherwise an error occurs!
        if self.acqStarted:
            self.cam.EndAcquisition()
        self.setMode(acquisitionMode=1)
        self.setExposureTime(expTime)
        self.setBinning()
        self.setAOI(region)
        self.startAcquisition()
    
    def setBitDepth(self, depth='Mono16'):
        """
        Changes pixel depth. 
        Pixel depth between 6 and 16 possible (default 12). 
        Camera output values are of int16 type in any case.
        """
        self.node_pixel_format = PySpin.CEnumerationPtr(self.nodemap.GetNode('PixelFormat'))
        
        node_pixel_format_entry = PySpin.CEnumEntryPtr(self.node_pixel_format.GetEntryByName(depth))
        if PySpin.IsAvailable(node_pixel_format_entry) and PySpin.IsReadable(node_pixel_format_entry):
            pixel_format_entry = node_pixel_format_entry.GetValue()
            self.node_pixel_format.SetIntValue(pixel_format_entry)
            info('Pixel format set to %s...' % self.node_pixel_format.GetCurrentEntry().GetSymbolic())
    
    def getAllowedCameraRegion(self, region):
        """
        FLIR Camera restrictions unkown.
        """
        # return the chipsize?
        return N.asarray(region, dtype = int)
    
    def getBitDepth(self):
        """
        Returns current camera pixel depth.
        """
        return self.node_pixel_format.GetCurrentEntry().GetSymbolic()
    
    def getFrameSizeFromCamera(self):
        """Reads the current frame size from camera firmware.
        
        @param return: frame size (height, width)
        @type return: 2-tuple"""
        return (self.height, self.width)
    
    def setFrameRate(self, frameRate):

        # Enable automatic frame rate adjustment
        framerate_enable_node = PySpin.CBooleanPtr(self.nodemap.GetNode("AcquisitionFrameRateEnable"))
        if not PySpin.IsAvailable(framerate_enable_node) or not PySpin.IsWritable(framerate_enable_node):
            print("Unable to enable frame rate adjustment. Aborting...")

        framerate_enable_node.SetValue(False)
        # Set the acquisition frame rate to 'frameRate' fps
        framerate_node = PySpin.CFloatPtr(self.nodemap.GetNode("AcquisitionFrameRate"))
        if not PySpin.IsAvailable(framerate_node) or not PySpin.IsWritable(framerate_node):
            print("Unable to set frame rate. Aborting...")

        frameRate = framerate_node.SetValue(frameRate)
        info('Acquisition Frame Rate is set to %s ...\n' % frameRate)
#        return frameRate
    
    def checkAcquisitionReady(self):
        """
        !!!DEPRECATED!!!
        Now using _SingleCallbackFunction.
        Only works for Cameras able to do Eventhandling.
        
        Check if a frame is acquired and read out.
        
        This method will return True if the camera is in the
        'readout_complete'-state.
        
        Simply runs an infinite loop to check for the trigger register
        that is reset to 0 if the acquisition of an image has finished.
        
        Leads to problems and 'Timeout-Errors'. Probably the registerReading occurs
        to often/fast and the regiserReadout returns a the timeout-error. Not 100% sure
        about that.
        """
        if not self.opened:
            warning('FLIRCam: Warning, ' + \
                'trying to get a frame from a ' + \
                'non-open camera')
            sleep(Settings.Managers.standardSleepTime)
            return False
        
        software_trigger = 0x62C
        while True:
            reg_val = self.cam.readRegister(software_trigger)
            if not reg_val:
                break
        
        if not reg_val:
            self.acquisitionReady = True
            self.acquisitionReadyEvent.set()
            #info('{}'.format(clock()))
            return True
        else:
            return False
    
    def acquireFrame(self):
        """Start acquisition.
        
        This method will start the acquisition of one frame and is meant
        to be used in sequential camera mode. It will return 
        immediately.
        In continuous-mode it just passes through to get to waitForAcquisition
        """
        #Camera.acquireFrame(self)
        
        # To measure the time from trigger to trigger -> MicPy delay
        # bottleneck for framerate.
        #info('trig:{}'.format(clock()-self.time))
        #self.time = clock()
        #info('Fire software trigger ... {}'.format(clock() - self.time))
        #self.time = clock()
##        self.lastFrame = self.currentFrame
##        self.cam.fireSoftwareTrigger()
##        self.acquisitionReady = False
        self.waitForAcquisition()
    
    def waitForAcquisition(self):
        '''
        If in sequentialmode waits for the acquisitionReadyEvent to be
        set by the _singleCallbackFunction that is executed on and
        EventExposureEnd.
        Otherwise we just read one frame from the camera-buffer.
        '''
        
        # If the camera does not support EventHandling(singleCallbackFuction)
        # We start a Thread that tests whether the acquisition is finished or not.
        # 
        
        #self.waitForAcquisitionThread = WaitForAcquisitionThread(self)
        #self.waitForAcquisitionThread.start()
        #info('waiting for acquisition ... {}'.format(clock() - self.time))
        #self.time = clock()
        if self.sequentialMode:
            self.acquisitionReadyEvent.wait()
            self._retrieveBuffer()
            self.acquisitionReadyEvent.clear()
        else:
            self._retrieveBuffer()

    def waitForAcquisitionSeries(self, timeout = 1000):
        """ Wait until all frames of a given Acquisition series are ready.
         
         For each single acquisition a timeout will be applied (see timeout in 
         WaitForAcquisitionSeriesThread)
         
         This method will call self.checkAcquisitionSeriesReady() in an extra thread.
                 
         @param timeout:        time to wait for each frame to be acquired in !! ms !!
         @type timeout:        float"""
        
        self.waitForAcquisitionSeriesThread = WaitForAcquisitionSeriesThread(self, timeout)
        info('in waitForAcquisitionSeries')
        self.waitForAcquisitionSeriesThread.start()
                
    def _retrieveBuffer(self):
        """
        Fetching the data from the camera buffer.
        Provides the right part of the buffer as self.frame.
        If camera runs in sequential mode, the buffer holds exactly
        one frame.
        The data format is an np.ndarray in 'uint8' format.
        So a 16bit PIXEL_FORMAT of 600x800 pixels will return a 1200x800 uint8 array.
        Therefore the conversion below. Right now it is working in little endian,
        compatible with the systems settings.
        """
        try:
            #info('Retrieving Buffer ... {}'.format(clock()- self.time))
            #self.time = clock()
            self.image = self.cam.GetNextImage(1000)
            image_data = self.image.GetNDArray()
            self.frame = image_data
#            info('image data shape:'+str(image_data.shape))
#            self.frame = image_data
            # Adapt to use the format specified
            # self.currentFrame = image.getFrameCount()
#            processor = PySpin.ImageProcessor()
#            self.frame = processor.Convert(self.frame, PySpin.PixelFormat_Mono16)
            # need the data to be in 'int16' dtype.
            # Info from Point Grey for storing 12bit values in 16bit:
            # The 12 relevant bits start at the highest value of the 
            # 16bit value. If we now have values with a 1 in the highest value
            # of the 12bit representation, this would give a negative sign when
            # converting to a signed int16 value. Therefore converting first to unsigned int16
            # dividing by 16 to shift the 16bit interpreted data by 4bits.
            # Then convert to signed integer. As now the first 4 bits should be zero
            # there is no problem with signs anymore.
            # There is probably a better way to shift the bits
#            self.frame = image_data.view('<u2')
            self.frame = (self.frame).astype('uint16')
#            self.frame = self.frame.reshape(-1, image.shape[1])
#            self.setAcquisitionTime()
        except PySpin.SpinnakerException as ex:
            shape = self.getFrameSizeFromCamera()
            self.frame = N.zeros(shape, dtype = 'uint16')
            info('Error: %s' % ex)
            #info('LastFrame: %d, currentFrame: %d' % self.lastFrame, self.currentFrame)
            #self.setUserFunctionAfterReadoutOnce(self.printFrameCount)
        
    def returnCurrentFrame(self):
        return self.frame
        
    def getData(self):
        '''
        Return the current frame.
        Is used by the camera manager without calling
        acquireFrame. Gives a problem in sequential mode as no
        trigger is send to the camera. Therefore cannot retrieveBuffer
        in this function. Shifted to _retrieveBuffer function.
        '''
        try:
            #info('Retrieving Buffer ... {}'.format(clock()- self.time))
            #self.time = clock()
            self.image = self.cam.GetNextImage(1000)
            newImage = self.image.GetNDArray()
            self.frame = newImage
            # Adapt to use the format specified
            # self.currentFrame = image.getFrameCount()
#            processor = PySpin.ImageProcessor()
#            self.frame = processor.Convert(self.frame, PySpin.PixelFormat_Mono16)
            # need the data to be in 'int16' dtype.
            # Info from Point Grey for storing 12bit values in 16bit:
            # The 12 relevant bits start at the highest value of the 
            # 16bit value. If we now have values with a 1 in the highest value
            # of the 12bit representation, this would give a negative sign when
            # converting to a signed int16 value. Therefore converting first to unsigned int16
            # dividing by 16 to shift the 16bit interpreted data by 4bits.
            # Then convert to signed integer. As now the first 4 bits should be zero
            # there is no problem with signs anymore.
            # There is probably a better way to shift the bits
            
#            self.frame = newImage.getData().view('<u2')
            self.frame = (self.frame).astype('uint16')
#            self.frame = self.frame.reshape(-1, image.getCols())
#            self.setAcquisitionTime()
        except PySpin.SpinnakerException as ex:
            shape = self.getFrameSizeFromCamera()
            self.frame = N.zeros(shape, dtype = 'uint16')
            info('Error: %s' % ex)
        return self.frame.copy()
    
    def setMode(self, acquisitionMode):
        """Sets the camera mode. If sequentialMode is True, single images are
        acquired. If False, images are acquired continuously.
        Annotation:
        Sequential mode sets the camera to trigger mode. Awaiting a software trigger from
        self.aquireFrame.
        ContinuousMode acquires continuously frames and goes by default to DROP_FRAMES mode.
        
        DROP_FRAMES: Always grab the newest image in the buffer. Older images are dropped.
        BUFFER_FRAMES: Images accumulate in the buffer. Always the oldest image is grabbed.  
        """
        node_acquisition_mode = PySpin.CEnumerationPtr(self.nodemap.GetNode('AcquisitionMode'))
            
        if acquisitionMode==0: # change to sequentialMode    
            # Retrieve entry node from enumeration node
            node_acquisition_mode_singleFrame = node_acquisition_mode.GetEntryByName('SingleFrame')
            # Retrieve integer value from entry node
            acquisition_mode_singleFrame = node_acquisition_mode_singleFrame.GetValue()
            # Set integer value from entry node as new value of enumeration node
            node_acquisition_mode.SetIntValue(acquisition_mode_singleFrame)
                
            info('Camera set to sequential mode!')
            
        elif acquisitionMode==1: # change to continuous
            # Retrieve entry node from enumeration node
            node_acquisition_mode_continuous = node_acquisition_mode.GetEntryByName('Continuous')
            # Retrieve integer value from entry node
            acquisition_mode_continuous = node_acquisition_mode_continuous.GetValue()
            # Set integer value from entry node as new value of enumeration node
            node_acquisition_mode.SetIntValue(acquisition_mode_continuous)
            
            info('Camera set to continuous mode!')
        
        elif acquisitionMode==2: # change to multi-frame
            # Retrieve entry node from enumeration node
            node_acquisition_mode_multiFrame = node_acquisition_mode.GetEntryByName('MultiFrame')
            # Retrieve integer value from entry node
            acquisition_mode_multiFrame = node_acquisition_mode_multiFrame.GetValue()
            # Set integer value from entry node as new value of enumeration node
            node_acquisition_mode.SetIntValue(acquisition_mode_multiFrame)
            
            info('Camera set to multiFrame mode!')
            
    def setMultiFrameParams(self, frameNum, scanTime):
#        info('Scan time is equal to %s ...\n' % scanTime)
#        frameRate = self.setFrameRate()
#        timePeriod = int(1.0/frameRate)
#        info('Time Period set to %s ...\n' % timePeriod)
#        frameNum = int(scanTime / timePeriod)
#        self.cam.AcquisitionFrameCount.SetValue(frameNum)
#        info('Acquisition Frame Count set to %s ...\n' % frameNum) 
        self.cam.AcquisitionFrameCount.SetValue(frameNum)
        info('Acquisition Frame Count set to %s ...\n' % frameNum) 
        
        timePeriod = scanTime/frameNum
        frameRate = int(1.0/timePeriod)
        info('Try setting Frame Rate to %s ...\n' % frameRate) 
        self.setFrameRate(frameRate)
        
    def printBuildInfo(self):
        """
        
        """
        system = PySpin.System.GetInstance()
    
        # Get current library version
        version = system.GetLibraryVersion()
        info('Library version: %d.%d.%d.%d' % (version.major, version.minor, version.type, version.build))

    def printCameraInfo(self):
        """ This function prints the device information of the camera from the transport
    layer; please see NodeMapInfo example for more in-depth comments on printing
    device information from the nodemap.

    :param cam: Camera to get device information from.
    :type cam: CameraPtr"""

        info('*** DEVICE INFORMATION ***\n')

        node_device_information = PySpin.CCategoryPtr(self.nodemapTL.GetNode('DeviceInformation'))

        if PySpin.IsAvailable(node_device_information) and PySpin.IsReadable(node_device_information):
            features = node_device_information.GetFeatures()
            for feature in features:
                node_feature = PySpin.CValuePtr(feature)
                info('%s: %s' % (node_feature.GetName(),
                                  node_feature.ToString() if PySpin.IsReadable(node_feature) else 'Node not readable'))

        else:
            info('Device control information not available.')
    
    def getProperty(self, cam_property):
        '''
        returns a PyCapture2.Property Object
        It has the CamPropertyParameters parameters
        '''
        return self.cam.getProperty(self.CamProperties[cam_property])
    
    def setProperty(self, cam_property, param, value):
        '''
        param has to be from CamPropertyParams
        most often it is absValue
        example: self.cam.setProperty( 'AUTO_EXPOSURE', 'autoManualMode', 0); Disable the AUTO mode of the AUTO_EXPOSURE.
        '''
        
        assert cam_property in self.CamProperties, 'No valid property.Check self.CamProperties'
        assert param in self.CamPropertyParams, 'No valid parameter of the given property {}. Check self.CamPropertyParams.'.format(cam_property)
        
        
        settings = {'type' : self.CamProperties[cam_property],
                    param : value}
        
        self.cam.setProperty(**settings)
    
    def setBufferHandling(self):
        
        sNodemap = self.cam.GetTLStreamNodeMap()
 
        # Change buffer handling mode to NewestOnly
        node_bufferhandling_mode = PySpin.CEnumerationPtr(sNodemap.GetNode('StreamBufferHandlingMode'))
        if not PySpin.IsAvailable(node_bufferhandling_mode) or not PySpin.IsWritable(node_bufferhandling_mode):
            info('Unable to set stream buffer handling mode.. Aborting...')
        
        # Retrieve entry node from enumeration node
#        node_newestonly = node_bufferhandling_mode.GetEntryByName('NewestOnly')
        node_chooseBufferMode = node_bufferhandling_mode.GetEntryByName('OldestFirst') # or Newest First
        if not PySpin.IsAvailable(node_chooseBufferMode) or not PySpin.IsReadable(node_chooseBufferMode):
            info('Unable to set stream buffer handling mode.. Aborting...')
        
        # Retrieve integer value from entry node
        node_BufferMode = node_chooseBufferMode.GetValue()
        #    print('node_newestonly_mode='+str(node_newestonly_mode))
        # Set integer value from entry node as new value of enumeration node
        node_bufferhandling_mode.SetIntValue(node_BufferMode)
        
    def startAcquisition(self):
        '''
        Starts the acquisition. 
        Camera always running in continuous mode.
        '''
        self.cam.BeginAcquisition()

    def stopAcquisition(self, deInit=True):
        '''
        stops the acquisition
        '''
        if self.opened:
            self.image.Release()
            self.cam.EndAcquisition()
            if deInit:
                self.cam.DeInit()
#               del self.cam
    
        # Clear camera list before releasing system
            self.cam_list.Clear()
            # Deinitialize camera
            
#            self.cam_system.ReleaseInstance()
        else:
            info('Camera is not opened. Can not stop acquisition.')
        return
    
    def printFrameCount(self):
        info('FrameCount: %d' %self.currentFrame)
        
    def setEnumValue(self, node_name, entry_name):
        node_to_set = PySpin.CEnumerationPtr(self.nodemap.GetNode(node_name))
        entry_to_set = node_to_set.GetEntryByName(entry_name)
        entry_value = entry_to_set.GetValue()
        node_to_set.SetIntValue(entry_value)
    def setTriggerOn(self):
        """
        This function configures the camera to use a trigger. First, trigger mode is
        set to off in order to select the trigger source. Once the trigger source
        has been selected, trigger mode is then enabled, which has the camera
        capture only a single image upon the execution of the chosen trigger.

         :param cam: Camera to configure trigger for.
         :type cam: CameraPtr
        """
        
        if self.chosenTrigger == 'software':
            info('Software trigger chosen ...')
        elif self.chosenTrigger == 'hardware':
            info('Hardware trigger chosen ...')

        # Ensure trigger mode off
        # The trigger must be disabled in order to configure whether the source
        # is software or hardware.

        self.setEnumValue("TriggerMode", "Off")

        info('Trigger mode disabled...')

        # Set TriggerSelector to FrameStart
        # For this example, the trigger selector should be set to frame start.
        # This is the default for most cameras.
        self.setEnumValue("TriggerSelector", "FrameStart")

        info('Trigger selector set to frame start...')
        
        if self.chosenTrigger == 'software':
            self.setEnumValue("TriggerMode", "On")
            info('Trigger mode turned back on...')
            
            self.setEnumValue("TriggerSource", "Software")
            info('Trigger source set to software...')

        elif self.chosenTrigger == 'hardware':
            self.setEnumValue("TriggerMode", "On")
            info('Trigger mode turned back on...')
            self.setEnumValue("TriggerSource", "Line3")
            self.setEnumValue("TriggerActivation", "RisingEdge")
            self.setEnumValue("TriggerOverlap","ReadOut")
#            self.setEnumValue("LineSelector", "Line3")
#            self.setEnumValue("LineMode", "Trigger")
            info('Trigger source set to hardware...')
            
    def grabImageOnTrigger(self):
        """
        This function acquires an image by executing the trigger node.

        :param cam: Camera to acquire images from.
        :param nodemap: Device nodemap.
        :type cam: CameraPtr
        :type nodemap: INodeMap
        """
        # Use trigger to capture image
        # what might not be immediately apparent is that there is not a
        # continuous stream of images being captured; in other examples that
        # acquire images, the camera captures a continuous stream of images.
        # When an image is retrieved, it is plucked from the stream.
        
        if self.chosenTrigger == 'software':
            
            # Execute software trigger
            node_softwaretrigger_cmd = PySpin.CCommandPtr(self.nodemap.GetNode('TriggerSoftware'))
            return node_softwaretrigger_cmd
#            node_softwaretrigger_cmd.Execute()

        elif self.chosenTrigger == 'hardware':
            info('Use the hardware to trigger image acquisition.')
                
    def setTriggerOff(self):
        """
        This function returns the camera to a normal state by turning off trigger mode.

        :param nodemap: Transport layer device nodemap.
        :type nodemap: INodeMap
        """
        self.setEnumValue("TriggerMode", "Off")
        
    def acquireToSaveFrames(self,frame_index):
        """
        This function acquires and saves 10 images from a device.
        Please see Acquisition example for more in-depth comments on acquiring images.

        :param cam: Camera to acquire images from.
        :param nodemap: Device nodemap.
        :param nodemap_tldevice: Transport layer device nodemap.
        :type cam: CameraPtr
        :type nodemap: INodeMap
        :type nodemap_tldevice: INodeMap
        """
            # Create ImageProcessor instance for post processing images
        # processor = PySpin.ImageProcessor()

            # Set default image processor color processing method
            # *** NOTES ***
            # By default, if no specific color processing algorithm is set, the image
            # processor will default to NEAREST_NEIGHBOR method.
        # processor.SetColorProcessing(PySpin.HQ_LINEAR)


        #  Retrieve the next image from the trigger
        self.grabImageOnTrigger()

            #  Retrieve next received image
        # frame = self.cam.GetNextImage(1000) # asking the camera to wait for up to 1000 milliseconds (or 1 second) 
                                            # for an image to become available in the buffer.
        frame = self.image
            #  *** NOTES ***
            #  Images can be converted between pixel formats by using
            #  the appropriate enumeration value. Unlike the original
            #  image, the converted one does not need to be released as
            #  it does not affect the camera buffer.
            #
            #  When converting images, color processing algorithm is an
            #  optional parameter.
        processor = PySpin.ImageProcessor()
        frame_converted = processor.Convert(frame, PySpin.PixelFormat_Mono16)

        filename = 'Trigger-%d.jpg' % frame_index

            # Save image
            #
            #  *** NOTES ***
            #  The standard practice of the examples is to use device
            #  serial numbers to keep images of one device from
            #  overwriting those of another.
        frame_converted.Save(filename)
        info('Frame %d saved at %s\n' % (frame_index, filename))

            #  Release image
            #
            #  *** NOTES ***
            #  Images retrieved directly from the camera (i.e. non-converted
            #  images) need to be released in order to keep from filling the
            #  buffer.
        # frame.Release()
        
    def WriteAndSaveFLIR4DStack(self, index_scan_x, index_scan_y, num_scan_x, num_scan_y):
        # Create an HDF5 file and open it in write mode
        self.generateWorkingDirectoryByDate()

        # Get the current time
        current_time = strftime("%H-%M-%S", localtime())
        filename = "Flir_stack_" + current_time + ".h5"        
        
        height = self.cam.getFrameSizeFromCamera()[0]
        width = self.cam.getFrameSizeFromCamera()[1]
        
#        with h5py.File(filename, 'w') as f:
#
#            # Create a 4D dataset to store the 2D image stack
#            dataSet4D = f.create_dataset('stack', shape=(num_scan_x, height, width, num_scan_y), dtype='u2')
#            
#            self.setTriggerOn()
#            # Trigger the camera to acquire a frame
#            self.grabImageOnTrigger()
#    
#            # Retrieve image data
#            image_result = self.cam.GetNextImage(1000)
#            frame2D = image_result.GetNDArray()
#            
#            # Add the 2D stack to the 4D stack dataset
#            dataSet4D[index_scan_x, :, :, index_scan_y] = frame2D
                
    def generateWorkingDirectoryByDate(self):
        """Set the Working Directory to a folder named with the 
        current date. If this folder does not exist such a folder
        is created.
        
        @param parentPath: directory where the folder should be created
        /parent Path of existing Folder	
        @type parentPath: String"""

        year = str(localtime()[0])
        month = str(localtime()[1]).rjust(2, '0')
        day = str(localtime()[2]).rjust(2, '0')
        self.fullPath=self.parentPath + '/' +year + '.' +month + '.' + day
        if not os.path.isdir(self.fullPath):
            os.mkdir(self.fullPath)

        os.chdir(self.fullPath)

    def software_binning_average(self, image, bin_size=2):
        """
        Performs average binning on a grayscale image after capturing.
        Reason: Average binning is not possible in FLIR grasshopper3
        :param image: NumPy array of the image (H x W)
        :param bin_size: Binning factor (2 = 2x2, 4 = 4x4, etc.)
        :return: Binned image (smaller size, averaged pixels)
        """
        H, W = image.shape  # Get original dimensions
        new_H, new_W = H // bin_size, W // bin_size  # Compute new size
    
        # Reshape and compute mean over bin_size x bin_size blocks
        binned_image = image[:new_H * bin_size, :new_W * bin_size].reshape(new_H, bin_size, new_W, bin_size).mean(axis=(1, 3))
    
        return binned_image

        
    def _getData(self, timeout):
        """Gets the data from the latest acquired image and returns
        a copy of that frame."""
#        info('in _getData')
        #AOI can only be set to specific values which are defined in self.regionCam
        self.frame=self.cam.GetNextImage(timeout)
        frame_copy = self.frame.GetNDArray().astype('uint16') # .copy()
        self.frame.Release()
        return frame_copy
        
    def checkAcquisitionSeriesReady(self, timeout = 3000):
        """ Waits till frame is acquired and stores in self.frameBuffer
         
        @param timeout: Timeout for waiting till next frame is acquired. It should be larger than
                        the time to acquire one frame in a measurement procedure.
                         
        @type timeout:    int"""
        info('in checkAcquisitionSeriesReady')
        info(N.shape(self._getData(timeout)))
        info(self.currentFlirBuffer , self.numFlirBuffers)
        while self.currentFlirBuffer < self.numFlirBuffers - 1:
            
            self.flirFrameBuffer.append(self._getData(timeout))
            self.currentFlirBuffer += 1
#            if self.currentFlirBuffer == self.numFlirBuffers:
#            self.acquisitionReadyEvent.set()
            
            
    def getDataFromSeries(self, frameNo):
        """ Provides the right part of the buffer as self.frame and 
        returns a copy.
        
        If the desired frame was not read yet it returns None!
        
        @param frameNo:    frameNumber to be returned
        @type frameNo:    int        
        """
        
        if frameNo >= self.currentFlirBuffer:
#            info(frameNo, self.currentFlirBuffer)
            return None 
        try:
            item = self.flirFrameBuffer.pop(0)
            # Process the item
        except IndexError:
            # Handle the exception, e.g., log the error or take alternative action
            print("flirFrameBuffer is empty. No item to pop.")
        return item
            
            
class WaitForAcquisitionSeriesThread(threading.Thread):
    def __init__(self, camera, timeout = 10000):
        threading.Thread.__init__(self)
        self.camera = camera
        self.timeout = timeout
    
    def run(self):
        info('in WaitForAcquisitionSeriesThread class')
        self.camera.checkAcquisitionSeriesReady(self.timeout)            
        
#class WaitForAcquisitionThread(threading.Thread):
#    '''
#    Might not be used if working with callBackFunction on ExposureEndEvent.
#    Only neede for cameras that do not support callbacks and EventHandling.
#    '''
#    def __init__(self, camera, timeout = 10000):
#        threading.Thread.__init__(self)
#        self.camera = camera
#        self.timeout = timeout
#        
#    def run(self):
#        self.camera.checkAcquisitionReady() 