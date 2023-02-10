'''
Created on 31.05.2016

@author: Anjan
'''

#==================================
# **** import *****
#==================================

import serial
import numpy as N
import binascii
from MicroscopyPython.Core import info, warning,error

from MicroscopyPython.Devices.ETL import OptotuneEL1030C

import MicroscopyPython as M
from MicroscopyPython import 	NIDAQmx,\
							 	Positioners, \
							 	Definitions, \
							 	Settings, \
							 	wxGlade, \
								Holograms, \
								Controllers

#from MicroscopyPython.Microscopes.Miserb import 	MiserbMicroscopeFast
									

from MicroscopyPython.wxGlade import 	WxCore, \
										PositionerControlWindow, \
										CameraControlWindow, \
										ScopeControlWindow



#==================================
# **** setup general GUI and log Window *****
#==================================
gui = M.application = WxCore.MicPyWxApplication(shellPos = (0, 0), shellSize = (500, 254))
	
gui.logWindow = WxCore.LogWindow()
gui.logWindow.SetDimensions(920,600,445,239)

aa = OptotuneEL1030C(Settings.Devices.Laser.ETL_LabA3)

etlPositioner = Positioners.ETLPositioner(Settings.Positioners.AnalogPositioner.LabA4.ETLlens, aa)
	
etlPositionerControl = wxGlade.PositionerControlWindow(etlPositioner, (0,0), 'ETL Positioner')

gui.mainLoop(False)
														