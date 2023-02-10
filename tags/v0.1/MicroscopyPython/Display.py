#***** Display.py *****

# This file contains utilities for displaying data on the screen.

from DataStructures import Wave
from GladeGUI import GladeSlicerPanel
from enthought.chaco.tools.api import DragZoom, PanTool, ZoomTool
from matplotlib import mlab
import DataStructures
import MicroscopyPython as M
import Settings
import Utilities
import enthought.chaco.api as chaco
import numpy as N
import os
import pylab as P
import wx

# python libraries:

# VTK is a plotting library. In MicroscopyPython it is used for
# 3D-plots and for fast 2D-plots. The wx bindings are necessary
# because the rest of the MicroscopyPython GUI uses wx.
##
##from enthought.tvtk.api import tvtk


# Chaco is used for 1d and 2d plots
try:
	from enthought.enable.wx_backend import  Window
except:
	# from pythonxy 2.6.6 and Enthought Tool Suite 3.6 on we need
	from enthought.enable.wx.image import Window

# Mlab is used for surface plots
# Together with the tools.pipeline,
# also scalar cut planes are possible
#from enthought.mayavi import mlab
#import enthought.mayavi.tools.pipeline
#import enthought.mayavi.sources.array_source



def imageScaleRanges(data, factor = 3):
	mean = data.mean()
	std = data.std()
	low = mean - (factor * std)
	high = mean + (factor * std)
	return (low, high)

def infToNan(data):
	"""Convert infinity values to Nan-values.
	
	This function will use numpy.where to convert all entries in data
	that are infinity to nan (not-a-number).
	
	@param data: The data to be converted.
	@type data: numpy array
	
	@return: data with infinity replaced by nan.
	@rtype: numpy array, same dimensions as data"""
	return N.where(data == N.inf, N.nan, data)

def plotAllDatasets(wave, plotFunction, arrangement):
	P.ioff()
	for index in range(len(wave.dataLabels)):
		P.subplot(arrangement[0], arrangement[1], index + 1)
		plotFunction(wave, index)
	P.draw()
	P.ion()

def autoPlot(wave, selection):
	plotWave = DataStructures.waveReduceDimensions(wave)

	if plotWave.nDims == 1:
		P.figure()
		wave1dPlot(plotWave, selection)

	if plotWave.nDims == 2:
		P.figure()
		waveImagePlot(plotWave, selection)

	if plotWave.nDims == 3:
		s = Chaco2dSlicer(wave)
		s.setDataset(selection)

class MatplotlibCursor:
	"""Display a vertical line in a matplotlib figure.
	
	This class can be used to display a vertical cursor in a matplotlib
	figure."""
	def __init__(self, position = 0.0, fast = False):
		"""Constructor.
		
		Displays a cursor in the current figure.
		
		@param position: The x-axis position of the cursor to be drawn.
		@type position: Float
		
		@param fast: Defines the display mode. If False, a usual plot is
		used as the cursor. If True, the current figure is stored as a
		bitmap and the updating is much faster. However, when the figure
		is resized or zoomed, self.setBackground has to be called to get
		a correct display.
		@type fast: Bool"""
				
		if fast:
			self.axes = P.gca()
			self.setBackground()
		
		self.plotLine = P.axvline(position, animated = fast)
		self.position = position
		self.fast = fast
	
	def setBackground(self):
		"""Stores the current figure as a bitmap in self.background.
		
		The stored background is used for fast update of the moving
		cursor. Call this function when the figure has changed, for
		example, on resizing or zooming"""
		
		self.background = \
		 self.axes.figure.canvas.copy_from_bbox(self.axes.bbox)
	
	def setPosition(self, position):
		"""Moves the cursor to the given position.
		
		@param position: x-axis coordinate where the cursor should be
		placed.
		@type position: Float"""
		
		self.position = position
		self.plotLine.set_xdata([position, position])
		if self.fast:
			self.axes.figure.canvas.restore_region(self.background)
			self.axes.draw_artist(self.plotLine)
			self.axes.figure.canvas.blit(self.axes.bbox)
		else:
			self.plotLine.figure.canvas.draw()

def wave1dPlot(plotWave, select, *args, **kwargs):
	"""Make a line plot of a one dimensional wave.
	
	Possible kwargs are
	
	logX = True / False: Defines if x-axis is logarithmic
	
	logY = True / False: Defines if y-axis is logarithmic
	
	The kwargs of P.plot are also usable, including 'marker', 'color', 
	and 'linestyle'.
	
	@param plotWave: The data to be displayed.
	@type plotWave: 1D-L{DataStructures.Wave}
	
	@param select: Defines which dataset to plot.
	@type select: String or Integer"""
	if plotWave.nDims > 1 :
		wave = DataStructures.waveReduceDimensions(plotWave)
	else:
		wave = plotWave
	
	assert wave.nDims == 1
	
	data, dataLabel = DataStructures.waveGetData(wave, select)
	
	if kwargs.has_key('logX'):
		logX = kwargs.pop('logX')
	else:
		logX = False

	if kwargs.has_key('logY'):
		logY = kwargs.pop('logY')
	else:
		logY = False
	
	# because the wave is 1d, we need to take [0] to get a flat
	# list of the coordinates:
	coords = DataStructures.waveGetCoordinates(wave)[0]
	
	if logX and logY:
		P.loglog(coords, data, *args, **kwargs)
	
	elif logX:
		P.semilogx(coords, data, *args, **kwargs)
	
	elif logY:
		P.semilogy(coords, data, *args, **kwargs)
	
	else:
		P.plot(coords, data, *args, **kwargs)
	
	P.grid(True)
	P.xlabel(wave.coordinateLabels[0])
	P.ylabel(dataLabel)

