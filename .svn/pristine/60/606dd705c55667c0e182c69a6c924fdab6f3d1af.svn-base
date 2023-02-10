# ***** setupMiSerB *****
"""This file is a setup file for the Miserb setup."""

#==================================
# **** set some basic setup parameter *****
#==================================

objectiveDet='20x' # '20x', '40x'

#==================================
# **** import *****
#==================================

import numpy as N
import ctypes as C
import matplotlib.pyplot as P
import time as T
import threading as Th
import os
from MicroscopyPython.Core import info, warning,error

import MicroscopyPython as M
from MicroscopyPython import     NIDAQmx,\
                                 Positioners, \
                                 Definitions, \
                                 Settings, \
                                 wxGlade, \
                                Holograms, \
                                Controllers

from MicroscopyPython.Devices import     LaserUnit, \
                                        AOTFncCtrl

from MicroscopyPython.Devices.LaserCobolt import CoboltRS232
from MicroscopyPython.Devices.LaserCoherentObis import Obis

from MicroscopyPython.Microscopes.Miserb import     MiserbMicroscope,\
                                                    MiserbMicroscopeControler,\
                                                    MiserbMicroscopeImagePlane,\
                                                    MiserbMicroscopeImageStack,\
                                                    MiserbMicroscopeFast
                                            
from MicroscopyPython.WavefrontOptimizer import     WavefrontOptimizer, \
                                                    WavefrontOptimizerPixelwiseWithReference, \
                                                    TargetControler, \
                                                    WavefrontOptimizerControler
                                                    
#from MicroscopyPython.Microscopes.Miserb import     MiserbMicroscopeFast

from MicroscopyPython.Controllers.MiserbHologramController import     AlignUnit,\
                                                                    MiserbBeamController                                            

from MicroscopyPython.Displays import     Direct2dWindow, \
                                        VTKWindows 
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow

from MicroscopyPython.wxGlade import     WxCore, \
                                        PositionerControlWindow, \
                                        CameraControlWindow, \
                                        ScopeControlWindow

from MicroscopyPython.Cameras.AxioCam import AxioCam
from MicroscopyPython.Cameras.OrcaFlash import OrcaFlash
from MicroscopyPython.Cameras.ProsilicaGigE import ProsilicaGigE
from MicroscopyPython.Cameras.PF_DS1_80                 import PF_DS1_80_MIL9  
    
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager

from MicroscopyPython.FormBuilder.rotatorControlWindow import RotatorControlWindow
from MicroscopyPython.FormBuilder.MiserbLaserControl    import MiserbLaserControl,\
                                                               MiserbLaserControlExtended

from MicroscopyPython.FormBuilder.MiserbBeamControlWindow import MiserbBeamControlWindow  

from MicroscopyPython.FormBuilder.MiserbMicroscopeControl import MiserbMicroscopeControl  

from MicroscopyPython.FormBuilder.MiserbScanMirrorWindow import MiserbScanMirrorWindow

from MicroscopyPython.FormBuilder.MiserbOptimizerControlWindow import MiserbOptimizerControlWindow
                                                    

from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython.Microscopes                         import STED_MISERB

import MicroscopyPython.DataStructures.HDF5ImageStack as hdf5

from Theory import Physics as Ph


from MicroscopyPython.Microscopes.LineConfocalMicroscope import LineConfocalMicroscope
from MicroscopyPython.FormBuilder.LineConfocalMicroscopeControlWindow import LineConfocalMicroscopeControlWindow



#==================================
# **** setup general GUI and log Window *****
#==================================
gui = M.application = WxCore.MicPyWxApplication(shellPos = (-823, 150), shellSize = (822, 254))
    
gui.logWindow = WxCore.LogWindow()
gui.logWindow.SetDimensions(920,600,445,239)


#==================================
# **** setup camera Orca *****
#==================================


cam = OrcaFlash(Settings.Cameras.OrcaFlashLabA4 ,expTime=10e-3,region = (0, 2047, 0, 2047),binning=(1,1), flipped = (False, False),objective=objectiveDet)
cam.open()
# if cam is water cooled make sure that water is flowing before turn on cam cooling 
cam.turnSensorCoolerOn()


gui.cameraWindow = VTK2dWindow(title='OrcaFlash', statusBar=True, pos = (127, 0), size=[800,800])
gui.cameraWindow.setDynamicResize(True)    

#gui.cameraWindowFFT = VTK2dWindow(title='OrcaFlashFFT', statusBar=True, pos = (1400, 0), size=[500,500])
#gui.cameraWindowFFT.setDynamicResize(True)    
    
cameraManager = CameraManager(cam, [gui.cameraWindow])#,gui.cameraWindowFFT])
cameraManager.setBitDepthAdaptation(True)    
cameraManager.setContinuousAutoscale(True)

cM =cameraManager

if cam.opened:
    cameraManager.start()

