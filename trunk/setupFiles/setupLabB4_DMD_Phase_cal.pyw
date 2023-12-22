"""This file is a setup file for the LabB4 setup. It sets up the
very basic elements of MicroscopyPython to control the hardware. 
All methods needed for controlling the measurement are stored in
the corresponding MicroscopeFile.
"""

from MicroscopyPython import Settings
from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow
from MicroscopyPython.Cameras.UEyeCamera import UEyeUI3881
from MicroscopyPython.Devices.LaserCobolt06MLD import Cobolt06MLD


from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager

from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.wxGlade import CameraControlWindow

import MicroscopyPython as M
import numpy as N
import matplotlib.pyplot as plt

app = M.application = MicPyWxApplication(shellPos=(1,875), shellSize=(750,525))
logWindow = LogWindow(pos=(810,550))

logWindow.SetSize((400, 225))

cob = Cobolt06MLD(Settings.Devices.Laser.LabB4_Cobolt06MLD, logWindow)
cob.open()
cob.setLaserPower(2e-3, timeout=1)
## ***** setup scatter cam *****
#uEye = UEyeUI3881(Settings.Cameras.UEyeLabB4, 0.5e-3, region = [3088/2-1024, 3088/2+1024, 2076/2-1024, 2076/2+1024])
#uEye.open()
#
#cwuEye = VTK2dWindow(title='uEye UI3881', statusBar=True, pos = (800, 1), size=uEye.getFrameSize()*1)	
#cwuEye.setDynamicResize(True)	
#
#cmuEye = CameraManager(uEye, cwuEye, 'wx')
#cmuEye.setContinuousAutoscale(True)
#cmuEye.showCenterCross(show=True, color=(0, 1, 1, 0.2))
#if uEye.opened:
#	cmuEye.start()
#	
#ccwuEye = CameraControlWindow(cmuEye, pos=(2100,0), \
#							title="CameraControl - uEye UI3881") 
#
##M.Utilities.generateWorkingDirectoryByDate('C://Programming//MicPy_Data_Yatish//')
#M.Utilities.generateWorkingDirectoryByDate('E://Yatish//MicPy_Data_Yatish//')
#
## ***** start the GUI *****
app.mainLoop(False)
#
#uEye.acquireFrame()
#uEye.waitForAcquisition()
#a = uEye.getData()
#frame = N.asarray(a)
#plt.figure
#plt.imshow(frame)
#plt.show() 
