# ***** setupLabA3.pyw *****

"""This file is a setup file for the PFM setup (Felix). It sets up
 the elemets of MicroscopyPython to control the hardware. ."""

import numpy as N
import pylab as P

import MicroscopyPython as M
from MicroscopyPython import Display, GUIElements,\
Microscopes, Positioners, Settings, wxGlade, Definitions, \
    Controllers, DataIO, Devices
#from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManagerDoubleDisplay
from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython.HardwareManagers.StatisticsManager import StatisticsManager
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import PFMwithLaserScanner

StatisticManager=False
TemperatureSensor=False
TrajectoryController=False
Scanner= "digital"# ,"analog", "analogPower"
ScaledAquisition=False


""" setup GUI """

M.application = GUIElements.MicPyWxApplication(shellPos = (2280, 578), shellSize = (640, 455))
gui = M.application

gui.logWindow = GUIElements.LogWindow(pos = (82, 837))
#----------------------------------------------------------------------------------

""" Data acquisition """

daq = DataIO.nidaqDLL()

gui.shellWindow.todoOnClose.extend([ \
   lambda : scopeManager.setState('stop', updateGUI = False)])
#----------------------------------------------------------------------------------

""" Scope Manager """

scopeManager = ScopeManager(daq, device = 2, \
   channels = (0, 1, 2, 3), \
   definitions = Definitions.NIDAQ.PCI6110, sampleRate = 10000, \
   numberOfSamples = 1000)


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
scopeManager.setTiming(sampleRate=100000,numberOfSamples=10000)
scopeManager.setTiming(autoAdjustDownsampling=True)
if ScaledAquisition:
    scopeManager.switchOnScaledAcquisition(on=False)
gui.scopeControlWindow.loggingModeRadioBox.SetSelection(2)
#----------------------------------------------------------------------------------

""" Camera """
gui.cameraWindow = Display.VTK2dWindow(pos = (0, 0), \
    size = (600, 500), name = 'AxioCam Brightfield / DIC ', statusBar = True)
gui.cameraWindow2 = Display.VTK2dWindow(pos = (719, 0), \
    size = (600, 500), name = 'AxioCam Fluorescence', statusBar = True)

#gui.cameraWindow = Display.VTK2dWindow(pos = (82,0), \
#    size = (600, 500), name = 'AxioCam - Camera Window', statusBar = True)

from MicroscopyPython.Cameras.AxioCam import AxioCam
cam = AxioCam(M.Settings.Cameras.AxioCam, \
    1e-3, [20, 220, 40, 440], (1, 1), (False, False), True)
#cam.open()
cam.magnification = N.array([ -1.04166667e-07,  -1.03092784e-07])

cam.open()

digitalSwitchArray = DataIO.DigitalSwitchArray( \
                Settings.DataIO.DigitalSwitchArray.LabA3)


cameraManager = CameraManagerDoubleDisplay(cam, \
    gui.cameraWindow, gui.cameraWindow2, 'wx', \
    Settings.Managers.CameraManagerDoubleDisplay.LabA3, digitalSwitchArray)
cameraManager._switchOnTodoItem('waitForAcquisition', False)
cameraManager.start()
cameraManager.setShutter(on=True)
cm = cameraManager

#cameraManager = CameraManager(cam, gui.cameraWindow)
#cameraManager._switchOnTodoItem('waitForAcquisition', False)
#cameraManager.start()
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
region = [((1.0 - area) / 2 ) * cam.chipSize[0]-camOffset[0] , ((1.0 - area)/2 + area) * cam.chipSize[0]-camOffset[0] \
             , ((1.0 - area) / 2) * cam.chipSize[1]-camOffset[1],  ((1.0 - area)/2 + area) * cam.chipSize[1]-camOffset[1]]
cameraManager.setRegion(region, waitForSuccess = False)
#setting cross in center 
gui.cameraWindow.generateCross(N.array([[cam.chipSize[1]*area*0.5],[cam.chipSize[0]*area*0.5]]) \
                                    , 50, 'cross', color=(0, 0, 150))


gui.shellWindow.todoOnClose.extend([\
    lambda : cameraManager.setState('stop'),
    cam.close,
    gui.cameraWindow.Close,
    gui.cameraWindow2.Close])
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
    scanner = Positioners.AnalogPositioner(daq, Settings.Positioners.AnalogPositioner.LabA3.MTA2Xanalog)
    gui.piezoControl = wxGlade.PositionerControlWindow(scanner, (1454, 517),'MTA2X analog')

#analog version with power:
if Scanner=="analogPower":    
    scanner = Positioners.AnalogPositioner(daq, Settings.Positioners.AnalogPositioner.LabA3.MTA2XanalogWithPower)
    gui.scannerControl = wxGlade.PositionerControlWindow(scanner, (1454, 517),'MTA2X analog with Power')
    scanner.waveFormOutput.setReferenceClockSource(scopeManager.scopeInput.getMasterTimebaseSource())
    scanner.waveFormOutput.setReferenceClockRate(scopeManager.scopeInput.getMasterTimebaseRate())