gui.cameraControlWindow = CameraControlWindow(cameraManager, pos=(127,838), title="CameraControl - OrcaFlash")

cameraManager.setAxisTitle('x', 'z')

#==================================
# **** setup camera Photon Focus *****
#==================================

cam2 = PF_DS1_80_MIL9(Settings.Cameras.SoliosMil.LabA4)
cam2.open()
cam2.setExposureTime(0.0002)

gui.cameraWindow2 = VTK2dWindow(title="PhotonFocus", \
                                    statusBar=True, \
                                    pos = (1364,600), \
                                    flipped=(False, True),\
                                    size=[562,562])
gui.cameraWindow2.setDynamicResize(True)
cameraManager2 = CameraManager(cam2,gui.cameraWindow2, 'wx')
cameraManager2.setContinuousAutoscale(True)
cM2 =cameraManager2

if cam2.opened:
    cM2.start()
gui.cameraControlWindow2=CameraControlWindow(cM2,pos=(951,838),    title="PhotonFocus ctrl" )

cM2.ell=STED_MISERB.EllipseFitAlignment(cM2, 0.5, "ellFit", useCamScaling=True)
cM2.ell.fitRunning = True
cM2.insertTodoItem("fitEllipse", None, cM2.ell._ellFit)
cM2.switchOnTodoItems(["fitEllipse"])
cM2.ell._ellFit()

cM2.setAxisTypeCrossCenter(crossCenter=True, index=None)
cM2.setAxisTitle('ky (k0)', 'kx (k0)')

cM2.cameraWindow.xaxis.SetLabelFormat('%0.2f')
cM2.cameraWindow.xaxis.SetNumberOfLabels(15)

cM2.cameraWindow.yaxis.SetLabelFormat('%0.2f')
cM2.cameraWindow.yaxis.SetNumberOfLabels(15)

cM2.setState('off')

#==================================
# **** setup camera AxioCam *****
#==================================

cam3 = AxioCam(Settings.Cameras.AxioCamLabA4, expTime = 1e-3, region=Settings.Cameras.AxioCamLabA4.region, binning = (1, 1), flipped = (False, False), sequentialMode = True)
cam3.open()

gui.cameraWindow3 = VTK2dWindow(title="AxioCam", \
                                    statusBar=True, \
                                    pos = (919,0), \
                                    flipped=(False, False),\
                                    size=[563,563])
gui.cameraWindow3.setDynamicResize(True)
cameraManager3 = CameraManager(cam3,gui.cameraWindow3, 'wx')
cameraManager3.setContinuousAutoscale(True)
cM3 =cameraManager3

if cam3.opened:
    cM3.start()
gui.cameraControlWindow3=CameraControlWindow(cM3,pos=(539,838),    title="AxioCam ctrl" )

cameraManager3.setAxisTitle('y', 'x')

cM3.setState('off')

#==================================
# start Scope Manager *****
#==================================

scopeManager = sm = ScopeManager(device = 1, \
        channels = [0, 1], \
        definitions = Definitions.NIDAQ.PCI6133, sampleRate = 2000, \
        numberOfSamples = 200)
scopeControlWindow = ScopeControlWindow(scopeManager,pos=(-1675,154))
scopeManager.start()
#scopeManager.addScopeWindow([0], (1281, 0), (400, 600), 'yPos')
#scopeManager.scopeWindows[0]['window'].setFontFactor(0.92)


#==================================
# ***** setup piezo positioner ****
#==================================

piezoPositioner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.PJnanoSX400cap)
#piezoPositioner = Positioners.DigitalStepAnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.PJnanoSX400capDigitalControl)
    
gui.piezoPositionerControl = wxGlade.PositionerControlWindow(piezoPositioner, (-1052,154), 'Sample Mount Piezo Positioner')

piezoPositioner.lateralCenterPosition=[0.0]

#==================================
# ***** setup phase shifter ****
#==================================

phaseShifter = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.PhaseShifter)

    
gui.phaseShifterControl = wxGlade.PositionerControlWindow(phaseShifter, (-599 ,750), 'Phase Shifter')

phaseShifter.lateralCenterPosition=[0.0]

#==================================
# ***** setup galvo positioner *****
#==================================

galvoPositioner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.GalvoMirror)
    
gui.galvoPositionerControl = wxGlade.PositionerControlWindow(galvoPositioner, (-1287,154), 'Scan Mirror Positioner')

galvoPosScanCtrlWindow = MiserbScanMirrorWindow(galvoPositioner, (-599 ,1050), mirrorGui = gui.galvoPositionerControl, title = 'Scan Mirror (scan)')

#======================================
# ***** setup rotation controller *****
#======================================

rotator = Positioners.MotionController(0, M.Settings.Positioners.MotionController.LabA4, scopeWindow=None)
gui.rotWin = RotatorControlWindow(rotator,(-1287,408),title = 'Rotator Control')
gui.rotWin.Show()

