from setupPfmEmblBasic import *
from MicroscopyPython import Controllers, DataIO, Definitions
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import PFMwithLaserScanner


gui.piezoControlWindow.MoveXY(2336, 766)
gui.cameraControlWindow.MoveXY(2171, 404)
gui.logWindow.MoveXY(0, 600)
gui.shellWindow.MoveXY(1281, 652)

daq =DataIO.nidaqDLL()

scopeManager = Managers.ScopeManager(daq, device = 1, \
   channels = (0, 1, 2, 3, 4, 5), \
   definitions = Definitions.NIDAQ.PCI6133, sampleRate = 2000, \
   numberOfSamples = 200)


scopeManager.setTiming(finite = False)

gui.shellWindow.todoOnClose.extend([ \
   lambda : scopeManager.setState('stop', updateGUI = False)])

gui.scopeControlWindow = M.wxGlade.ScopeControlWindow( \
   scopeManager, pos = (1827, 404))

scopeManager.addScopeWindow([0, 1, 2], (58,0), (450, 600), 'X, Y; Z')
scopeManager.addScopeWindow([3, 4, 5], (508, 0), (450, 600), 'refDiode, AOD X, AOD Y')

scopeManager.start()

#galvos = M.AnalogPositioner(daq, M.Settings.Positioners.AnalogPositioner.PfmEmbl.Galvos)
#aod = M.AnalogPositioner(gui, daq, M.Settings.Positioners.AnalogPositioner.PfmEmbl.AOD)
scanner = Positioners.AnalogPositioner(daq, M.Settings.Positioners.AnalogPositioner.PfmEmbl.AODWithPowerModulation)#, gui.outputWindow)
scanner.position = N.array((0.0, 0.0, 40e-3))
scanner.waveFormOutput.setReferenceClockSource(scopeManager.scopeInput.getMasterTimebaseSource())
scanner.waveFormOutput.setReferenceClockRate(scopeManager.scopeInput.getMasterTimebaseRate())

#galvos.waveFormOutput.setReferenceClockSource(scopeManager.scopeInput.getMasterTimebaseSource())
#galvos.waveFormOutput.setReferenceClockRate(scopeManager.scopeInput.getMasterTimebaseRate())

#aodScanner = M.AnalogPositioner(gui, daq, M.Settings.Positioners.AnalogPositioner.PfmEmbl.AODWithPowerModulation)
#aodScanner.position = N.array((0.0, 0.0, 40e-3))

#gui.scannerControlWindow = M.PositionerControlWindow(galvos, [10, 10], 'Galvos')
#gui.scannerControlWindow = M.PositionerControlWindow(aod, [100, 100], 'AOD')

pfm = PFMwithLaserScanner(scopeManager, cameraManager, piezo, \
	scanner)
#pfmLaserScanner = M.PFMwithLaserScanner(scopeManager, cameraManager, piezo, gui, \
#	scanner)
#gui.microscopeControlWindow = \
#    M.MicroscopeControlWindow(pfm, pos = (2336, 321))
#
gui.pfmControlWindow = wxGlade.PFMControlWindow(pfm, pos = (1508, 0))

pfm.scanSettings['avg'] = scopeManager.channels
pfm.scanSettings['std'] = scopeManager.channels

trajectoryController = Controllers.TrajectoryController(scopeManager)

gui.trajectoryControllerControlWindow = \
    wxGlade.TrajectoryControlWindow(trajectoryController, (1759, 0))

gui.scannerControlWindow = wxGlade.PositionerControlWindow( \
   scanner, pos = (2109, 766), title = 'laserScanner')
#gui.scannerControlWindow = M.PositionerControlWindow( \
#   aodScanner, pos = (600, 710), title = 'AODlaserScanner')

#trajectoryController.addPositioner(galvos, 'Galvos')
#trajectoryController.addPositioner(pfm, 'GalvosViaPfm')
#trajectoryController.addPositioner(aod, 'AOD')
trajectoryController.addPositioner(scanner, 'laserScanner')
#trajectoryController.addPositioner(aodScanner, 'AODlaserScanner')
#trajectoryController.addPositioner(pfmLaserScanner, 'PFMlaserScanner')

#T=M.Devices.HygrosensTemperatureSensor(2)
#T.open()

gui.mainLoop()