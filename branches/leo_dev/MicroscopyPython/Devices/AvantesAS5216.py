import MicroscopyPython as M
import ctypes as C
import MicroscopyPython.Settings as Settings
import MicroscopyPython.Definitions as Definitions
from MicroscopyPython.Utilities import log                      #sollte raus koennen
from MicroscopyPython.Core import autoLog, info, warning, atExit
import threading
from time import sleep, clock

settings = Settings.Devices.AvantesAS5216.PfmEMBL
dllpath = Settings.Devices.AvantesAS5216.PfmEMBL.dllpath
#avdll = C.windll.LoadLibrary(dllpath)


class AvsIdentityType(C.Structure):
    _pack_ = 1
    _fields_ = [ \
        ('m_aSearialID', C.c_char * 10), \
        ('m_aUserFriendlyId', C.c_char * 64), \
        ('DeviceStatus', C.c_ubyte)]
                        
class DarkCorrectionType(C.Structure):
    _pack_ = 1
    _fields_ = [ \
        ('m_Enable', C.c_ubyte), \
        ('m_ForgetPercentage', C.c_ubyte)]
            
class SmoothingType(C.Structure):
    _pack_ = 1    
    _fields_ = [ \
        ('m_SmoothPix', C.c_ushort), \
        ('m_SmoothModel', C.c_ubyte)]


class TriggerType(C.Structure):
    _pack_ = 1
    _fields_ = [ \
        ('m_Mode', C.c_ubyte), \
        ('m_Source', C.c_ubyte), \
        ('m_SourceType', C.c_ubyte)] 

class ControlSettingsType(C.Structure):
    _pack_ = 1
    _fields_ = [ \
        ('m_StrobeControl', C.c_ushort), \
        ('m_LaserDelay', C.c_uint), \
        ('m_LaserWidth', C.c_uint), \
        ('m_LaserWaveLength', C.c_float), \
        ('m_StoreToRam', C.c_ushort)] 

class MeasConfigType(C.Structure):
    _pack_ = 1
    _fields_= [ \
        ('m_StartPixel', C.c_ushort), \
        ('m_StopPixel', C.c_ushort), \
        ('m_IntegrationTime', C.c_float), \
        ('m_IntegrationDelay', C.c_uint), \
        ('m_NrAverages', C.c_uint), \
        ('m_CorDynDark', DarkCorrectionType), \
        ('m_Smoothing', SmoothingType), \
        ('m_SaturationDetection', C.c_ubyte), \
        ('m_Trigger', TriggerType), \
        ('m_Control', ControlSettingsType)]