def wavePlotXY(plotWave, x, y, *args, **kwargs):
	"""Make a line plot of one dataset against another.
	
	Possible kwargs are
	
	logX = True / False: Defines if x-axis is logarithmic
	
	logY = True / False: Defines if y-axis is logarithmic
	
	The kwargs of P.plot are also usable, including 'marker', 'color', 
	and 'linestyle'.
	
	@param wave: The data to be plotted.
	@type wave: 1d-L{DataStructures.Wave}
	
	@param x: The dataset to use for the x-axis
	@type x: String or Integer
	
	@param y: The dataset to use for the y-axis
	@type y: String or Integer"""
	
	if plotWave.nDims > 1:
		wave = DataStructures.waveReduceDimensions(plotWave)
	else:
		wave = plotWave

	assert wave.nDims == 1
	x, xlabel = DataStructures.waveGetData(wave, x)
	y, ylabel = DataStructures.waveGetData(wave, y)

	if kwargs.has_key('logX'):
		logX = kwargs.pop('logX')
	else:
		logX = False

	if kwargs.has_key('logY'):
		logY = kwargs.pop('logY')
	else:
		logY = False

	if logX and logY:
		P.loglog(x, y, *args, **kwargs)
	elif logX:
		P.semilogx(x, y, *args, **kwargs)
	elif logY:
		P.semilogy(x, y, *args, **kwargs)
	else:
		P.plot(x, y, *args, **kwargs)

	P.grid(True)
	P.xlabel(xlabel)
	P.ylabel(ylabel)

	
def waveImagePlot(plotWave, select, ranges = None, **kwargs):
	"""Display a 2D imageplot of the selected dataset in plotWave.
	
	This function uses P.imshow to display an image plot. If the given
	wave has more than two dimensions, 
	L{DataStructures.waveReduceDimensions} is called to get a 2D wave.
	If this is not possible, an error will occur.
	
	@param plotWave:	The wave to be plotted from. Has to be two
	dimensional or the additional dimensions have to have length one.
	@type plotWave:	L{M.Wave}
	
	@param select:	Controls which dataset to plot. See L{M.waveGetData}
	@type select:	String or Integer"""
	if plotWave.nDims > 2 :
		wave = DataStructures.waveReduceDimensions(plotWave)
	else:
		wave = plotWave
	
	assert wave.nDims == 2
	
	data, dataLabel = DataStructures.waveGetData(wave, select)
	
	def borders(dim):
		"""Find minimum and maximum coordinate values.
		
		This function finds the borders of the domain described by
		the two dimensional wave. It returns the corrected values
		that can be used directly with P.imshow(... extent=...)."""
		x0 = wave.x0[dim]
		dx = wave.dx[dim]
		return (x0 - dx / 2, \
			x0 + dx * wave.shape[dim] - dx / 2)
	
	if ranges:
		kwargs['vmin'], kwargs['vmax'] = ranges
	else:
		kwargs['vmin'], kwargs['vmax'] = imageScaleRanges(data)
	
	# ymax and ymin have to be exchanged because imshow works
	# matrixlike:
	(ymax, ymin) = borders(0)
	(xmin, xmax) = borders(1)
	kwargs['extent'] = [xmin, xmax, ymin, ymax]
		
	P.imshow(data, **kwargs)
	
	P.ylabel(wave.coordinateLabels[0])
	P.xlabel(wave.coordinateLabels[1])
	P.title(dataLabel)

def waveContourPlot(wave, selection, numberOfContours, **kwargs):
	"""Display 2d-Contours.
	
	possible keyword arguments are those of matplotlib.contour
	and:
	
	smooth:
	Float
	default 1.0
	Wave is interpolated so that
	resolution is increased by this factor.
	
	@param wave: The data to plot.
	@type wave: L{DataStructures.Wave}
	
	@param selection: The dataset to use.
	@type selection: String or Integer
	
	@param numberOfContours: The number of equally spaced contour
	lines to plot
	@type numberOfContours: positive Integer
	
	@return: The matplotlib contour object. Can be used for labeling.
	@rtype: matplotlib.contour.ContourSet"""
	wave = DataStructures.waveReduceDimensions(wave)
	assert wave.nDims == 2
	
	if kwargs.has_key('smooth'):
		smooth = kwargs.pop('smooth')
	else:
		smooth = 1.0
	
	data, dataLabel = DataStructures.waveGetData(wave, selection)
	wave = Wave(data[N.newaxis], [dataLabel], wave.x0, wave.dx, \
		wave.coordinateLabels)
	
	start = wave.x0
	stop = start + (N.array(wave.shape) - 1) * wave.dx
	dx = N.abs(wave.dx / smooth)
	interpolated = DataStructures.generateWaveStartStop(start, stop, \
		dx, 'straight', coordinateLabels=wave.coordinateLabels)
	interpolated = DataStructures.waveResample(wave, interpolated)
	
	data = DataStructures.waveGetData(interpolated, selection)[0]
	x, y = DataStructures.waveGetCoordinates(interpolated)
	contour = P.contour(x, y, data, numberOfContours, **kwargs)
	P.xlabel(wave.coordinateLabels[0])
	P.ylabel(wave.coordinateLabels[1])
	P.title(dataLabel)
	return contour

def waveScalarCut(wave, dataSelect, setOrigin = False):
	
	assert wave.nDims == 3
	# If a dimension has length one, the scalar cut plane will run into
	# a severe error.
	assert (N.array(wave.shape) > 1).all(), \
		"Every dimension needs to have a length > 1"
	
	import enthought.mayavi.tools.pipeline
	
	src = Utilities.waveToArraySource(wave, dataSelect, setOrigin)
	
	enthought.mayavi.tools.pipeline.scalar_cut_plane(src)

