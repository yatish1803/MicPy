
""" Piezo has to be started after camera, but does not explicitly need it. """

""" Galvo/AOD has to be started after scopeManager, but does not explicitly need it. """
""" AOD has to be started after Galvo. Only AOD2channel works together with galvos. """

""" MultiplexedAnalogPositioner needs a trajectory controller. """


from setupLabA2Microtubules import *


startMinimalConfiguration()
startTheoryControlWindow()
startCmaera()
startScopeManager()
startPiezo()
startGalvo()
startAOD('AOD2channel')
startPFM(AOD)
startTrajectoryController()

#startMultiplexedAnalogPositioner()



gui.mainLoop()