class AvantesAS5216:
    def __init__(self, settings):
        
        self.definitions = Definitions.AvantesAS5216
        self.settings = settings
        self.dllpath = self.settings.dllpath
        self.opened = False
        self.activated = False      
          
    # Variables used in open()
        self.handle = 0
        self.hwnd = (C.c_uint * 1)()      
        self.deviceInfoListSize = C.c_uint(C.sizeof(AvsIdentityType))
        self.requiredDeviceInfoListSize = C.c_uint()
        self.deviceInfoList = AvsIdentityType()                           
        self.numberOfPixels = C.c_short()                      
        self.FPGAVersion = (C.c_char * 16)()                  
        self.firmwareVersion = (C.c_char * 16)()
        self.DLLVersion = (C.c_char * 16)()         
        self.lamdaRange = (C.c_double * 1 )()
        
    #Variables used in setParams 
        self.MeasConfig = MeasConfigType()
          
    #Variables needed for measurement
        self.numberOfMeasurements = 1
        self.spectrum = (C.c_double * self.numberOfPixels.value)()
        self.timeLabel = C.c_uint()

    #AcquisitionReadyThread
        self.acquisitionReadyEvent = threading.Event()
        self.acquisitionFailed = False

        try:
            self.dll = C.windll.LoadLibrary(self.dllpath)
        except OSError:
            self.dll = None
            info('Avantes AS5216 spectrometer: dll could not be opened')



    def open(self):
        ''''Opens spectrometer communication, gets necessary information  
        (deviceHandle, nrOfPixels..) and sets standard parameters to prepare 
        a measurement'''
        
        if self.opened:
            info('Avantes AS5216 spectrometer: Warning, ' + \
                'trying to open an open device')
            return
    
        port = 0            # choosse port(USB)
        
        self._errCheck(self.dll.AVS_Init(C.c_short(port)))
        
        
        #Get NrOfDevices
        self.numberOfDevices = self._errCheck(self.dll.AVS_GetNrOfDevices())
        #Get DeviceInfoList and its size
        self.getDeviceInfoList()
        #Activation of the Spectrometer
        self.activate()
        #Regster Device ...somehow with window handle
        self.register()
        #Get NrOffPixels
        self.getNumberOfPixels()
        #Get Lambdarange
        self.getLambdaRange()
        #Get VersionInfo
        self.getVersionInfo()
        #Set params
        self.setParams()
        #Prepare measurements
        self.prepareMeasure()

        self.opened = True
        
    def setHighRes(self, HighRes = True):
        '''Sets the spectrometers resolution to 14 and 16 bit respectively.
        
        @param HighRes: If True, 16 bit
                        If Flase, 14 bit'''
        self.dll.AVS_UseHighResAdc(self.handle,HighRes)
        
    def setParams(self, startPixel = 0, stopPixel = 1750, intTime = 10, \
            numberOfAveragings = 1, smoothingPixels = 3):
        
        self.setStartStopPixel(startPixel, stopPixel)
        self.setIntegrationTime(intTime)
        self.setIntegrationDelay()
        self.setAveraging(numberOfAveragings)
        self.setSaturationDetection()
        self.setDynamicDark()
        self.setSmoothing(smoothingPixels)
        self.setTrigger()    

    def prepareMeasure(self):
        self._errCheck(self.dll.AVS_PrepareMeasure( \
            self.handle, C.byref(self.MeasConfig)))

    def measure(self, numberOfMeasurements = -1):
        self.waitForAcquisitionThread = WaitForAcquisitionThread(self)
        self.waitForAcquisitionThread.start()
        self.numberOfMeasurements = numberOfMeasurements
        self._errCheck(self.dll.AVS_Measure(self.handle, self.hwnd, C.c_short(self.numberOfMeasurements)))
  
    def _measure(self, numberOfMeasurements = -1):
        '''No ErrorCheck performed'''
        self.waitForAcquisitionThread = WaitForAcquisitionThread(self)
        self.waitForAcquisitionThread.start()
        self.numberOfMeasurements = numberOfMeasurements
        self.dll.AVS_Measure(self.handle, self.hwnd, C.c_short(self.numberOfMeasurements))

    def stopMeasure(self):
        self._errCheck(self.dll.AVS_StopMeasure(self.handle))

    def pollScan(self):
        '''No Error check as return value is used for checking (polling)
        whether data is ready for being grabed
        returnValue = 0 : No data available
        returnValue = 1 : Data available'''
        
        return self.dll.AVS_PollScan(self.handle)
        
    def getData(self):
        self.acquisitionReadyEvent.wait()
        self.spectrum = (C.c_double * self.numberOfPixels.value)()
        self.dll.AVS_GetScopeData(self.handle, C.byref(self.timeLabel), self.spectrum)
        self.acquisitionReadyEvent.clear()

    def close(self):
        if not self.opened:
            info('Avantes AS5216 spectrometer: Warning, ' + \
                'trying to close non-open device')
            return
        self.deactivate()
        self._errCheck(self.dll.AVS_Done())
        self.opened = False

    def _errCheck(self, returnValue):
        """Processes the return value of a called spectrometer  method. If 
        an error occurs, the error code is translated to its 
        description.
    
        @param returnValue: Return value of a camera method.
        @type returnValue: C.c_long""" 
        
        if returnValue == 0:
            info('Done')
            return 
            
        if returnValue > 0:             ## some functions return values > 0
            return returnValue          ## that are further used, e.g. self.handle
                
        raise EnvironmentError, \
            self.definitions.errorCodes[returnValue]




#------------------  These following methods are included in open

    def getDeviceInfoList(self):
        """Get DeviceInfoList (DeviceStatus &ID) and its size
        INCLUDED IN OPEN()"""
        
        self._errCheck(self.dll.AVS_GetList(self.deviceInfoListSize, \
            C.byref(self.requiredDeviceInfoListSize), C.byref(self.deviceInfoList)))
        
    def activate(self):
        """Activation of the Spectrometer.
        INCLUDED IN OPEN()"""
        
        if self.activated:
            info('Avantes AS5216 spectrometer: Warning, ' + \
                'trying to activate an activated device.')
            return
        
        self.handle = self._errCheck( \
            self.dll.AVS_Activate(C.byref(self.deviceInfoList)))

        if not self.handle == 1000:
            self.activated = True

    def register(self):
        """Registers spec for windows messaging... Windows messaging is not used though!!
        INCLUDED IN OPEN()"""
        register= self.dll.AVS_Register
        register.restype = C.c_bool
        returnValue = register(self.hwnd)

  
    def getNumberOfPixels(self):
        """Reads number of available pixels from detector.
        INCLUDED IN OPEN()"""
        
        self._errCheck(self.dll.AVS_GetNumPixels( \
            self.handle, C.byref(self.numberOfPixels)))
        
        self.spectrum = (C.c_double * self.numberOfPixels.value)()

    def getLambdaRange(self):
        """Reads number of available pixels from detector.
        INCLUDED IN OPEN()"""
        
        self.lamdaRange = (C.c_double * self.numberOfPixels.value )()
        self._errCheck(self.dll.AVS_GetLambda(self.handle, self.lamdaRange))

    def getVersionInfo(self):
        """Reads out info about the FPGA and the dll.
        INCLUDED IN OPEN()"""
        
        self._errCheck(self.dll.AVS_GetVersionInfo(self.handle, \
        C.byref(self.FPGAVersion), C.byref(self.firmwareVersion), C.byref(self.DLLVersion)))
        

