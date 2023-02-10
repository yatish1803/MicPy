import wx
import enthought.chaco.api as chaco
from enthought.chaco.tools.api import ZoomTool
import enthought.enable.wx_backend

import numpy as N
import MicroscopyPython as M
from MicroscopyPython import DataStructures
from enthought.chaco.api import AbstractController, DataView, ArrayDataSource, ScatterPlot, LinePlot, LinearMapper
from enthought.chaco.tools.api import PanTool, ZoomTool
from enthought.chaco.svg_graphics_context import SVGGraphicsContext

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
			
	def __init__(self, pos, size, title):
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
		plotWindow = enthought.enable.wx_backend.Window( \
			parent = self, component = self.container)
		self.Sizer.Add(plotWindow.control, 1, flag = wx.EXPAND)
		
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
		
	def addTrace(self, type, color, indexDest):
		"""@param type: selects the plotting type scatter or line plot
		@type: string "scatter" or "line"
		
		@param color: selects the color of the scatter or line plot
		@type string: red, green, blue,lightgrey just try!!!
		
		@param indexDest = (containerNumber, plotNumber)
		@type 2D-list"""
		
		self.view = self.subContainerList[indexDest[0]]
		
		if (type == "scatter"):
			self.scatterList[indexDest[0]][indexDest[1]] = self.createScatter(color)
			self.view.add(self.scatterList[indexDest[0]][indexDest[1]])
			self.view.index_range.sources.append(self.scatterList[indexDest[0]][indexDest[1]].index)
			self.view.value_range.sources.append(self.scatterList[indexDest[0]][indexDest[1]].value)
			
		if (type == "line"):
			self.lineList[indexDest[0]][indexDest[1]] = self.createLine(color)
			self.view.add(self.lineList[indexDest[0]][indexDest[1]])
			self.view.index_range.sources.append(self.lineList[indexDest[0]][indexDest[1]].index)
			self.view.value_range.sources.append(self.lineList[indexDest[0]][indexDest[1]].value)
			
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
		
	def fastDataUpdate(self, newyValues, type, indexDest):
		"""for param and type look for setData and addTrace functions"""
				
		assert (newyValues.shape == self.xValues.shape )
		
		if (type == "scatter"):
			self.scatterList[indexDest[0]][indexDest[1]].value.set_data(newyValues)
			
		if (type == "line"):
			self.lineList[indexDest[0]][indexDest[1]].value.set_data(newyValues)
			
	def _update(self):
		#~ """To update the VTK WINDOWS"""
		self.SendSizeEvent()
		