#==================================
# ***** setup laser unit *****
#==================================

laser491 = CoboltRS232(Settings.Devices.Laser.LabA4_Cobolt, gui.logWindow)   

laser561 = Obis(Settings.Devices.Laser.LabA4_Obis, gui.logWindow)   

laserUnit = LaserUnit.LaserUnitExtended(Settings.Devices.Laser.LabA4,sm,[laser491,laser561])

gui.miserbLaserControl = MiserbLaserControlExtended(laserUnit,(-1678 ,412), "Laser Control")

laserUnit.openLaser('green')
laserUnit.setLaserOn('green')
laserUnit.setLaserPower('green',0.05)
laserUnit.openLaser('blue')
laserUnit.setLaserOn('blue')
laserUnit.setLaserPower('blue',0.025)

def updateLaserPower():
    T.sleep(60)
    laser491.getLaserPower()
    gui.miserbLaserControl.update()

updateLaserPowerThread = Th.Thread(target = updateLaserPower, name = 'updateLaserPower')
updateLaserPowerThread.start()



#==================================
# SLM-hologram ----------
#==================================

gui.slmWindow = Direct2dWindow.Direct2dWindow('slmScreen', (1920-7,120-29), (Settings.Devices.SLM.PLUTO.labA4.screenSize))
#gui.slmWindow = Direct2dWindow.Direct2dWindow('slmScreen', (0-7,120-29), (Settings.Devices.SLM.PLUTO.labA4.screenSize))

AU = AlignUnit(Settings.Devices.SLM.PLUTO.labA4, Settings.Controllers.MiserbHologramController, cameraManager, gui.slmWindow)

bC=beamController=MiserbBeamController(Settings.Devices.SLM.PLUTO.labA4, Settings.Controllers.MiserbHologramController, gui.slmWindow, AU)
bCW=gui.beamControlWindow=MiserbBeamControlWindow(beamController, (-1680,571) ,title = 'Beam Control')

H491 = Holograms.MiserbHologram(\
         Settings.Devices.SLM.PLUTO.labA4.dimensions, \
        None,\
        list(Settings.Devices.SLM.PLUTO.labA4.angleRad), \
        Settings.Devices.SLM.PLUTO.labA4.maxLUT['488'], \
        '488', \
        correctionLUTDatapath=Settings.Devices.SLM.PLUTO.labA4.correctionLUTDatapath)

#==================================
# generate new path for the day's data *****
#==================================

path="G:\MiSerB\micPyMeasurementData/"+T.strftime("%Y-%m.%d",T.gmtime())
if not os.path.isdir(path):
    os.mkdir(path)

os.chdir(path)

#==================================
# start Microscope *****
#==================================

micControl=MiserbMicroscopeControler()
micPlane=MiserbMicroscopeImagePlane(cameraManager, galvoPositioner, laserUnit, cam, AU, beamController, micControl, gui.beamControlWindow, Settings.Microscopes.Miserb)
micStack=MiserbMicroscopeImageStack(piezoPositioner, cameraManager, galvoPositioner, laserUnit, cam, AU, beamController, micControl, gui.beamControlWindow, Settings.Microscopes.Miserb)

gui.miserbMicroscopeControl=MiserbMicroscopeControl(micPlane,micStack, (-1055,403) ,title = 'Microscope Control')

#micFast=MiserbMicroscopeFast(gui, piezoPositioner, cameraManager, galvoPositioner, laserUnit, cam, Settings.Microscopes.MiserbFast, AU)


#scanner2 = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA3.NPFSM300)
#gui.scanner2 = wxGlade.PositionerControlWindow(scanner2, (1454, 517),'NPFSM')
#micConf=LineConfocalMicroscope(cameraManager, scanner2, cam)
#gui.LineConfocalMicroscopeControl=LineConfocalMicroscopeControlWindow(micConf, (-1256,511) ,title = 'Line Confocal Microscope Control')


#==================================
# start WavefrontOptimizer *****
#==================================

#wavefrontOptimizerControler=WavefrontOptimizerControler()
#targetControler=TargetControler(wavefrontOptimizerControler, cameraManager2, cameraManager3, cameraManager, gui.slmWindow, Settings.Devices.SLM.PLUTO.labA4, Settings.Microscopes.MiserbOptimizer)
#wO=wavefrontOptimizer=WavefrontOptimizerPixelwiseWithReference(wavefrontOptimizerControler,targetControler,gui.beamControlWindow, cameraManager2, cameraManager3, cameraManager, gui.slmWindow, Settings.Devices.SLM.PLUTO.labA4, Settings.Microscopes.MiserbOptimizer)

#gui.miserbOptimizerControlWindow=MiserbOptimizerControlWindow(wO, targetControler, (-604, 403) ,title = 'Optimizer Control')

#==================================
# **** start everything *****
#==================================

gui.mainLoop(False)

