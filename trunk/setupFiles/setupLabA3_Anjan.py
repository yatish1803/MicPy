'''
Created on 11.10.2016

@author: LabA3
'''
# ***** setupLabA3.pyw *****

"""This file is a setup file for the PFM setup (RM). It sets up
 the elements of MicroscopyPython to control the hardware. ."""

import numpy as N
import pylab as P
import serial
import binascii

import MicroscopyPython as M
from MicroscopyPython import Displays, Microscopes, Positioners, Settings, wxGlade, Definitions, \
    Controllers, Devices, NIDAQmx,Holograms
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManagerBrightFluoDigitalSwitch
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import PFMwithLaserScanner
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.DataStructures.Convert import Igor
from MicroscopyPython.Core import info, warning,error

from MicroscopyPython.Devices.ETL import OptotuneEL1030C

from MicroscopyPython.Microscopes.LineConfocalMicroscope import LineConfocalMicroscope
from MicroscopyPython.Microscopes.ConfocalLightsheet import ConfocalMicroscopeImagePlane, ConfocalMicroscopeControler





StatisticManager=False
TemperatureSensor=False
TrajectoryController=False
Scanner= "digital"# ,"analog", "analogPower"
ScaledAquisition=True
NPFSM=True
CoboltLasers=False
OrcaFlash = True 
AxioCam = False
ETL = True
LineConfocal = False
ConfocalLightsheet =True

""" setup GUI """

from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow

M.application = MicPyWxApplication(shellPos = (2280, 578), shellSize = (640, 455))
gui = M.application

gui.logWindow = LogWindow(pos = (82, 837))
#----------------------------------------------------------------------------------

""" Data acquisition """

daq = NIDAQmx.nidaqDLL()

gui.shellWindow.todoOnClose.extend([ \
   lambda : scopeManager.setState('stop', updateGUI = False)])
#----------------------------------------------------------------------------------

""" Scope Manager """
from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager

scopeManager = ScopeManager(device = 2, \
   channels = (0, 1, 2, 3), \
   definitions = Definitions.NIDAQ.PCI6110, sampleRate = 10000, \
   numberOfSamples = 1000, offsetChannels=[-1,-1,0,1], outputDevice=2)


gui.scopeControlWindow = wxGlade.ScopeControlWindow( \
   scopeManager, pos = (2280, 0))

scopeManager.start()

scopeManager.addScopeWindow([0, 1, 2], (1680, 0), (600, 700), \
    'Scope - QPD x1 y1 z2')
scopeManager.addScopeWindow([3], (1680, 700), (600, 200), \
    'Scope - QPD z1')

#for window in scopeManager.scopeWindows:
#    window['window'].win.todoOnDrag = []

scopeManager.scopeWindows[0]['window'].setFontFactor(0.95)
scopeManager.scopeWindows[1]['window'].setFontFactor(1.75)
scopeManager.setRange(0,[-2,2])
scopeManager.setRange(1,[-2,2])
scopeManager.setRange(2,[-2,2])
scopeManager.setRange(3,[-2,2])
scopeManager.setTiming(finite=False)
scopeManager.setTiming(sampleRate=1000000,numberOfSamples=100000)
scopeManager.setTiming(autoAdjustDownsampling=True)
if ScaledAquisition:
    scopeManager.switchOnScaledAcquisition(on=True)
else:
    scopeManager.switchOnScaledAcquisition(on=False)
gui.scopeControlWindow.loggingModeRadioBox.SetSelection(2)
#----------------------------------------------------------------------------------

""" Camera """


