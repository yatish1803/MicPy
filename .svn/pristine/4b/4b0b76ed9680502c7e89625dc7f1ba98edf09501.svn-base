from setupPfmEmblBasic import *
from MicroscopyPython import Controllers

daq = M.nidaqDLL()

scopeManager = M.ScopeManager(daq, device = 1, \
   channels = (0, 1, 2, 3, 4, 5), \
   definitions = M.Definitions.NIDAQ.PCI6133, sampleRate = 2000, \
   numberOfSamples = 200)

gui.shellWindow.todoOnClose.extend([ \
   lambda : scopeManager.setState('stop', updateGUI = False)])

gui.scopeControlWindow = M.wxGlade.ScopeControlWindow( \
   scopeManager, pos = (1281, 378))

scopeManager.addScopeWindow([0, 1, 2], (480, 1), (400, 600), 'QPD')
#scopeManager.addScopeWindow([3, 4, 5], (880,1), (400, 600), 'QPD2')
scopeManager.addScopeWindow([3, 4, 5], (880,1), (400, 600), \
									'ref Diode & Galvo')

scopeManager.start()

galvos = M.AnalogPositioner(daq, M.Settings.Positioners.AnalogPositioner.PfmEmbl.GalvosWithPowerModulation)
#aod = M.AnalogPositioner(daq, M.Settings.Positioners.AnalogPositioner.PfmEmbl.AOD)
galvos.position = N.array((0.0, 0.0, 40e-3))
galvos.coordinateNames = ['x', 'y', 'I']

gui.scannerControlWindow = M.PositionerControlWindow(galvos, (655, 599), 'Galvos')

pfm = M.PFMwithLaserScanner(scopeManager, cameraManager, piezo, \
	galvos)
#gui.microscopeControlWindow = \
#    M.MicroscopeControlWindow(pfm, pos = (2336, 321))
#
gui.pfmControlWindow = M.wxGlade.PFMControlWindow(pfm, pos = (2086, 213))

trajectoryController = M.TrajectoryController()

gui.trajectoryControllerControlWindow = \
    wxGlade.TrajectoryControlWindow(trajectoryController, (1759, 0))

trajectoryController.addPositioner(galvos, 'Galvos')
trajectoryController.addPositioner(pfm, 'GalvosViaPfm')
#trajectoryController.addPositioner(aod, 'AOD')

mt = Controllers.MultiTrap(50e3, trajectoryController = trajectoryController, \
					cameraManager = cameraManager)

gui.mainLoop()