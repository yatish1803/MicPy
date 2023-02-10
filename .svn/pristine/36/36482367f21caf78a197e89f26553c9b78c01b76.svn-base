from setupLabA2Manipulator import * #@UnusedWildImport
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.Microscopes.Manipulator import ManipulatorWithDetection


""" Detection Camera """

camDet = ProsilicaGigE(M.Settings.Cameras.ProsilicaGigE.LabA2Detection, \
	region=[0, 1023, 0, 1359], binning=(2,2), expTime = 1e-3, \
	sequentialMode = True)
camDet.open()
winDet = VTK2dWindow(title='Detection Camera', statusBar=True)
dm = detectionManager = CameraManager(camDet, [winDet])
detectionManager.start()
detectionManager.setContinuousAutoscale(True)
detectionControlWindow = CameraControlWindow(detectionManager, \
	title = 'Detection Camera Control')


""" Manipulator """

mani = manipulator = ManipulatorWithDetection(scopeManager, cameraManager, \
	nanostage, scanner, slm, detectionManager)
mani.moveTrapAccordingToDrag(True)

microscopeControlWindow = MicroscopeControlWindow(manipulator)
manipulatorControlWindow = ManipulatorControl(manipulator)


""" start the whole thing """

if __name__ == "__main__":
	app.mainLoop()