""" AxioCam """
if AxioCam:    
    gui.cameraWindow = VTK2dWindow(pos = (0, 0), \
        size = (600, 500), title = 'AxioCam Brightfield / DIC ', statusBar = True)
    #gui.cameraWindow2 = VTK2dWindow(pos = (719, 0), \
        #size = (600, 500), title = 'AxioCam Fluorescence', statusBar = True)
    
    #gui.cameraWindow = Display.VTK2dWindow(pos = (82,0), \
    #    size = (600, 500), name = 'AxioCam - Camera Window', statusBar = True)
    
    from MicroscopyPython.Cameras.AxioCam import AxioCam
    cam1 = AxioCam(M.Settings.Cameras.AxioCam64, \
            
        10e-3, [20, 220, 40, 440], (1, 1), (True, True), True)
    #cam1.open()
    cam1.magnification = N.array([ -1.04166667e-07,  -1.03092784e-07])
    cam1.open()
    
    #digitalSwitchArray = NIDAQmx.DigitalSwitchArray( \
                #Settings.NIDAQmx.DigitalSwitchArray.LabA3)

    #cameraManager = CameraManagerBrightFluoDigitalSwitch(cam, \
        #[gui.cameraWindow, gui.cameraWindow2], \
        #digitalSwitchArray,
        #Settings.Managers.CameraManagerBrightFluoDigitalSwitch.LabA3)
    
    cameraManager = CameraManager(cam1, gui.cameraWindow)
    
    cameraManager._switchOnTodoItem('waitForAcquisition', False)
    cameraManager.start()
    #cameraManager.setShutter(on=True)
    cameraManager.showAxes()
    #cameraManager.showCenterCross(show=True, color=(0, 1, 1, 0.2))
    cameraManager.setContinuousAutoscale(True)
    cm = cameraManager
    #cameraManager.centerQuadrant(False)
    
    gui.cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
        pos = (1049, 0))
    gui.cameraControlWindow.SetTitle("AxioCam - Manager")
    #gui.cameraControlWindow.acquisitionModeRadioBox.Disable()
    
    #cameraManager.setState('off')
    #gui.cameraControlWindow.cameraOpenCheckBox.Set3StateValue(0)
    
    area = 0.75
    #camOffset=[-65.0,62.0]
    camOffset=[0.0,0.0]
    region = [((1.0 - area) / 2 ) * cam1.chipSize[0]-camOffset[0] , ((1.0 - area)/2 + area) * cam1.chipSize[0]-camOffset[0] \
                 , ((1.0 - area) / 2) * cam1.chipSize[1]-camOffset[1],  ((1.0 - area)/2 + area) * cam1.chipSize[1]-camOffset[1]]
    cameraManager.setRegion(region, waitForSuccess = False)
    #setting cross in center 
    gui.cameraWindow.generateCross(N.array([[cam1.chipSize[1]*area*0.5],[cam1.chipSize[0]*area*0.5]]) \
                                        , 50, 'cross', color=(0, 0, 150))
    
    gui.shellWindow.todoOnClose.extend([\
        lambda : cameraManager.setState('stop'),
        cam1.close,
        gui.cameraWindow.Close])
        #gui.cameraWindow2.Close])

'''end Axiocam part'''


""" Orca Flash Camera """
if OrcaFlash:
    from MicroscopyPython.Cameras.OrcaFlash import OrcaFlash
    from MicroscopyPython.wxGlade import CameraControlWindow
    
    cam = OrcaFlash(Settings.Cameras.OrcaFlashLabA3_confocal , \
                    expTime=10e-3, \
                    region = [0, 2047, 0, 2047], \
                    binning=(1,1), \
                    flipped = (True, False), objective='63x')
    cam.open()
    
    # if cam is water cooled make sure that water is flowing before turn on cam cooling 
    cam.turnSensorCoolerOn()
    
    digitalSwitchArray = NIDAQmx.DigitalSwitchArray( \
                Settings.NIDAQmx.DigitalSwitchArray.LabA3)
    
    gui.cameraWindow3 = VTK2dWindow(title='OrcaFlash', \
                                   statusBar=True, \
                                   pos = (0, 0), \
                                   size=cam.getFrameSize()/3)
    gui.cameraWindow4 = VTK2dWindow(title='OrcaFlash-Fluo', \
                                   statusBar=True, \
                                   pos = (0, 0), \
                                   size=cam.getFrameSize()/3)
    
    gui.cameraWindow3.setDynamicResize(True)  
    gui.cameraWindow4.setDynamicResize(True)  
    
    # cameraManager is the HardwareManager to manager frame acquisition and display 
    
    #cameraManager1 = CameraManager(cam, gui.cameraWindow3)
    cameraManager1 = CameraManagerBrightFluoDigitalSwitch(cam, \
        [gui.cameraWindow3, gui.cameraWindow4], \
        digitalSwitchArray,
        Settings.Managers.CameraManagerBrightFluoDigitalSwitch.LabA3)
    cameraManager1.setBitDepthAdaptation(True)    
    cameraManager1.setContinuousAutoscale(True)

    if cam.opened:
        cameraManager1.start()
                
    gui.cameraControlWindow1 = CameraControlWindow(cameraManager1, \
                                               pos=(355,0), \
                                               title="OrcaFlash - Manager")

    gui.shellWindow.todoOnClose.extend([\
        lambda : cameraManager1.setState('stop'),
        cam.close,
        gui.cameraWindow3.Close, gui.cameraWindow4.Close])
    
