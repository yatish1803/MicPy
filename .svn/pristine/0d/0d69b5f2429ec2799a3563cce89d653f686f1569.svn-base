from setupPfmEmblBasic import *
from MicroscopyPython import wxGlade

daq = M.nidaqDLL()

scopeManager = M.ScopeManager(daq, device = 1, \
   channels = (0, 1, 2, 5, 6), \
   definitions = M.Definitions.NIDAQ.PCI6133, sampleRate = 2000, \
   numberOfSamples = 200)

gui.shellWindow.todoOnClose.extend([ \
   lambda : scopeManager.setState('stop', updateGUI = False)])

gui.scopeControlWindow = M.wxGlade.ScopeControlWindow( \
   scopeManager, pos = (1281, 378))

scopeManager.addScopeWindow([0, 1, 2], (0,0), (400, 600), 'xyz')
scopeManager.addScopeWindow([5, 6], (400, 0), (400, 400), 'z, ref')

scopeManager.start()

galvos = M.AnalogPositioner(daq, M.Settings.Positioners.AnalogPositioner.PfmEmbl.Galvos)
#aod = M.AnalogPositioner(daq, M.Settings.Positioners.AnalogPositioner.PfmEmbl.AOD)
#scanner = M.AnalogPositioner(daq, M.Settings.Positioners.AnalogPositioner.PfmEmbl.GalvosWithPowerModulation)#, gui.outputWindow)
#scanner.position = N.array((0.0, 0.0, 40e-3))

                        #aodScanner = M.AnalogPositioner(gui, daq, M.Settings.Positioners.AnalogPositioner.PfmEmbl.AODWithPowerModulation)
                        #aodScanner.position = N.array((0.0, 0.0, 40e-3))

#gui.scannerControlWindow = M.PositionerControlWindow(galvos, [10, 10], 'Galvos')
                        #gui.scannerControlWindow = M.PositionerControlWindow(aod, [100, 100], 'AOD')

pfm = M.PFMwithLaserScanner(scopeManager, cameraManager, piezo, \
	galvos)
#pfmLaserScanner = M.PFMwithLaserScanner(scopeManager, cameraManager, piezo, gui, \
#	scanner)
#gui.microscopeControlWindow = \
#    M.MicroscopeControlWindow(pfm, pos = (2336, 321))
#
gui.pfmControlWindow = M.wxGlade.PFMControlWindow(pfm, pos = (2086, 213))

pfm.scanSettings['avg'] = scopeManager.channels
pfm.scanSettings['std'] = scopeManager.channels

trajectoryController = M.TrajectoryController()

gui.trajectoryControllerControlWindow = \
    wxGlade.TrajectoryControlWindow(trajectoryController, (1759, 0))

#gui.scannerControlWindow = M.PositionerControlWindow( \
#   scanner, pos = (383, 510), title = 'laserScanner')
#gui.scannerControlWindow = M.PositionerControlWindow( \
   #aodScanner, pos = (600, 710), title = 'AODlaserScanner')

#trajectoryController.addPositioner(galvos, 'Galvos')
#trajectoryController.addPositioner(pfm, 'GalvosViaPfm')
                        #trajectoryController.addPositioner(aod, 'AOD')
#trajectoryController.addPositioner(scanner, 'laserScanner')
                            #trajectoryController.addPositioner(aodScanner, 'AODlaserScanner')
#trajectoryController.addPositioner(pfmLaserScanner, 'PFMlaserScanner')

#T=M.Devices.HygrosensTemperatureSensor(2)
#T.open()



#Laser Control
laserPower = M.AnalogPositioner(daq, M.Settings.Positioners.AnalogPositioner.PfmEmbl.LaserPower)
gui.laserControl = M.PositionerControlWindow(laserPower, (1505,0),'Laser Power Control')


# Statistics
pfmStats = M.StatisticsManager(scopeManager, longTerm = 1.0)
gui.psdWindow0 = M.Wave1dPlotWindow((611, 255), (337, 254), \
    'Power Spectral Density')
gui.psdWindow0.setSelection(2)
gui.psdWindow0.setScale(logX = True, logY = True)
gui.psdWindow0.setYRange(1e-15, 1e-5)

pfmStats.addPsdWindow(gui.psdWindow0)

pfmStats.start()

gui.shellWindow.todoOnClose.append( \
    lambda: pfmStats.setState('stop', updateGUI = False))

gui.statisticsControlWindow = \
    M.StatisticsControlWindow(pfmStats, (611, 0))


gui.mainLoop()