from MicroscopyPython import Controllers, Definitions, Display, GUIElements, \
	Settings, Positioners, wxGlade
from MicroscopyPython.Cameras.DummyCamera import DummyCamera
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import \
	PFMwithLaserScanner
import MicroscopyPython as M
import numpy as N
import pylab as P

# ***** setup a GUI *****

M.application = GUIElements.MicPyWxApplication(shellPos = (0, 611), \
												shellSize = (640, 382))
gui = M.application

gui.logWindow = GUIElements.LogWindow(pos = (641, 853))

# ***** setup data acquisition *****

scopeManager = ScopeManager(None, 0, [0, 1, 2], \
									Definitions.NIDAQ.PCI6133)

gui.scopeControlWindow = wxGlade.ScopeControlWindow( \
	scopeManager, pos = (705, 0))

gui.shellWindow.todoOnClose.extend([ \
	lambda : scopeManager.setState('stop', updateGUI = False, \
											waitForStateReached = False)])

scopeManager.addScopeWindow([0,1], (728, 228), (500,300), 'xy')

scopeManager.start()

# ***** setup camera *****

gui.cameraWindow = VTK2dWindow(pos = (200, 0), \
	size = (600, 500), name = 'Camera', statusBar = True)

cam = DummyCamera()
cam.open()

cameraManager = CameraManager(cam, [gui.cameraWindow])
#cameraManager.centerQuadrant(waitForSuccess = False)

cameraManager.start()

gui.cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
	pos = (112, 0))

gui.shellWindow.todoOnClose.extend([\
	lambda : cameraManager.setState('stop'),
	cam.close,
	gui.cameraWindow.Close])

# ***** setup piezo *****

piezo = Positioners.DummyPiezo(Settings.Positioners.DummyPiezo)

gui.piezoControlWindow = wxGlade.PositionerControlWindow(piezo, \
	pos = (478, 0))

#~ M.setPiezoKeyTable(gui.logWindow, gui.piezoControlWindow)
#~ M.setPiezoKeyTable(gui.scopeControlWindow, gui.piezoControlWindow)
#~ M.setPiezoKeyTable(gui.scopeWindow, gui.piezoControlWindow)
#~ M.setPiezoKeyTable(gui.cameraWindow, gui.piezoControlWindow)
#~ M.setPiezoKeyTable(gui.cameraControlWindow, gui.piezoControlWindow)

#~ gui.shellWindow.todoOnClose.append( \
	#~ lambda : piezo.close(updateGUI = False))

# ***** setup galvos *****

daq = None
galvos = Positioners.DummyGalvos(daq, \
	Settings.Positioners.DummyGalvos)

gui.galvoControlWindow = wxGlade.PositionerControlWindow( \
	galvos, pos = (478, 243))

trajectoryController = Controllers.TrajectoryController()
gui.trajectoryControlWindow = \
	wxGlade.TrajectoryControlWindow(trajectoryController, \
	pos = (728, 526))
trajectoryController.addPositioner(galvos, 'galvo')

# ***** create a PFM object *****

pfm = PFMwithLaserScanner(scopeManager, cameraManager, piezo, galvos)

gui.microscopeControlWindow = \
	GUIElements.MicroscopeControlWindow(pfm, pos = (264, 292))

gui.pfmControlWindow = wxGlade.PFMControlWindow(pfm, (478, 241))

#~ gui.pfmHistogram1dWindow = M.VTK1dWindow(n = 3, \
	#~ xlabel = 'elongation (um)', \
	#~ ylabels = ['V_x(J)', 'V_y(J)', 'V_z(J)'], \
	#~ pos = (800, 0), size = (300, 400), name = '1D-Histograms')

#~ pfmStatisticsManager = M.PFMStatisticsManager(pfm, \
	#~ gui.pfmHistogram1dWindow)

#~ gui.shellWindow.todoOnClose.extend([ \
	#~ gui.pfmHistogram1dWindow.Close])

# ***** start the whole thing *****

gui.mainLoop()