'''end orca flash part'''


#---------------------------------------------------------------------------------

""" Prosilica Camera 

from MicroscopyPython.Cameras.ProsilicaGigEv2 import ProsilicaGigE
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.wxGlade import CameraControlWindow

gui.cameraWindowBFP = VTK2dWindow(pos = (1218, 0), \
    size = (600, 500), statusBar = True)
    
camBFP = ProsilicaGigE(M.Settings.Cameras.ProsilicaGigE.LabA3, \
    expTime = 1e-3, sequentialMode = True)
camBFP.open()

cameraManagerBFP = CameraManager(camBFP, gui.cameraWindowBFP, 'wx')

cameraManagerBFP.start()
cameraManagerBFP.centerQuadrant()

gui.cameraControlWindowBFP = CameraControlWindow(cameraManagerBFP, \
    pos = (1269, 658))
"""

#----------------------------------------------------------------------------------

""" Positioners """

# *** Piezo stage ****
piezo = Positioners.MCLPiezo(Settings.Positioners.MCLPiezo.LabA3)
gui.piezoControl = wxGlade.PositionerControlWindow(piezo, \
    pos = (1455, 269), title = 'Piezostage')

#for window in [gui.logWindow, \
#    gui.cameraWindow, gui.cameraControlWindow]:
#    
#    M.setPositionerKeyTable(window, gui.piezoControlWindow)
#
#gui.shellWindow.todoOnClose.append( \
#    lambda : piezo.close(updateGUI = False))



# *** MTA2X ***
#analog version:
if Scanner=="analog":
    scanner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA3.MTA2Xanalog)
    gui.piezoControl = wxGlade.PositionerControlWindow(scanner, (1454, 517),'MTA2X analog')

#analog version with power:
if Scanner=="analogPower":    
    scanner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA3.MTA2XanalogWithPower)
    gui.scannerControl = wxGlade.PositionerControlWindow(scanner, (1454, 517),'MTA2X analog with Power')
    scanner.waveFormOutput.setReferenceClockSource(scopeManager.scopeInput.getMasterTimebaseSource())
    scanner.waveFormOutput.setReferenceClockRate(scopeManager.scopeInput.getMasterTimebaseRate())

#digital version
if Scanner=="digital":
    scanner = Positioners.MCLPiezo(Settings.Positioners.MCL_MTA2Xdigital)
    gui.scannerControl = wxGlade.PositionerControlWindow(scanner, (1454, 517),'MTA2X digital')


# *** Mipos - Objektivpiezo ***

mipos = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA3.Mipos100)
gui.miposControl = wxGlade.PositionerControlWindow(mipos, (1454, 766),'Mipos Objektivpiezo')


# *** NPFSM - Newport Fast steering Mirror (Scan Mirror for VIS) ***
if NPFSM:
    NPFSMPositioner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA3.NPFSM300)
    gui.NPFSMPositioner = wxGlade.PositionerControlWindow(NPFSMPositioner, (1454, 517),'NPFSM')

