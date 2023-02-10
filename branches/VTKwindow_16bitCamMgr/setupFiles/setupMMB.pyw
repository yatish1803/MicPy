#***** setupTheory.py *****

# This file is a sample file for how to use MicroscopyPython. It will
# hardware is accessible. To customize MicroscopyPython, make a copy
# start a session that can be used to do theoretical computations. No
# of this file and modify it.

import MicroscopyPython as M

import numpy as N
import pylab as P

M.application = M.MicPyWxApplication(shellPos = (0,600), shellSize = (700,380))
gui = M.application
gui.logWindow = M.LogWindow(pos = (700, 840))

# ***** setup Camera *****
from MicroscopyPython.Cameras.DCAMCamera import DCAMCamera
cam = DCAMCamera(expTime = 10e-3, \
	region = (0, 1023, 0, 1343))
cam.open()
gui.shellWindow.todoOnClose.append(cam.close)

gui.cameraWindow = M.VTK2dWindow(pos = (1, 1), size = (200, 200))
gui.shellWindow.todoOnClose.append(gui.cameraWindow.Close)

cameraManager = M.CameraManager(cam, gui.cameraWindow)

cameraManager.start()
cameraManager.centerQuadrant()

gui.cameraControlWindow = M.wxGlade.CameraControlWindow(cameraManager, \
	pos = (700, 549))

gui.shellWindow.todoOnClose.extend([\
	lambda : cameraManager.setState('stop'),
	gui.cameraWindow.Close])


#~ dimensions = N.array((1024, 768))

#~ gui.slmWindow = M.VTK2dWindow(pos = (1, 1), size = dimensions)
#~ gui.shellWindow.todoOnClose.append(gui.slmWindow.Close)

#~ gui.slmWindow.SetPosition((1277, 106))
#~ gui.slmWindow.setColorScale(0, 255)

#~ def sphericalAberrationCorr(k, d, kr, ni, nt):
	#~ kt=k*nt/ni
	#~ kzi = N.sqrt(k**2 - kr**2) 
	#~ kzt = N.sqrt(kt**2 - kr**2)
	#~ return k * d * ( kzi / k - kzt / kt )

#~ def radSphere(phi,a):
	#~ return (phi**2 + a**2) / 2 / phi

#~ def radOffset(phi,a):
	#~ return N.sqrt(radSphere(phi,a)^2-a^2)

#~ x, y = N.meshgrid(range(dimensions[0]), range(dimensions[1]))

#~ x = x - (dimensions[0] / 2)
#~ y = y - (dimensions[1] / 2)
#~ r = N.sqrt(x**2 + y **2)

#~ l=488
#~ k=2*N.pi/l
#~ rMax = N.max(r)
#~ nt=1.33
#~ ni=1.0

#~ sphAbCorrDataRaw = sphericalAberrationCorr(k, 2 * 10.0**5, (r / rMax) * k * 0.4, ni, nt)
#~ sphAbCorrData = N.mod(sphAbCorrDataRaw, 2 * N.pi)
	
#~ R=1.001
#~ lens=N.mod(N.sqrt(R**2-rnorm**2),(R-N.sqrt(R**2-1))/60)

#gui.slmWindow.setData(lens.astype(N.uint16))

gui.mainLoop()