def waveSurfacePlot(zWave, zDataSelect, zAspect = None):
	"""Make a three dimensional height profile of 2d data.
	
	This function uses mlab to create a three dimensional surface
	representation of the data in zWave. All values are multplied with
	a factor of 1e6 so that data with micro meter scaling have nice
	axes.
	
	@param zWave: Defines the height profile.
	@type zWave: 2d-L{DataStructures.Wave}
	
	@param zDataSelect: Defines which dataset of zWave to use.
	@type zDataSelect: String or Integer
	
	@param zAspect: Defines rescaling of the z-values. If default value
	'None' is passed, the raw z-values are used. Otherwise the z-values
	are scaled so that the maximum height in z is zAspect times the
	maximum range in x or y.
	@type zAspect: Float.
	
	@return: The mlabFigure containing the plot.
	@rtype: mlab.Figure"""
	
	from enthought.mayavi import mlab
	w = DataStructures.waveReduceDimensions(zWave)
	assert w.nDims == 2
	w = DataStructures.waveConvertToPositiveDx(w)
	
	x, y = DataStructures.waveGetCoordinates(w)
	
	x *= 1e6
	y *= 1e6

	z, label = DataStructures.waveGetData(w, zDataSelect)
	
	# z *= would change the zWave
	z = z * 1e6
	
	if zAspect is not None:
		xRange = x.max() - x.min()
		yRange = y.max() - y.min()
		maxRange = max(xRange, yRange)
		zRange = z.max() - z.min()
		z *= zAspect * maxRange / zRange
	
	surf = mlab.surf(x, y, z)

def waveDisplacementSurface(displacementWave, selection, \
	fill = False, scalarWave = None, scalarDataSelect = None, \
	mlabFigure = None):
	
	pointWave = \
		M.waveConvertDisplacementsToPoints(displacementWave, selection)
	w = DataStructures.waveReduceDimensions(pointWave)
	assert w.nDims == 2
	points = w.data * 1e6
	
	if scalarWave:
		if scalarWave.nDims > 2:
			s = DataStructures.waveReduceDimensions(scalarWave)
		else:
			s = scalarWave
		assert s.nDims == 2
		
		scalar, label = DataStructures.waveGetData(s, scalarDataSelect)
		
	else:
		scalar = points[2]

	if not mlabFigure:
		mlabFigure = mlab.figure()
	
	if fill:
		mesh = mlab.Surf(points[0], points[1], points[2], scalar)
	else:
		mesh = mlab.Mesh(points[0], points[1], points[2])

	mlabFigure.add(mesh)
	return mlabFigure