#***etl - Electro-Tunable-Lens***
if ETL:
    ETL = OptotuneEL1030C(Settings.Devices.Laser.ETL_LabA3)
    ETLPositioner = Positioners.ETLPositioner(Settings.Positioners.AnalogPositioner.LabA4.ETLlens, ETL)
    ETLPositionerControl = wxGlade.PositionerControlWindow(ETLPositioner, (0,0), 'ETL Positioner')

#----------------------------------------------------------------------------------
# """ LAMP """
#lamp = Devices.Laser(daq, Settings.Devices.Lamp.HXP120_LabA3)
#gui.laserControlWindow = GUIElements.LaserControlWindow(lamp, (2280, 486))

#----------------------------------------------------------------------------------
"""Line Confocal Microscope"""

if LineConfocal:
    confocalMicroscope = LineConfocalMicroscope(cameraManager1, NPFSMPositioner, cam)
    lcm = confocalMicroscope
    
if ConfocalLightsheet:    
    #NPFSMPositioner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA3.NPFSM300)
    miccontrol = ConfocalMicroscopeControler()
    mic = ConfocalMicroscopeImagePlane(cameraManager1, NPFSMPositioner,cam, miccontrol)

""" PFM / Microscope for AxioCam"""
if AxioCam:
    
    import MicroscopyPython.wxGlade.MicroscopeControlWindow
    #pfm = PFMwithLaserScanner(scopeManager, cameraManager, piezo, scanner,lamp=lamp)
    pfm = PFMwithLaserScanner(scopeManager, cameraManager, piezo, scanner, etl= ETL, etlPositioner= ETLPositioner)
    gui.microscopeControlWindow = wxGlade.MicroscopeControlWindow.MicroscopeControlWindow(pfm, pos = (2279, 238), \
                                                                                     title="Axio Microscope")
    
    gui.pfmControlWindow = wxGlade.PFMControlWindow(pfm, pos = (1049, 362), title = 'PFM AxioCam')

    #????
    pfm.sensitivity = N.array([  2e+06,   5e+06,   2.e+06, 1])

#----------------------------------------------------------------------------------

""" PFM / Microscope for OrcaFlash"""
if OrcaFlash:

    import MicroscopyPython.wxGlade.MicroscopeControlWindow
    #pfm1 = PFMwithLaserScanner(scopeManager, cameraManager, piezo, scanner,lamp=lamp)
    pfm1 = PFMwithLaserScanner(scopeManager, cameraManager1, piezo, scanner, etl= ETL, etlPositioner= ETLPositioner)
    gui.microscopeControlWindow1 = wxGlade.MicroscopeControlWindow.MicroscopeControlWindow(pfm1, pos = (2279, 238), \
                                                                                       title="Orca Microscope")

    gui.pfmControlWindow1 = wxGlade.PFMControlWindow(pfm1, pos = (1049, 362), title = 'PFM OrcaFlash')

    #????
    pfm1.sensitivity = N.array([  2e+06,   5e+06,   2.e+06, 1])
    
#----------------------------------------------------------------------------------



""" Trajectory Controller """
from MicroscopyPython.Controllers.TrajectoryController import TrajectoryController

if TrajectoryController:

    trajectoryController = Controllers.TrajectoryController.TrajectoryController(scopeManager)
    gui.trajectoryControllerControlWindow = \
        wxGlade.TrajectoryControlWindow( \
            trajectoryController, (3025, 516))
    trajectoryController.addPositioner(scanner, 'MTA2X (scanner)')
    trajectoryController.addPositioner(pfm1, 'PFM.scanner (MTA2X)')
    trajectoryController.addPositioner(NPFSMPositioner, 'Newport FSM-300')
    trajectoryController.addPositioner(piezo, 'Piezostage')

#----------------------------------------------------------------------------------

""" Theory controller """
import MicroscopyPython.Controllers.TheoryController
theory = Controllers.TheoryController.TheoryController(pfm = pfm1)
gui.theoryControlWindow = wxGlade.TheoryControlWindow(theory, (2976, 0))

