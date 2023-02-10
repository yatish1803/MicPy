from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.DataStructures.Convert.Mayavi_Tvtk import \
	waveToArraySource
from mayavi import mlab
from mayavi.plugins.app import Mayavi
from mayavi import tools
import numpy as N
import os


class MayaviFrame(Mayavi):
	"""Mayavi application with the same namespace as MicPy. An instance must 
	be started with method main()."""
		
	def addWave(self, wave, dataSelect, setOrigin = False, newScene = True):
		if newScene:
			scene = self.script.new_scene()
			scene.scene.background = (0.0, 0.0, 0.0)
		s = waveToArraySource(wave, dataSelect, setOrigin)
		self.script.add_source(s)


def waveScalarCut(wave, dataSelect, setOrigin = False):
	
	assert wave.nDims == 3
	# If a dimension has length one, the scalar cut plane will run into
	# a severe error.
	assert (N.array(wave.shape) > 1).all(), \
		"Every dimension needs to have a length > 1"
	
	src = waveToArraySource(wave, dataSelect, setOrigin)
	
	tools.pipeline.scalar_cut_plane(src)


def waveSurfacePlot(zWave, zDataSelect, zAspect = None):
	"""Make a three dimensional height profile of 2d data.
	
	This function uses mlab to create a three dimensional surface
	representation of the data in zWave. All values are multplied with
	a factor of 1e6 so that data with micro meter scaling have nice
	axes.
	
	@param zWave: Defines the height profile.
	@type zWave: 2d-L{Wave.Wave}
	
	@param zDataSelect: Defines which dataset of zWave to use.
	@type zDataSelect: String or Integer
	
	@param zAspect: Defines rescaling of the z-values. If default value
	'None' is passed, the raw z-values are used. Otherwise the z-values
	are scaled so that the maximum height in z is zAspect times the
	maximum range in x or y.
	@type zAspect: Float.
	
	@return: The mlabFigure containing the plot.
	@rtype: mlab.Figure"""
	
	w = Wave.waveReduceDimensions(zWave)
	assert w.nDims == 2
	w = Wave.waveConvertToPositiveDx(w)
	
	x, y = Wave.waveGetCoordinates(w)
	
	x *= 1e6
	y *= 1e6

	z, _ = Wave.waveGetData(w, zDataSelect)
	
	# z *= would change the zWave
	z = z * 1e6
	
	if zAspect is not None:
		xRange = x.max() - x.min()
		yRange = y.max() - y.min()
		maxRange = max(xRange, yRange)
		zRange = z.max() - z.min()
		z *= zAspect * maxRange / zRange
	
	mlab.surf(x, y, z)

def waveDisplacementSurface(displacementWave, selection, \
	fill = False, scalarWave = None, scalarDataSelect = None, \
	mlabFigure = None):
	raise DeprecationWarning('waveConvertDisplacementsToPoints unknown')
#	pointWave = \
#		M.waveConvertDisplacementsToPoints(displacementWave, selection)
#	w = Wave.waveReduceDimensions(pointWave)
#	assert w.nDims == 2
#	points = w.data * 1e6
#	
#	if scalarWave:
#		if scalarWave.nDims > 2:
#			s = Wave.waveReduceDimensions(scalarWave)
#		else:
#			s = scalarWave
#		assert s.nDims == 2
#		
#		scalar, _ = Wave.waveGetData(s, scalarDataSelect)
#		
#	else:
#		scalar = points[2]
#
#	if not mlabFigure:
#		mlabFigure = mlab.figure()
#	
#	if fill:
#		mesh = mlab.surf(points[0], points[1], points[2], scalar)
#	else:
#		mesh = mlab.mesh(points[0], points[1], points[2])
#
#	mlabFigure.add(mesh)
#	return mlabFigure

def animateTVTK(mlabFigure, dphi, dirName):
	"""
	
	@param mlabFigure: The handle of the mlab/TVTK figure window to be
	used for the animation.
	@type mlabFigure:	tvtk.tools.mlab.Figure
	
	@param dphi: The step of the camera angle during the animation.
	@type dphi: Float
	
	@param dirName: Name of the directory to save the animation frames
	to.
	@type dirName: String"""
	os.mkdir(dirName)
	os.chdir(dirName)

	for i in range(0, 250, dphi):
		mlabFigure.renwin.camera.azimuth(dphi)
		mlabFigure.renwin.camera.roll(-dphi)
		mlabFigure.renwin.render()
		filename = 'frame' + repr(i).rjust(5, '0') + '.png'
		mlabFigure.renwin.save_png(filename)

	os.chdir('..')