#digital version
if Scanner=="digital":
    scanner = Positioners.MCLPiezo(Settings.Positioners.MCL_MTA2Xdigital)
    gui.scannerControl = wxGlade.PositionerControlWindow(scanner, (1454, 517),'MTA2X digital')


# *** Mipos - Objektivpiezo ***

mipos = Positioners.AnalogPositioner(daq, Settings.Positioners.AnalogPositioner.LabA3.Mipos100)
gui.miposControl = wxGlade.PositionerControlWindow(mipos, (1454, 766),'Mipos Objektivpiezo')
#----------------------------------------------------------------------------------
# """ LAMP """
#lamp = Devices.Laser(daq, Settings.Devices.Lamp.HXP120_LabA3)
#gui.laserControlWindow = GUIElements.LaserControlWindow(lamp, (2280, 486))

#----------------------------------------------------------------------------------

""" PFM / Microscope """
#pfm = PFMwithLaserScanner(scopeManager, cameraManager, piezo, scanner,lamp=lamp)
pfm = PFMwithLaserScanner(scopeManager, cameraManager, piezo, scanner)
gui.microscopeControlWindow = \
    GUIElements.MicroscopeControlWindow(pfm, pos = (2279, 238))
gui.pfmControlWindow = wxGlade.PFMControlWindow(pfm, (1049, 362))

#????
pfm.sensitivity = N.array([  2e+06,   5e+06,   2.e+06, 1])
#----------------------------------------------------------------------------------

""" Trajectory Controller """
if TrajectoryController:
    trajectoryController = Controllers.TrajectoryController(scopeManager)
    gui.trajectoryControllerControlWindow = \
        wxGlade.TrajectoryControlWindow( \
            trajectoryController, (3025, 516))
    trajectoryController.addPositioner(scanner, 'MTA2X (scanner)')
    trajectoryController.addPositioner(pfm, 'PFM.scanner (MTA2X)')

#----------------------------------------------------------------------------------

""" Theory controller """
theory = Controllers.TheoryController(pfm = pfm)
gui.theoryControlWindow = wxGlade.TheoryControlWindow(theory, (2976, 0))

gui.theoryControlWindow.calibrationRTextCtrl.SetValue('500e-9')
gui.theoryControlWindow.calibrationMaxFreqTextCtrl.SetValue('3e4')
gui.theoryControlWindow.calibrationTemperatureTextCtrl.SetValue('310')
gui.theoryControlWindow.calibrationNFFTSpinCtrl.SetValue(16)
#----------------------------------------------------------------------------------

""" Laser Control """
laser = Devices.Laser(daq, Settings.Devices.Laser.LabA3)
gui.laserControlWindow = GUIElements.LaserControlWindow(laser, (1050, 749))
#----------------------------------------------------------------------------------

""" QPD Sum Offset """
QPDoffset = N.array([0.0,0.0])
qpdOffsetTask = DataIO.NIDAQmxImmediateSingleOutputTask(daq, 'offset',2, [0,1],[[-10,10],[-10,10]])
qpdOffsetTask.setData(N.array([[0.0],[0.0]]))
#qpdOffsetTask = M.NIDAQmxImmediateSingleOutputTask(daq, 'offset',2, [0],[[-10,10]])
# ---------------------------------------------------------------------------------

""" Statistic Manager """
if StatisticManager:
    pfmStats = StatisticsManager(scopeManager, \
                                longTerm = 1.0)
    gui.psdWindow0 = Display.Wave1dPlotWindow((1096, 641), (337, 254), \
                                            'Power Spectral Density ch_2')

    gui.psdWindow0.setSelection(2)
    gui.psdWindow0.setScale(logX = True, logY = True)
    gui.psdWindow0.setYRange(1e-15, 1e-5)

    gui.psdWindow1 = Display.Wave1dPlotWindow( (1132, 669), (337, 254), \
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

    #pfmStats.switchOnTodoItems(['generateHistograms2d', \
    #    'displayHistograms2d'])

    pfmStats.start()

    gui.shellWindow.todoOnClose.append( \
        lambda: pfmStats.setState('stop', updateGUI = False))

    gui.statisticsControlWindow = \
        GUIElements.StatisticsControlWindow(pfmStats, (1050, 361))
#----------------------------------------------------------------------------------

""" Temperature Manager """
# *Temperature Sensor (Hygrosens)*
if TemperatureSensor:
    sensor = Devices.HygrosensTemperatureSensor(4)
    sensor.open()

#  *Temperature Manager*
#temperatureManager = TemperatureManager(sensor)
#temperatureManager.start


""" start"""
gui.mainLoop()