gui.theoryControlWindow.calibrationRTextCtrl.SetValue('500e-9')
gui.theoryControlWindow.calibrationMaxFreqTextCtrl.SetValue('3e4')
gui.theoryControlWindow.calibrationTemperatureTextCtrl.SetValue('310')
gui.theoryControlWindow.calibrationNFFTSpinCtrl.SetValue(16) 
#----------------------------------------------------------------------------------

""" Infrared Laser Control """
from MicroscopyPython.Devices.Laser import Laser
import MicroscopyPython.wxGlade.LaserControlWindow

laser = Laser(Settings.Devices.Laser.LabA3)
gui.laserControlWindow = wxGlade.LaserControlWindow.LaserControlWindow(laser)
#gui.laserControlWindow = wxGlade.LaserControlWindow.LaserControlWindow(laser, (1050, 749))

#----------------------------------------------------------------------------------
""" Cobolt Lasers 491nm & 532nm """

if CoboltLasers:
    from MicroscopyPython.Devices.LaserCobolt import CoboltRS232
    coboltCalypso = CoboltRS232(Settings.Devices.Laser.LabA3CoboltCalypso, gui.logWindow)
#    gui.laserControlWindow2 = wxGlade.LaserControlWindow.LaserControlWindow(coboltCalypso) # das funktioniert so nicht
    #laser532 = CoboltLaser(Settings.Devices.Laser.LabA3)    #entsprechende Klassen noch hinzufuegen! 
#----------------------------------------------------------------------------------

""" QPD Sum Offset """
#QPDoffset = N.array([0.0,0.0])
#qpdOffsetTask = M.NIDAQmx.NIDAQmxImmediateSingleOutputTask(daq, 'offset',2, [0,1],[[-10,10],[-10,10]])
#qpdOffsetTask.setData(N.array([[0.0],[0.0]]))

# ---------------------------------------------------------------------------------

""" Statistic Manager """
if StatisticManager:
    from MicroscopyPython.HardwareManagers.StatisticsManager import StatisticsManager
    from MicroscopyPython.wxGlade.StatisticsControlWindow import StatisticsControlWindow
    pfmStats = StatisticsManager(scopeManager, longTerm = 1.0)
    gui.psdWindow0 = Displays.Chaco.Wave1dPlotWindow((1096, 641), (337, 254), \
                                            'Power Spectral Density ch_2')
    gui.psdWindow0.setSelection(2)
    gui.psdWindow0.setScale(logX = True, logY = True)
    gui.psdWindow0.setYRange(1e-15, 1e-5)
    gui.psdWindow1 = Displays.Chaco.Wave1dPlotWindow( (1132, 669), (337, 254), \
                                                        'Power Spectral Density ch_3')
    gui.psdWindow1.setSelection(3)
    gui.psdWindow1.setScale(logX = True, logY = True)
    gui.psdWindow1.setYRange(1e-15, 1e-5)
    pfmStats.addPsdWindow(gui.psdWindow0)
    pfmStats.addPsdWindow(gui.psdWindow1)
    
    #gui.histWindow = M.Wave2dWindow((1051, 615), (336, 281), 'histogram')
    #pfmStats.setHistogram2d('h01', channels = [2, 0], bins = 50, \
    #    ranges = [[-10, 10],[-10, 10]], averaging = 0.8, \
    #    window = gui.histWindow)
    
    #pfmStats.switchOnTodoItems(['generateHistograms2d', 'displayHistograms2d'])
    
    pfmStats.start()
    gui.shellWindow.todoOnClose.append(lambda: pfmStats.setState('stop', updateGUI = False))
    gui.statisticsControlWindow = StatisticsControlWindow(pfmStats, (1050, 361))
    
#----------------------------------------------------------------------------------

""" Temperature Manager """
# *Temperature Sensor (Hygrosens)*
if TemperatureSensor:
    from MicroscopyPython.Devices.HygrosensTemperatureSensor import HygrosensTemperatureSensor
    sensor = HygrosensTemperatureSensor(4)
    sensor.open()

#  *Temperature Manager*
#temperatureManager = TemperatureManager(sensor)
#temperatureManager.start

""" start"""
gui.mainLoop()