#-------------------------  The following methods are included in setParams!!


    def setStartStopPixel(self, startPixel = 0, stopPixel = 2047):
        """Values from 0 to 2047"""
        self.startPixel = startPixel
        self.stopPixel = stopPixel
        
        self.MeasConfig.m_StartPixel = startPixel
        self.MeasConfig.m_StopPixel = stopPixel
    
    def setIntegrationTime(self, integrationTime = 10):
        """Allowed values depend on spectrometer. For Avaspec 2048USB2 the minimum
        Int.time allowed is 1.05 ms
        
        @param integrationTime: integrationTime in ms.
        @type integration time: int."""
        
        self.integrationTime = integrationTime
        self.MeasConfig.m_IntegrationTime = integrationTime
        
    def setIntegrationDelay(self, delayTime = 0):
        """ default value = 0. Read manual for further insight."""
        
        self.MeasConfig.m_IntegrationDelay = delayTime
        
    def setAveraging(self, nrOfAverages = 1):
        """Number of Measurements that are averaged"""
        
        self.nrOfAverages = nrOfAverages
        self.MeasConfig.m_NrAverages = nrOfAverages
        
    def setSaturationDetection(self, satDet = 0):
        """enabling automated saturation detection. Allowed values: 0 & 1"""
        
        self.MeasConfig.m_SaturationDetection = satDet
        
    def setDynamicDark(self, enable = 1, percentage = 100):
        """Enable Dynamic Dark Correction.
        Percentage... still to check..!!!!    """
        
        self.MeasConfig.m_CorDynDark.m_Enable = enable
        self.MeasConfig.m_CorDynDark.m_ForgetPercentage = percentage
    
    def setSmoothing(self, nrOfPixels = 3):
        """ NrOfPixels used in both directions -> total number of smoothed Pixels
        = 2 * nrOfPixels + 1 """
        
        self.MeasConfig.m_Smoothing.m_SmoothPix = nrOfPixels
        
    def setTrigger(self):
        """ If triggering is needed this method will need to be programmed. 
        Standard triggering is: Mode:Software \ triggerSource:externalTrigger \
        sourceType: edgeTrigger    """
    
        pass
        
    def setControllSettings(self):
        """   Controlls things which are not needed USUALLY... 
        Storing to RAM is controlled by this Method!!  """

        
 #-------------------------  The following methods are included in close!!       
    
    def deactivate(self):
        if not self.activated:
            info('Avantes AS5216 spectrometer: Warning, ' + \
                'trying to deactivate an d eactivated device.')
            return
        
        deactivate = self.dll.AVS_Deactivate
        deactivate.restype = C.c_bool
        returnValue = deactivate(self.handle)
        
        if returnValue:
            self.activated = False
        else:
            info('Avantes AS5216 spectrometer: deactivation failed')        

   
    
    def checkAcquisitionReady(self):
        if self.pollScan() == 1:
            return True
        else:
            return False

        
class WaitForAcquisitionThread(threading.Thread):
    def __init__(self, spectrometer, timeout = 10):
        threading.Thread.__init__(self)
        self.spectrometer = spectrometer
        self.timeout = timeout
        self.sleepTime = 0.001
    
    def run(self):
        acquisitionFailed = True
        start = clock()
        while clock() < start + self.timeout:
            if self.spectrometer.checkAcquisitionReady():
                self.spectrometer.acquisitionReadyEvent.set()
                acquisitionFailed = False
                break
            sleep(self.sleepTime)
        if acquisitionFailed:
            self.stopMeasure()
            info('Spectrometer: Acquisition is aborted...')
        self.spectrometer.acquisitionFailed = acquisitionFailed
            
            
            
        