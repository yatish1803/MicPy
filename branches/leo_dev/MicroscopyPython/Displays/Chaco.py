from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.wxGlade._Misc import GladeSlicerPanel
import Matplotlib as micpyplt
from chaco.api import DataView, ArrayDataSource, ScatterPlot, LinePlot, \
	LinearMapper
from chaco.tools.api import DragZoom, PanTool, ZoomTool
from enable.wx.image import Window
import MicroscopyPython as M
import chaco.api as chaco
import matplotlib.pyplot as P
import numpy as N
import wx


class Wave1dContainerWindow(wx.Frame):
	""" This class is written to visualize data in MicPy. The idea is to 
		provide the chaco plot library in an easy way.
				
		What's possible:
		
		- plotting several graphs besides each other in a arraylike structure 
			with a wished shape of columns and rows
		
		- plotting of several traces in one graph. These traces can be either 
			scatter- or linePlots.
			
		- removing these plots again.
		
		- these scatter- or linePlots can be design with the following 
		   parameters

					Parameters: 	DefaultValues
					- color 		(scatter: red // line: black)
					- markerStyle	(circle)
					- markerSize	(3)
					- axesLabel		(to be defined by setDataLabels function)
					- background	(white)
					
		- showing string values in the plot window
		
		- for online data visualizing it is possible to update every plot with
			new data. Remark: the new plot data has to have the same number of
			points as the old one because the x-axis is not changed.
			
		How it works: 
		
		1) 	The function setContainer has to be called. This function 
			initializes a wx-window and puts a chaco gridPlotContainer in it.
			The chaco gridPlotContainer works kind of the same like an array. 
			The parameters: rows and columns define how many plots can be put in 
			the container.
			A chaco DataView object is putted into every gridPlotContainer item.
			This facilitates plotting of more then one trace into one 
			gridPlotContainer item.
		2)  The funtion setData prepares the data stored in a wave for the chaco 
			plot. It uses the information out of the wave to produce the 
			x-Dataset. The y-Dataset is choosen out of the wave by the
			parameter dataSet.
		3)  The funtion addTrace puts the data wich was choosen by setData to 
			the gridPlotContainer. Typ defines if the plot is a scatter or a 
			line plot. Selects the gridPlotContainer item where to add the 
			new Trace.
		4) 	For further manipulating the plot the function setAxesLabel takes 
			strings to outline the axesLabel.
		5)	The funtion removeTrace removes a selected dataset at run-time.
		6)  The function addTextToPlot adds a textbox to the plot. So dataValues
			can be plotted to the graph 
		7)  fastDataUpdateis one of chacos-strenghts. Just change the y-Values 
			to be plotted and chaco uses its modularity to change the entire 
			plot quickly.
		
		In sum the user just has to initialize the gridPlotContainer with the
		right shape(setContainer). Then select the data (setData) to be plotted 
		and put the data into the wished gridPlotContainer item (addTrace).
		"""
			
	def __init__(self, pos=(-1,-1), size=(-1,-1), title='Wave1DContainer'):
		"""@param pos: Screen Position in pixel.   
		@type openFile: 2D-list

		@param size: Width and height  
		@type openFile: 2D-list
		
		@param title: Name of the wx.Frame.   
		@type openFile: String"""
		
		wx.Frame.__init__(self, parent = M.getShell(), \
			size = size, pos = pos, title = title, style = wx.CAPTION | \
			wx.MINIMIZE_BOX | wx.SYSTEM_MENU | wx.RESIZE_BORDER)
		
		# perform wx integration of chaco plot using enable
		sizer = wx.BoxSizer(wx.VERTICAL)
		self.SetSizer(sizer)
		self.subContainerList = []
		self.Show()
		
	def _generateContainer(self, shape):
		if len(self.Sizer.GetChildren()) > 0:
			self.Sizer.Remove(0)
		self.container = chaco.GridContainer(pading=40, fill_padding=True, \
			bgcolor="white", use_backbuffer=True, shape=shape, spacing=(0,0))
		plotWindow = Window(parent=self, component=self.container)
		self.Sizer.Add(plotWindow.control, 1, flag=wx.EXPAND)
		
	def setContainer(self, rows, columns, maxNumberOfPlotsPerWindow = 10):
		"""@param rows: Defines the number of horizontally alligned Graphs.   
		@type rows: Integer

		@param columns: Defines the number of vertically alligned Graphs.   
		@type columns: Integer
		
		@param maxNumberOfPlotsPerWindow: Defines the maximum number of traces \
											Plot. Default = 10	
		@type maxNumberOfPlotsPerWindow: Integer"""
				
		shape = (rows, columns)
		
		"""index will be used to initialize the gridPlotContainer. Later to 
		adress every plot"""
		
		self.index = (rows*columns, maxNumberOfPlotsPerWindow)
		self._generateContainer(shape)
		self.subContainerList = []
		
		for i in range(self.index[0]):
			self.subContainerList.append(DataView(border_visible = True))
		
		"""Add some standard tools to zoom and drag the plot around"""
		for i in range(self.index[0]):
			self.subContainerList[i].tools.append(PanTool(self.subContainerList[i]))
			self.subContainerList[i].overlays.append(ZoomTool(self.subContainerList[i]))
		
		self.scatterList = N.zeros(self.index).tolist()
		self.lineList = N.zeros(self.index).tolist()
		
	def setData(self, xValues, yValues):
		""" It is possible to give a numpy array with seperate yValues. 
		This makes sense if the wave is more dimensional.
				
		@param wave: Data to be plotted
		@type: WaveDataStructure
		
		@param dataSet: Selects the dataSet which is to be plotted
		@type: 1D-List"""
		
		assert yValues.shape == xValues.shape 
		
		self.yValues = yValues
		self.xValues = xValues
		
	def addTrace(self, plottype, color, indexDest):
		"""
		
		Parameters
		----------
		plottype : string
			Selects the plotting type scatter or line plot. Values can be 
			"scatter" or "line".
		color : string
			selects the color of the scatter or line plot. Values can be 
			red, green, blue, lightgrey,... Just try!
		indexDest : 2-tuple
			(containerNumber, plotNumber)
		"""
		
		self.view = self.subContainerList[indexDest[0]]
		
		if (plottype == "scatter"):
			self.scatterList[indexDest[0]][indexDest[1]] = \
				self.createScatter(color)
			self.view.add(self.scatterList[indexDest[0]][indexDest[1]])
			self.view.index_range.sources.append( \
				self.scatterList[indexDest[0]][indexDest[1]].index)
			self.view.value_range.sources.append( \
				self.scatterList[indexDest[0]][indexDest[1]].value)
			
		if (plottype == "line"):
			self.lineList[indexDest[0]][indexDest[1]] = self.createLine(color)
			self.view.add(self.lineList[indexDest[0]][indexDest[1]])
			self.view.index_range.sources.append( \
				self.lineList[indexDest[0]][indexDest[1]].index)
			self.view.value_range.sources.append( \
				self.lineList[indexDest[0]][indexDest[1]].value)
			
		self._writeSubsToGrid()
		
	def createScatter(self, color, markers = "circle", outline_color = "transparent"):
		"""marker types: triangle, square, circle
		   colors: red, green, blue,lightgrey just try"""
		
		return ScatterPlot(index = ArrayDataSource(self.xValues),\
							value= ArrayDataSource(self.yValues),\
							marker = markers,\
							marker_size=3,\
							color = color,\
							outline_color = outline_color,\
							index_mapper = LinearMapper(range=self.view.index_range),\
							value_mapper = LinearMapper(range=self.view.value_range))
							
	def createLine(self, color ="black"):
		
		return LinePlot(index = ArrayDataSource(self.xValues),
					value = ArrayDataSource(self.yValues),
					color = color,
					index_mapper = LinearMapper(range=self.view.index_range),
					value_mapper = LinearMapper(range=self.view.value_range))
	
	def setDataLabels(self, xAxisTitle, yAxisTitle, gridPlotNumber):
		
		"""@param xAxisTitle: yAxisTitle
		@type: string 
		
		@param yAxisTitle: y-Axis title
		@type: string		
		
		@param gridPlotNumber: to select the plot where the label belongs to
		@type integer"""
		
		self.subContainerList[gridPlotNumber].x_axis.title = xAxisTitle 
		self.subContainerList[gridPlotNumber].x_axis.title_spacing = 20
		self.subContainerList[gridPlotNumber].y_axis.title = yAxisTitle
		self.subContainerList[gridPlotNumber].x_axis.tick_label_formatter = lambda val: "%0.1e" %val
		
	def addTextToPlot(self, stringText, gridPlotNumber, align = "ur"):
		
		"""@param stringText: Just the string
		@type: string 
		
		@param gridPlotNumber: to select the plot where the text belongs to.
		@type: integer
		
		@param align: Where to put the text. Per default upperright corner("ur")
		@type string"""
		
		textBox =  chaco.TextBoxOverlay()
		textBox.text = stringText
		textBox.padding = 5
		textBox.align = align
		plot = self.subContainerList[gridPlotNumber].components[0]
		plot.overlays.append(textBox)
		
	def removeTrace(self, indexDest):
		
		"""@param indexDest: (containerNumber, plotNumber)
		@type: 2D-List"""
		
		self.view = self.subContainerList[indexDest[0]]
		self.view.remove(self.view.components[indexDest[1]])
		self._update()
		
	def _writeSubsToGrid(self):
		for i in range(len(self.subContainerList)):
			self.container.add(self.subContainerList[i])
		self._update()
		
	def fastDataUpdate(self, newyValues, plottype, indexDest):
		"""
		
		Paramters
		---------
		plottype : string
			Cf. setData() and addTrace().
		"""
				
		assert (newyValues.shape == self.xValues.shape )
		
		if (plottype == "scatter"):
			self.scatterList[indexDest[0]][indexDest[1]].value.set_data( \
				newyValues)
			
		if (plottype == "line"):
			self.lineList[indexDest[0]][indexDest[1]].value.set_data(newyValues)
			
	def _update(self):
		#~ """To update the VTK WINDOWS"""
		self.SendSizeEvent()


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
		self.plot.img_plot('data', colormap = chaco.jet)[0]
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
		@type wave: 2D-L{Wave.Wave}
		
		@param selection: The dataset to be displayed.
		@type selection: Integer or String"""
		
		w = Wave.waveConvertToPositiveDx(wave)
		self.setData(Wave.waveGetData(w, selection)[0])
		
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
		Range = img.color_mapper.range
		map = chaco.color_map_name_dict[mapName] #@Unused
		img.color_mapper = map(Range)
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
	L{Wave.Wave} objects with two dimensions. The data of the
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
		data, _ = \
			Wave.waveGetData(self.wave, self.selection)
		
		self.plot.setData(data)


class Chaco2dSlicer(wx.Frame):
	"""Class that combines a Chaco2dPlot with a SlicerPanel so that 3d
	L{Wave.Wave} objects can be sliced"""
	
	def __init__(self, wave, dimension = 0, size = (400, 400), \
		pos = (0,0), title = 'Slice', theoryController = None):
		"""Constructor.
		
		@param wave: The data to be sliced.
		@type wave: 3d-L{Wave.Wave}
		
		@param dimension: The dimension in which the slicing shall be
		performed. Can be changed by the user later.
		@type dimension: Integer
		
		@param size: The size of the window in pixels.
		@type size: (width, height)
		
		@param pos: The position of the window.
		@type pos: (x, y)
		
		@param title: The title of the window.
		@type title: String"""
		shell = M.getShell()
		wx.Frame.__init__(self, parent = shell, size = size, pos = pos, \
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
			for _ in range(len(wave.dataLabels))]
			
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
		@type ratioWave: 1-d L{Wave.Wave}"""
		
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
		self.control.setIndex(Wave.waveCoordinatesToIndices( \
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
	
	def getCurrentSliceWave(self):
		start = self.currentSliceValues[self.currentDimension]
		step = self.wave.dx[self.currentDimension]
		stop = self.currentSliceValues[self.currentDimension] + 0.5 * step
		width = 1
		sliceWave = Wave.waveReduceDimensions(Wave.waveSlice( \
			self.wave, self.currentDimension, start, stop, step, width))
		if self.currentTransposition[self.currentDimension]:
			sliceWave = Wave.waveTranspose(sliceWave, [1, 0])
		return sliceWave
	
	def update(self):
		"""Compute slice and update display.
		
		This method does the slicing operation and sends the slice to
		the associated Chaco2dPlot object."""
		start = self.currentSliceValues[self.currentDimension]
		self.slice = self.getCurrentSliceWave()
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
	
	def currentSliceImagePlot(self, ranges=None, fliphv=(False, True), \
			colorbar=True, **kwargs):
		"""
		Plots the current view with matplotlib via waveImagePlot().
		
		Parameters
		----------
		ranges : 2-tuple
			Color range (min, max).
		fliphv : Boolean 2-tuple
			Flip horizontal or vertical. Default is (False, True).
		colorbar : Boolean
			If True, colorbar is added.
		
		Keyword arguments
		----------------- 
		interpolation : string
			Interpolation method. Refer to matplotlib.plot().
		others:
			All other keyword arguments are passed to waveImagePlot().
			
		See also
		--------
		waveImagePlot : Used under the hood.
		"""
		plotWave = self.getCurrentSliceWave()
		select = self.currentDataset
		kw = {'interpolation': 'none'}
		kw.update(kwargs)
		if ranges is None:
			mi = plotWave.data[select].min()
			ma = plotWave.data[select].max()
			ranges = (mi, ma)
		elif ranges == 'symmetric':
			mi = plotWave.data[select].min()
			ma = plotWave.data[select].max()
			mima = max(N.abs(mi), N.abs(ma))
			ranges = (-mima, mima)
		micpyplt.waveImagePlot(plotWave, select, ranges, **kw)
		fliph, flipv = fliphv
		if fliph:
			P.xlim(P.xlim()[-1::-1])
		if flipv:
			P.ylim(P.ylim()[-1::-1])
		if colorbar:
			P.colorbar()
			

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

			plotWindow = Window( \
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
	def __init__(self, pos=(-1,-1), size=(-1,-1), title='Wave1dPlot'):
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
		self.plot.tools.append(DragZoom(self.plot, drag_button="right"))
		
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
		self.doAutoScale = False
		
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
			x = Wave.waveGetCoordinates(wave)[0]
			label = wave.coordinateLabels[0]
		else:
			x, label = Wave.waveGetData(wave, xDataSelection)
		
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
		data, label = Wave.waveGetData( \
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
		
		data, _ = Wave.waveGetData( \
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
		for _ in xrange(self.wave.shape[0]):
			pos.append(value)
		self.plot.data.set_data('refPos', pos)
		self.plot.plot('refPos', type = 'line', color = 'red')

	def getXRange(self):
		xMin = self.plot.range2d.x_range.low
		xMax = self.plot.range2d.x_range.high
		
		return [xMin, xMax]
	
	def getYRange(self):
		yMin = self.plot.range2d.y_range.low
		yMax = self.plot.range2d.y_range.high
		
		return [yMin, yMax]
	
	def autoscale(self):
		min_x = self.plot.data.arrays['x'].min()
		max_x = self.plot.data.arrays['x'].max()
		d_x = max_x - min_x
		min_y = self.plot.data.arrays['y'].min()
		max_y = self.plot.data.arrays['y'].max()
		d_y = max_y - min_y
		self.setXRange(min_x - 0.1 * d_x, max_x + 0.1 * d_x)
		self.setYRange(min_y - 0.1 * d_y, max_y + 0.1 * d_y)

class SlicerPanel(GladeSlicerPanel):
	"""Panel that controls slicing of a L{Wave.Wave} object.
	
	This panel can be included to a wxFrame and can be used to control
	the slicing of a n-dimensional L{Wave.Wave} object."""
	
	def __init__(self, slicer, coordinateLabels, dataLabels):
		"""Constructor.
		
		@param slicer: The slicer that is controlled by this panel. At
		the moment only Chaco2dSlicer is available.
		@type slicer: Chaco2dSlicer
		
		@param coordinateLabels: The labels of the different dimensions
		that can be sliced.
		@type coordinateLabels: List of Strings
		
		@param dataLabels: The labels of the datasets of the
		L{Wave.Wave} object to be sliced."""
		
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


def savePlot(plot, filename, width, height, dpi=300):
	plot.outer_bounds = [width, height]
	plot.do_layout(force=True)
	gc = chaco.PlotGraphicsContext((width, height), dpi=dpi)
	gc.render_component(plot)
	gc.save(filename)