def animateTVTK(mlabFigure, dphi, dirName):
	"""
	
	@param mlabFigure: The handle of the mlab/TVTK figure window to be
	used for the animation.
	@type mlabFigure:	enthought.tvtk.tools.mlab.Figure
	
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

class Chaco2dPlot:
	"""Class for interfacing to Chaco library 2D-Plots.
	
	This class can be used when the Chaco library shall be used to
	display an image plot of a 2D-data structure. It cannot be used
	'standalone' but it has to be placed inside a wx-object."""
	
	def __init__(self):
		"""Constructor."""
		
		self.data = chaco.ArrayPlotData()
		self.data.set_data('data', N.zeros((2,2)))
		
		self.plot = chaco.Plot(self.data)
		img_plot = self.plot.img_plot('data', colormap = chaco.jet)[0]
		self.flip(False)
		
		# include pan and zoom tools
		self.plot.tools.append(PanTool(self.plot))
		zoom = ZoomTool(component=self.plot, tool_mode="box", always_on=False)
		self.plot.overlays.append(zoom)
	
	def getWxWindow(self, parent):
		"""Get the wx object that can be placed in a wx Sizer.
		
		Use this method to get a wxWindow object that you can place
		inside your custom wxFrame to see the Chaco 2d plot.
		
		@param parent: The parent wx object that will contain the plot.
		@type parent: wxWindow
		
		@return: An object that contains this plot.
		@rtype: wxWindow"""
		return Window(parent, -1, component = self.plot).control
	
	def setData(self, array):
		"""Display new data.
		
		This method updates the plot with the given data.
		
		@param data: The data to be displayed.
		@type data: 2D-N.array"""
		self.array = array
		if self.y_direction == 'flipped':
			self.data.set_data('data', array)
		else:
			self.set_data('data', array[-1::-1])
		self.plot.request_redraw()
	
	def setWave(self, wave, selection):
		"""Display new data and update axes.
		
		This method displays the data in the selected dataset of the
		given wave and updates the axes accordingly.
		
		@param wave: The object that holds the data to be displayed.
		@type wave: 2D-L{DataStructures.Wave}
		
		@param selection: The dataset to be displayed.
		@type selection: Integer or String"""
		
		w = DataStructures.waveConvertToPositiveDx(wave)
		self.setData(DataStructures.waveGetData(w, selection)[0])
		
		ymin, xmin = w.x0
		ymax, xmax = w.x0 + w.shape * w.dx
		
		self.xExponent = int(N.log10(N.abs((xmin, xmax)).max())) - 1
		self.yExponent = int(N.log10(N.abs((ymin, ymax)).max())) - 1
		
		x = (10 ** -self.xExponent) * \
			(w.x0[1] + (w.dx[1] * N.arange(w.shape[1])))
		y = (10 ** -self.yExponent) * \
			(w.x0[0] + (w.dx[0] * N.arange(w.shape[0])))
		grid = self.plot.range2d.sources[0]
		grid.set_data(xdata = x, ydata = y)
		
		self.plot.y_axis.title = \
			w.coordinateLabels[0] + ' * 10^' + repr(self.yExponent)
		self.plot.x_axis.title = \
			w.coordinateLabels[1] + ' * 10^' + repr(self.xExponent)
	
	def setPlanAspectRatio(self):
		"""Adjust the plot so that scaling is equal in both axes.
		
		This method decreases the plot size in one dimension so that
		the scaling of both axes is equal."""
		
		p = self.plot.plots['plot0'][0]
		x = self.plot.range2d.x_range.high - \
			self.plot.range2d.x_range.low
		y = self.plot.range2d.y_range.high - \
			self.plot.range2d.y_range.low
		x *= 10 ** self.xExponent
		y *= 10 ** self.yExponent		
		
		scaleX = self.plot.width / x
		scaleY = self.plot.height / y
		
		if scaleY < scaleX:
			self.plot.width = scaleY * x
		else:
			self.plot.height = scaleX * y
		
		self.plot.request_redraw()
	
	def flip(self, flip = True):
		if flip:
			self.y_direction = 'normal'
		else:
			self.y_direction = 'flipped'
	
	def setColorRange(self, low = 'auto', high = 'auto'):
		"""
		
		Plot is not updated automatically.
		
		@param low: low limit
		@type low: 'auto' or Float
		
		@param high: high limit
		@type high: 'auto' or Float"""
		
		p = self.plot.plots['plot0'][0]
		p.color_mapper.range.high = high
		p.color_mapper.range.low = low
	
	def setColorMap(self, mapName):
		"""Set the color map.
		
		@param mapName: A color map defined by Chaco. Examples:
		'jet', 'gray', 'hot', 'gist_earth'.
		@type mapName: String"""
		img = self.plot.plots['plot0'][0]
		range = img.color_mapper.range
		map = chaco.color_map_name_dict[mapName]
		img.color_mapper = map(range)
		img.request_redraw()
		
	def setXYData(self, wave, xSelection, ySelection):
		"""sets xy-data that can then be plotted.
		
	    @param wave: L{wave} containing 1d data
	    @type wave: L{wave}
	    
	    @param x/ySelection: selects the x/y-data
	    @type x/ySelection: integer  """
		x = wave.data[xSelection,:] * 10 ** -self.xExponent
		y = wave.data[ySelection,:] * 10 ** -self.yExponent
		self.data.set_data('x', x)
		self.data.set_data('y', y)
	
	def plotXYData(self, color='black'):
		"""Overlays an xy-plot with the correct scaling.
	    
	    @param color: color of the plot
	    @type color: string"""
		
		if self.y_direction == 'flipped':
			self.plot.plot(('y','x'), color = color)
		else: 
			self.plot.plot(('x','y'), color = color)
		self.plot.request_redraw()
	
	def setXYDataPoint(self, index):
		""" """
		x = self.data.get_data('x')
		y = self.data.get_data('y')
		self.data.set_data('x-point',N.array([x[index]]))
		self.data.set_data('y-point',N.array([y[index]]))
		
	def plotXYDataPoint(self, color='black'):
		""" """
		if self.y_direction == 'flipped':
			self.plot.plot(('y-point','x-point'), type='scatter', \
						   color = color, marker = 'cross', marker_size=6)
		else: 
			self.plot.plot(('x-point','y-point'), type='scatter', \
						   color = color, marker='cross', marker_size=6)
		self.plot.request_redraw()

class Wave2dWindow(wx.Frame):
	"""Window to display 2-D Waves.
	
	Objects of this class are wx windows that have an associated
	L{DataStructures.Wave} objects with two dimensions. The data of the
	Wave is displayed as an image plot. When the Wave's data changes,
	only the contents of the image plot are changed using update().
	The scaling remains the same so that updating is relatively fast.
	Thus, this window can be used for live displays of 2d data."""
	def __init__(self, pos, size, title):
		wx.Frame.__init__(self, parent = M.getShell(), \
			size = size, \
			pos = pos, title = title, style = wx.CAPTION | \
			wx.MINIMIZE_BOX | wx.SYSTEM_MENU | wx.RESIZE_BORDER)
		
		self.plot = Chaco2dPlot()
		
		sizer = wx.BoxSizer(wx.VERTICAL)
		sizer.Add(self.plot.getWxWindow(self), 1, flag = wx.EXPAND)
		self.SetSizer(sizer)
		
		self.wave = None
		self.selection = 0
		
		self.Show()
	
	def setWave(self, wave):
		self.wave = wave
		self.plot.setWave(wave, self.selection)
	
	def setSelection(self, selection):
		self.selection = selection
	
	def update(self):
		data, label = \
			DataStructures.waveGetData(self.wave, self.selection)
		
		self.plot.setData(data)

class SlicerPanel(GladeSlicerPanel):
	"""Panel that controls slicing of a L{DataStructures.Wave} object.
	
	This panel can be included to a wxFrame and can be used to control
	the slicing of a n-dimensional L{DataStructures.Wave} object."""
	
	def __init__(self, slicer, coordinateLabels, dataLabels):
		"""Constructor.
		
		@param slicer: The slicer that is controlled by this panel. At
		the moment only Chaco2dSlicer is available.
		@type slicer: Chaco2dSlicer
		
		@param coordinateLabels: The labels of the different dimensions
		that can be sliced.
		@type coordinateLabels: List of Strings
		
		@param dataLabels: The labels of the datasets of the
		L{DataStructures.Wave} object to be sliced."""
		
		GladeSlicerPanel.__init__(self, parent = slicer)
		
		self.slicer = slicer
		self.dimensionListBox.SetItems(coordinateLabels)
		self.datasetListBox.SetItems(dataLabels)
		self.datasetListBox.SetSelection(0)
	
	def setIndexRange(self, range):
		"""Set the possible range of indices for the current dimension.
		
		Affects the index slider and the indes spin control.
		
		@param range: (low, high)
		@type range: two-element list of integers"""
		self.indexSlider.SetRange(0, range - 1)
		self.indexSpinCtrl.SetRange(0, range - 1)
	
	def onDimension(self, evt):
		"""Event handler for dimension change.
		
		Calls self.slicer.setDimension."""
		self.slicer.setDimension(self.dimensionListBox.GetSelection())
	
	def setDimension(self, dimension):
		"""Sets the dimension selection to the given dimension index.
		
		@param dimension: The dimension to be set.
		@type dimension: Integer"""
		self.dimensionListBox.SetSelection(dimension)
	
	def onSlider(self, evt):
		"""Event handler for the index slider.
		
		Updates the index spin control and calls
		self.slicer.setIndex."""
		
		index = self.indexSlider.GetValue()
		self.indexSpinCtrl.SetValue(index)
		
		self.slicer.setIndex(index)
	
	def onIndex(self, evt):
		"""Event handler for the index spin control.
		
		Updates the index slider and calls self.slicer.setIndex."""
		index = self.indexSpinCtrl.GetValue()
		self.indexSlider.SetValue(index)
		
		self.slicer.setIndex(index)
	
	def setIndex(self, index):
		"""Update the index slider and index spin control.
		
		@param index: The index to be set.
		@type index: Integer"""
		self.indexSpinCtrl.SetValue(index)
		self.indexSlider.SetValue(index)
	
	def onValue(self, evt):
		"""Event handler for value text control.
		
		Calls self.slicer.setValue"""
		value = float(self.valueTextCtrl.GetLineText(0))
		self.slicer.setValue(value)
	
	def setValue(self, value):
		"""Update the value text control.
		
		@param value: The value to be displayed.
		@type value: Float"""
		self.valueTextCtrl.SetValue('%.3e' % value)
	
	def onTranspose(self, evt):
		"""Event handler for transpose check box.
		
		Calls self.slicer.setTransposition"""
		transpose = \
			[False, True][self.transposeCheckBox.Get3StateValue()]
		self.slicer.setTransposition(transpose)
	
	def setTranspose(self, transpose):
		"""Update transpose check box.
		
		@param transpose: The transposition mode to be displayed.
		@type transpose: Bool"""
		state = {True : 1, False : 0}[transpose]
		self.transposeCheckBox.Set3StateValue(state)
	
	def onDataset(self, evt):
		"""Event handler for dataset selection.
		
		Calls self.slicer.setDataset"""
		datasetIndex = self.datasetListBox.GetSelection()
		self.slicer.setDataset(datasetIndex)
	
	def onPlan(self, evt):
		"""Event handler for plan button
		
		Calls self.slicer.plot.setPlanAspectRatio"""
		self.slicer.plot.setPlanAspectRatio()
	
	def setFlip(self, flip):
		state = {True : 1, False : 0}[flip]
		self.flipCheckBox.Set3StateValue(state)
	
	def onFlip(self, evt):
		flip = [False, True][self.flipCheckBox.Get3StateValue()]
		self.slicer.setFlip(flip)
	
	def onColorScale(self, evt):
		ranges = [0,0]
		for i in range(2):
			radioBox = [self.lowRadioBox, self.highRadioBox][i]
			sel = ['auto', 'globalAuto', 'user'][radioBox.GetSelection()]
			if sel == 'user':
				textBox = [self.lowTextCtrl, self.highTextCtrl][i]
				ranges[i] = float(textBox.GetValue())
			else:
				ranges[i] = sel
			
		self.slicer.setColorRange(ranges[0], ranges[1],
			updateGUI = False)
	
	def onChangeColormap(self, evt):
		mapName = self.colorMapComboBox.GetValue()
		self.slicer.plot.setColorMap(mapName)
	
	def updateColorSettings(self, low, high):
		for i in range(2):
			value = [low, high][i]
			radioBox = [self.lowRadioBox, self.highRadioBox][i]
			if value == 'auto':
				radioBox.SetSelection(0)
			elif value == 'globalAuto':
				radioBox.SetSelection(1)
			else:
				radioBox.SetSelection(1)
				textCtrl = [self.lowTextCtrl, self.highTextCtrl][i]
				textCtrl.SetValue('%.3e' % value, 3)	
	
	def onSave(self, evt):
		name = self.nameTextCtrl.GetValue()
		self.slicer.saveSlice(name)
	
	def onAddCursor(self, evt):
		self.slicer.addCursor(fast = True)
	
	def onRefreshCursors(self, evt):
		self.slicer.refreshCursors()

class Chaco2dSlicer(wx.Frame):
	"""Class that combines a Chaco2dPlot with a SlicerPanel so that 3d
	L{DataStructures.Wave} objects can be sliced"""
	
	def __init__(self, wave, dimension = 0, size = (400, 400), \
		pos = (0,0), title = 'Slice', theoryController = None):
		"""Constructor.
		
		@param wave: The data to be sliced.
		@type wave: 3d-L{DataStructures.Wave}
		
		@param dimension: The dimension in which the slicing shall be
		performed. Can be changed by the user later.
		@type dimension: Integer
		
		@param size: The size of the window in pixels.
		@type size: (width, height)
		
		@param pos: The position of the window.
		@type pos: (x, y)
		
		@param title: The title of the window.
		@type title: String"""
		wx.Frame.__init__(self, parent = None, size = size, pos = pos, \
			title = title)
		self.SetAutoLayout(False)
		
		self.plot = Chaco2dPlot()
		self.plotWindow = self.plot.getWxWindow(parent = self)
		
		self.indexTrajectory = False
		
		self.control = \
			SlicerPanel(self, wave.coordinateLabels, wave.dataLabels)
		
		sizer = wx.FlexGridSizer(rows = 1, cols = 2)
		sizer.AddGrowableCol(0)
		sizer.AddGrowableRow(0)
		sizer.Add(self.plotWindow, 1, wx.EXPAND)
		sizer.Add(self.control, 1, wx.EXPAND)
		self.SetSizer(sizer)
		
		if theoryController == None:
			self.control.nameTextCtrl.Disable()
		#	self.control.saveButton.Disable()
		
		self.theoryController = theoryController
		
		self.Show()
		
		self.cursors = []
		
		self.colorRanges = [['globalAuto', 'globalAuto'] \
			for d in range(len(wave.dataLabels))]
			
		self.currentSliceValues = wave.x0.copy()
		self.currentTransposition = N.ones(wave.nDims) == 0
		self.currentFlip = self.currentTransposition.copy()
		self.currentDataset = 0
		self.wave = wave
		
		self.updateColorRange()
		
		self.setDimension(dimension)
		self.control.setDimension(dimension)
	
	def setDimension(self, dimension):
		"""Set the slicing dimension.
		
		The slicing dimension is the dimension that disappears during
		slicing.
		
		@param dimension: The index of the dimension to slice in.
		@type dimension: Integer"""
		
		assert type(dimension) is int
		
		self.currentDimension = dimension
		value = self.currentSliceValues[dimension]
		self.setValue(value)
		self.control.setValue(value)
		self.control.setIndexRange(self.wave.shape[dimension])
		self.control.setTranspose(self.currentTransposition[dimension])
		self.control.setFlip(self.currentFlip[dimension])
	
	def addCursor(self, ratioWave = None, fast = False):
		"""Synchronize slicing with another plot.
		
		This method generates a new M.MatplotlibCursor in the current
		matplotlib figure. It is associated with the slicing operation
		in the current dimension. Every time the slicing position in the
		current dimension is changed, the cursor is updated.
		
		If no ratioWave is given, the current slicing position is used
		as the cursor position directly.
		
		If a ratioWave is given, the current slicing position is used as
		an index to the given ratioWave and the value at that index is
		used as the cursor position.
		
		@param ratioWave: defines which slicing position in the slicing
		dimension corresponds to which cursor position in the
		assosciated plot window. Dataset 0 is used.
		@type ratioWave: 1-d L{DataStructures.Wave}"""
		
		position = self.currentSliceValues[self.currentDimension]
		self.cursors.append({
		 'cursor' : MatplotlibCursor(position, fast = fast),
		 'dimension' : self.currentDimension,
		 'ratio' : ratioWave})
		
	def addIndexTrajectory(self, trajectoryWave, xSelection, ySelection, \
						   color = 'red'):
		""" """
		if self.wave.coordinateLabels[self.currentDimension] == 'index':
			self.plot.setXYData(trajectoryWave, xSelection, ySelection)
			self.plot.setXYDataPoint(self.currentSliceValues[2])
			self.plot.plotXYDataPoint(color)
			self.indexTrajectory = True
		else: 
			print 'no no no'
	
	def refreshCursors(self):
		"""Refresh the background of the cursors.
		
		This method calls the setBackground method of all associated
		MatplotlibCursors. Use it when one of the matplotlib figure
		windows was resized or zoomed."""
		for cursor in self.cursors:
			cursor['cursor'].setBackground()
	
	def setIndex(self, index):
		"""Set the index in the slicing dimension to slice at.
		
		Alternative to L{setValue}.
		
		@param index: The index to slice at.
		@type index: Integer"""
		
		value = self.wave.x0[self.currentDimension] + \
			(self.wave.dx[self.currentDimension] * index)
		self.currentSliceValues[self.currentDimension] = value
		self.control.setValue(value)
		self.update()

	def setValue(self, value):
		"""Set the coordinate value to slice at.
		
		Alternative to L{setIndex}.
		
		@param value: The value in units of the slicing dimension to
		slice at.
		@type value: Float"""
		
		self.currentSliceValues[self.currentDimension] = value
		self.control.setIndex(DataStructures.waveCoordinatesToIndices( \
			self.wave, self.currentDimension, [value])[0])
		self.update()
	
	def setTransposition(self, transpose):
		"""Set the transposition of the current dimension
		
		@param transpose: Defines wether the slice of the current
		dimension shall be transposed or not.
		@type transpose: Bool"""
		
		self.currentTransposition[self.currentDimension] = transpose
		self.update()
	
	def setFlip(self, flip):
		self.currentFlip[self.currentDimension] = flip
		self.update()
	
	def setDataset(self, index):
		"""Set the dataset to be displayed.
		
		@param index: The index of the dataset to be displayed.
		@type index: Integer"""
		self.currentDataset = index
		self.updateColorRange()
		self.update()
	
	def setColorRange(self, low = 'globalAuto', high = 'globalAuto', \
		updateGUI = True):
		self.colorRanges[self.currentDataset] = [low, high]
		self.updateColorRange(updateGUI)
		self.update()
		
	def updateColorRange(self, updateGUI = True):
		low, high = self.colorRanges[self.currentDataset]
		if updateGUI:
			self.control.updateColorSettings(low, high)
		if low == 'globalAuto':
			low = N.min(self.wave.data[self.currentDataset])
		if high == 'globalAuto':
			high = N.max(self.wave.data[self.currentDataset])
		self.plot.setColorRange(low, high)
	
	def saveSlice(self, name):
		if not self.theoryController == None:
			self.theoryController.addWave(self.slice, name)
	
	def update(self):
		"""Compute slice and update display.
		
		This method does the slicing operation and sends the slice to
		the associated Chaco2dPlot object."""		
		start = self.currentSliceValues[self.currentDimension]
		step = self.wave.dx[self.currentDimension]
		stop = \
			self.currentSliceValues[self.currentDimension] + 0.5 * step
		width = 1
		self.slice = DataStructures.waveReduceDimensions( \
			DataStructures.waveSlice( \
			self.wave, self.currentDimension, start, stop, step, width))
		if self.currentTransposition[self.currentDimension]:
			self.slice = DataStructures.waveTranspose(self.slice, [1, 0])
		self.plot.flip(self.currentFlip[self.currentDimension])
		self.plot.setWave(self.slice, self.currentDataset)
		
		for c in self.cursors:
			if c['dimension'] == self.currentDimension:
				r = c['ratio']
				if r != None:
					position = r.data[0, start]
				else:
					position = start
			 	
			 	c['cursor'].setPosition(position)
			 	
		if self.indexTrajectory:
			self.plot.setXYDataPoint( \
				self.currentSliceValues[self.currentDimension])
			

class Chaco1dWindow(wx.Frame):
	def __init__(self, n, xlabel, ylabels, pos, size, title):
		wx.Frame.__init__(self, parent = M.getShell(), \
				size = size, pos = pos, title = title, \
				style = wx.CAPTION | wx.MINIMIZE_BOX | wx.SYSTEM_MENU)
		
		sizer = wx.BoxSizer(wx.VERTICAL)
		self.plots, self.plotWindows = [], []
		fontsize = 9
		self.data = chaco.ArrayPlotData()
		self.data.set_data('x', N.arange(100))
		for i in range(n):
			self.data.set_data('y' + repr(i), N.zeros(100))
			
			plot = chaco.Plot(self.data, padding = [50, 5, 5, 35])
			plot.plot(('x', 'y' + repr(i)))
			plot.x_axis.title = xlabel
			plot.x_axis.title_font.size = fontsize
			plot.y_axis.title = ylabels[i]
			plot.y_axis.title_font.size = fontsize
			self.plots.append(plot)

			plotWindow = enthought.enable.wx_backend.Window( \
				parent = self, component = plot)
			self.plotWindows.append(plotWindow)

			sizer.Add(plotWindow.control, 1, flag = wx.EXPAND)

		self.SetSizer(sizer)
		self.SetAutoLayout(True)

		self.Show()
	
	def render(self):
		pass
		#self.Refresh()
#		for plot in self.plots:
#			plot.request_redraw()
	
	def setXValues(self, values):
		self.data.set_data('x', values)

	def setYValues(self, values):
		for i in range(len(values)):
			self.data.set_data('y' + repr(i), values[i])

	def setXRange(self, ranges):
		for plot in self.plots:
			plot.range2d.x_range.low = ranges[0]
			plot.range2d.x_range.high = ranges[1]

	def setYRange(self, i, ranges):
		self.plots[i].range2d.y_range.low = ranges[0]
		self.plots[i].range2d.y_range.high = ranges[1]

class Wave1dPlotWindow(wx.Frame):
	def __init__(self, pos, size, title):
		wx.Frame.__init__(self, parent = M.getShell(), \
			size = size, pos = pos, title = title, style = wx.CAPTION | \
			wx.MINIMIZE_BOX | wx.SYSTEM_MENU | wx.RESIZE_BORDER)
		
		# choose some log-plot-compatible defaults:
		x = N.arange(1, 10)
		y = N.ones(9)
		
		# generate chaco plot
		plotdata = chaco.ArrayPlotData(x = x, y = y)
		plot = chaco.Plot(plotdata)
		plot.plot(("x", "y"), type = "line", color = "blue")
		self.plot = plot
		
		# give the chaco plot some nice features
		self.plot.tools.append(PanTool(self.plot))
		
		dragzoom = DragZoom(self.plot, drag_button="right")
		self.plot.tools.append(dragzoom)
		
		self.zoom = None
		
		# perform wx integration of chaco plot using enable
		sizer = wx.BoxSizer(wx.VERTICAL)
		plotWindow = Window(parent = self, component = plot)
		sizer.Add(plotWindow.control, 1, flag = wx.EXPAND)
		self.SetSizer(sizer)
		
		self.wave = None
		self.selection = None
		self.selectionChanged = False
		self.displayCursor = False
		
		self.logScale = {'x' : False, 'y' : False}
		self.yRange = (1, 2)
		
		self.wantUpdate = False
		timerId = wx.NewId()
		self.timer = wx.Timer(self, timerId)
		self.Bind(wx.EVT_TIMER, self._update, id = timerId)
		self.timer.Start(100.0, wx.TIMER_CONTINUOUS)
		
		self.Show()
	
	def setSelection(self, selection):
		self.selection = selection
		self.yLabelChanged = True
		
	def setWave(self, wave, xDataSelection = None):
		self.wave = wave
		
		if xDataSelection == None:
			x = DataStructures.waveGetCoordinates(wave)[0]
			label = wave.coordinateLabels[0]
		else:
			x, label = DataStructures.waveGetData(wave, xDataSelection)
		
		if self.logScale['x']:
			x = N.log10(x)
			labelPrefix = 'log '
		else:
			labelPrefix = ''
		
		self.plot.data.set_data('x', x)
		self.plot.x_axis.title = labelPrefix + label
		
	def update(self):
		self.wantUpdate = True
	
	def _update(self, evt):
		if not self.wantUpdate:
			return
		
		self.wantUpdate = False
		data, label = DataStructures.waveGetData( \
			self.wave, self.selection)
		
		if self.logScale['y']:
			data = N.log10(data)
			labelPrefix = 'log '
		else:
			labelPrefix = ''
		
		if self.yLabelChanged:
			self.plot.y_axis.title = labelPrefix + label
			self.yLabelChanged = False
			
		
			
		if self.displayCursor:
			self.plot.data.set_data('y', data)
			self.plot.data.set_data('cursorPos', N.array([self.wave.indices[0]]))
			self.plot.data.set_data('cursorValue', \
								    N.array([data[self.wave.indices[0]]]))
		else:
			self.plot.data.set_data('y', data)
		
		if not self.zoom:
			self.zoom = ZoomTool(self.plot)
			self.plot.overlays.append(self.zoom)
	
	def setScale(self, logX = False, logY = False):
		self.logScale['x'] = logX
		self.logScale['y'] = logY
		
		self.yLabelChanged = True
		if self.wave:
			self.setWave(self.wave)
		self.setYRange(self.yRange[0], self.yRange[1])
		
	def setXRange(self, low, high):
		"""Setting the x-range of the window."""
		
		self.xRange = (low, high)
		if self.logScale['x']:
			low = N.log10(low)
			high = N.log10(high)
		self.plot.range2d.x_range.low = low
		self.plot.range2d.x_range.high = high
	
	def setYRange(self, low, high):
		self.yRange = (low, high)
		if self.logScale['y']:
			low = N.log10(low)
			high = N.log10(high)
		self.plot.range2d.y_range.low = low
		self.plot.range2d.y_range.high = high
		
	def setPlotStyle(self, type = 'line', color = 'blue'):
		"""Sets the style of the plot. For this the current plot must be deleted 
		and a new one created because the shown graph is a plot object of a 
		certain type, e.g. a linePlot object. 
		This method only works as long one has only one plotted graph!
		
		@param type: type of the plotted graph, e.g. 'line', 'scatter',...
		@type type: string
		
		@param color: color of the plotted graph
		@type color: string"""
		
		self.plot.delplot('plot0')
		self.plot.plot(('x','y'), type = type, color = color)
		if not self.wave == None:
			self.update()
			
	def addCursor(self):
		"""Adds a cursor to the 1d plot.
		self.wave.indices is used for the cursor position!"""
		self.displayCursor = True
		
		data, label = DataStructures.waveGetData( \
			self.wave, self.selection)
		self.plot.data.set_data('cursorPos', \
		 							 N.array([self.wave.indices[0]]))
		self.plot.data.set_data('cursorValue', \
		 							 N.array([data[self.wave.indices[0]]]))
		# N.clip() of index necessary because it's initialized with -1
		  
		self.plot.plot(('cursorPos', 'cursorValue'), type = 'scatter', \
					   color = 'red', marker = 'circle', marker_size = 3)
				
	def setReferencePosition(self):
		"""Setting a reference position.
		Draws a red horizontal line in the plot at the last position."""
				
		pos = []
		value = self.wave.data[self.selection, self.wave.indices[0]-1]
		for i in xrange(self.wave.shape[0]):
			pos.append(value)
		self.plot.data.set_data('refPos', pos)
		self.plot.plot('refPos', type = 'line', color = 'red')
		
def plotLangevinCalibrationResults(results, \
	stiffness = True, sensitivity = True):
	
	numberOfDimensions = len(results['spectrum'].dataLabels)
	P.ioff()
	
	settings = Settings.Display
	if stiffness:
		P.figure( \
			settings.FigureNumbers.stiffnessCalibration, \
			figsize = settings.FigureParameters.longFigureSize)
		P.clf()
		
		for dim in range(numberOfDimensions):
			P.subplot(numberOfDimensions, 1, dim + 1)
			wave1dPlot(results['spectrum'], dim, \
				marker = '.', logX = True, logY = True)
			data, label = \
				DataStructures.waveGetData(results['spectrum'], dim)
			wave1dPlot(results['spectrumFit'], dim, \
				logX = True, logY = True)
			P.ylim(data.min(), data.max())
			description = 'f0: ' + repr(N.round( \
				results['cornerFrequency'][dim], decimals = 5))[:6] + \
				' Hz\n'
			description += 'k: ' + repr(N.round( \
				1e6 * results['stiffness'][dim], decimals = 2))[:5] + \
				' pN/um'
			P.text(0.1, 0.1, description, transform = P.gca().transAxes)
			
		summary = 'stiffness ratio:\n'
		for value in results['stiffnessRatio']:
			summary += repr(N.round(value, 2))[:4] + ', '
		P.text(0.1, 0.02, summary[:-2], transform = P.gcf().transFigure)
		
	if sensitivity:
		P.figure(\
			settings.FigureNumbers.sensitivityCalibration, \
			figsize = settings.FigureParameters.longFigureSize)
		P.clf()
		
		for dim in range(numberOfDimensions):
			P.subplot(numberOfDimensions, 1, dim + 1)
			potential = DataStructures.waveApply( \
				results['potential'][dim], infToNan)
			wave1dPlot(potential, 0, marker = '.')
			wave1dPlot(results['potentialFit'][dim], 0)
			description = 'sensitivity: ' + repr(N.round( \
				results['sensitivity'][dim]))[:10] + ' V/m'
			P.text(0.5, 0.8, description, \
				transform = P.gca().transAxes, ha = 'center')
	P.ion()
	P.show()
	
def plotContrastResults(results, selection):
	P.ioff()
	P.clf()
	P.subplot(3,1,1)
	l = results['layer']
	waveImagePlot(l, selection, (l.data.min(), l.data.max()))
	P.colorbar()
	P.subplot(3,1,2)
	wave1dPlot(results['line1'], selection)
	P.subplot(3,1,3)
	wave1dPlot(results['line2'], selection)
	description = 'contrast: \n' + repr(results['contrast'])
	P.text(0.1, 0.01, description, transform = P.gcf().transFigure)
	P.ion()
	P.show()

def plotApproachEvaluation(langevinCalibration, analyzedApproach):
	size = Settings.Display.FigureParameters.longFigureSize
	P.figure(figsize = size)

	P.subplot(3,1,1)
	wave1dPlot(langevinCalibration['spectrum'], 0, \
				logX=True, logY=True, marker = '.')
	wave1dPlot(langevinCalibration['spectrumFit'], 0, \
				logX=True, logY=True)

	P.subplot(3,1,2)
	wave1dPlot(langevinCalibration['potential'][0], 0, marker = '.')
	wave1dPlot(langevinCalibration['potentialFit'][0], 0)

	P.subplot(3,1,3)
	for l in analyzedApproach['stats'].dataLabels:
		if l.find('Fit') >= 0:
			wave1dPlot(analyzedApproach['stats'], l)
		else:
			wave1dPlot(analyzedApproach['stats'], l, marker = '.')

	sens = langevinCalibration['sensitivity'][0]
	ratio1 = analyzedApproach['meanSensitivity'] / sens
	ratio2 = analyzedApproach['quantileSensitivity'] / sens
	ratioText = 'mean ratio: %.3f\n' % ratio1
	ratioText += 'quantile ratio: %.3f' % ratio2
	P.text(0.1, 0.1, ratioText, transform = P.gcf().transFigure)
