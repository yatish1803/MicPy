from setupLabA2Manipulator import * #@UnusedWildImport
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.Microscopes.Manipulator import ManipulatorWithDetection


""" Detection Camera """

detectionCamera = dc = ProsilicaGigE( \
	Settings.Cameras.ProsilicaGigE.LabA2Detection, \
	expTime=2.5e-3, region=[291, 732, 403, 956], binning=(1,1), \
	sequentialMode=True)
detectionCamera.open()
detectionWindow = VTK2dWindow(title='Detection Camera', statusBar=True)
detectionWindow.setColorMode(mode='log_hue')
dm = detectionManager = CameraManager(detectionCamera, [detectionWindow], 'wx')
detectionManager.start()
#detectionManager.setContinuousAutoscale(True)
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
