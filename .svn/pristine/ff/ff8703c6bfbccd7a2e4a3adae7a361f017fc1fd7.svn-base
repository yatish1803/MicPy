from enthought.mayavi.plugins.app import Mayavi
from MicroscopyPython.Utilities import waveToArraySource

class MayaviFrame(Mayavi):
	"""Mayavi application with the same namespace as MicPy. An instance must 
	be started with method main()."""
	def __init__(self):
		Mayavi.__init__(self)
		
	def addWave(self, wave, dataSelect, setOrigin = False, newScene = True):
		if newScene:
			scene = self.script.new_scene()
			scene.scene.background = (0.0, 0.0, 0.0)
		s = waveToArraySource(wave, dataSelect, setOrigin)
		self.script.add_source(s)