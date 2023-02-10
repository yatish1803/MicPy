#!/usr/bin/python
# -*- coding: latin-1 -*-

#===============================================================================
# ***** Display.py *****
# 
# This file contains utilities for displaying data on the screen.
#===============================================================================

from MicroscopyPython import Settings
from MicroscopyPython.Core import info, logError, atExit
from MicroscopyPython.wxGlade._Misc import GladePlotControl1dPanel
from time import sleep
from vtk.wx.wxVTKRenderWindow import wxVTKRenderWindow
import numpy as N
import vtk
import vtk.util.vtkConstants
import wx.lib.newevent
from scipy.fftpack.basic import istype


# VTK is a plotting library. In MicroscopyPython it is used for
# 3D-plots and for fast 2D-plots. The wx bindings are necessary
# because the rest of the MicroscopyPython GUI uses wx.

# create a new kind of wxEvent
# This event will be used to tell a VTKWindow to render
(VTKRenderEvent, EVT_VTK_RENDER) = wx.lib.newevent.NewEvent()
(VTKSceneToFileEvent, EVT_VTK_SCENE_TO_FILE) = wx.lib.newevent.NewEvent()

class wxVTKRenderWindowClick(wxVTKRenderWindow):
	def __init__(self, parent):
		wxVTKRenderWindow.__init__(self, parent, -1)
		
		self.leftPressed = False
		self.rightPressed = False
		
		# initialize the todo-lists to empty lists:
		
		# todoOnLeftDown is a todoOnce list. This means, that
		# functions are popped off this list when called.
		self.todoOnLeftDown = []
		self.todoOnCtrlLeftDown = []
		
		self.todoOnLeftDoubleClick = []
			
		self.todoOnRightDown = []
				
		# todoOnDrag is a todoOften list. This means, that functions
		# on this list are not popped off when they are called. Thus,
		# the user is responsible to clear this list when necessary.
		self.todoOnDrag = []
		
		# the same applies for the following:
		self.todoOnRightDrag = []
		self.todoOnWheel = []
		self.todoOnMotion = []
		self.todoOnCtrlWheel = []
		
		self.Bind(wx.EVT_MOUSEWHEEL, self.OnMouseWheel)
		self.Bind(wx.EVT_LEFT_DCLICK, self.OnLeftDoubleClick)
		
	def OnLeftDown(self, evt):
		"""Process left-click event.
		
		This method is automatically called when the window is clicked
		on with the left mouse button. It will find out the click
		position in pixels and give it to the first function listed in
		todoOnLeftDown. If todoOnLeftDown is empty, the position will
		be given to the functions in todoOnDrag."""
		
		self.leftPressed = True
		
		clickPos = N.asarray(evt.GetPosition().Get())
		
		if evt.ControlDown():
			list_ = self.todoOnCtrlLeftDown
		else:
			list_ = self.todoOnLeftDown
			
		try:
			if len(list_) > 0:
				function = list_[0]
				function(clickPos)
				list_.pop(0)
				return
		except:
			logError()
		
		# todoOnDrag is also processed when a click happens:
		self.OnMotion(evt)
	
	def OnLeftUp(self, evt):
		self.leftPressed = False
	
	def OnLeftDoubleClick(self, evt):
		clickPos = N.asarray(evt.GetPosition().Get())
		
		try:
			if len(self.todoOnLeftDoubleClick) > 0:
				function = self.todoOnLeftDoubleClick[0]
				function(clickPos)
				self.todoOnLeftDoubleClick.pop(0)
				return
		except:
			logError()
	
	def OnRightDown(self, evt):
		self.rightPressed = True
		
		clickPos = N.asarray(evt.GetPosition().Get())
		
		try:
			if len(self.todoOnRightDown) > 0:
				function = self.todoOnRightDown[0]
				function(clickPos)
				self.todoOnRightDown.pop(0)
				return
		except:
			logError()
	
	def OnRightUp(self, evt):
		self.rightPressed = False
	
	def OnMotion(self, evt):
		clickPos = N.asarray(evt.GetPosition().Get())
		
		try:
			for function in self.todoOnMotion:
				function(clickPos)
		except:
			logError()
		
		if self.leftPressed:
			try:
				for function in self.todoOnDrag:
					function(clickPos)
			except:
				logError()
		
		if self.rightPressed:
			try:
				for function in self.todoOnRightDrag:
					function(clickPos)
			
			except:
				logError()
	
	def OnMouseWheel(self, evt):
		clickPos = N.asarray(evt.GetPosition().Get())
		rotation = evt.GetWheelRotation()
		
		if evt.ControlDown():
			list = self.todoOnCtrlWheel
		else:
			list = self.todoOnWheel
		
		try:
			for function in list:
				function(rotation, clickPos)
		except:
			logError()
	
	def OnEnterWindow(self, evt):
		"""Overriding wxVTKRenderWindow.OnEnterWindow."""
		pass
	
	def OnLeaveWindow(self, evt):
		"""Overriding wxVTKRenderWindow.OnLeaveWindow."""
		pass
	

class VTKWindow(wx.Frame):
	"""Super class for various VTK-plotting windows.
	
	Derive from this class to build a specialized plotting window
	for example for 2D-plots or 3D-isosurface-plots."""
	def __init__(self, pos, size):
		"""Constructor.
		
		Call L{VTKWindow.layout()} to build up the window. This is
		necessary to be able to pass a 'control' that is incorporated
		into the window.
		
		@param pos: screen position
		@param size: screen size"""
				
		self.dynamicResize = False
		
		self.size = size
		
		self.win = wxVTKRenderWindowClick(self.panel)
		self.setSize(size)
		
		self.ren = vtk.vtkRenderer()
		self.win.GetRenderWindow().AddRenderer(self.ren)
		
		self.Bind(EVT_VTK_RENDER, self.onRender)
		self.Bind(EVT_VTK_SCENE_TO_FILE, self.onVtkSceneToFile)
		
		self.modified = False
		self.rendering = False
		
		self.lines = {}
		self.textDict = {}
		
		self.vtkWindowToImageFilter = vtk.vtkWindowToImageFilter()
		self.vtkWindowToImageFilter.SetInput(self.win._RenderWindow)
		self.vtkTiffWriter = vtk.vtkTIFFWriter()
		self.vtkTiffWriter.SetInput(self.vtkWindowToImageFilter.GetOutput())
		
		atExit(self.Close)
		
	def __del__(self):
		try:
			self.Close()
		except:
			pass
	
	def appendToTodoOnLeftDown(self, function):
		self.win.todoOnLeftDown.append(function)
		
	def appendToTodoOnRightDown(self, function):
		self.win.todoOnRightDown.append(function)
	
	def appendToTodoOnDrag(self, function, button = 'left'):
		if button == 'left':
			self.win.todoOnDrag.append(function)
		elif button == 'right':
			self.win.todoOnRightDrag.append(function)
	
	def appendToTodoOnCtrlLeftDown(self, function):
		self.win.todoOnCtrlLeftDown.append(function)
	
	def appendToTodoOnCtrlWheel(self, function):
		self.win.todoOnCtrlWheel.append(function)
	
	def clearTodoOnDrag(self, button = 'left'):
		if button == 'left':
			self.win.todoOnDrag = []
		elif button == 'right':
			self.win.todoOnRightDrag = []
	
	def clearTodoOnCtrlWheel(self):
		self.win.todoOnCtrlWheel = []
	
	def setSize(self, size):
		self.win.SetSize(size)
		if not self.dynamicResize:
			self.win.SetMinSize(size)
		
			
	def getClientAreaSize(self):
		"""Returns the pixel size of the wxWindow 'client area' in a tuple 
		(height, width)."""
		return (self.GetClientSize().GetHeight()-1, 
			self.GetClientSize().GetWidth()-1)
	
	def onRender(self, evt):
		self.win.Render()
		self.modified = False
		self.rendering = False
		self.vtkWindowToImageFilter.Modified()

	def render(self):
		if self.rendering:
			return
		self.rendering = True
		wx.PostEvent(self, VTKRenderEvent())
	
	def waitForRender(self):
		while self.rendering:
			info('VTK window: wait for render')
			sleep(0.05)
	
	def onVtkSceneToFile(self, evt):
		filename = evt.filename
		format_ = evt.format
		self.vtkTiffWriter.SetFileName(filename)
		if format_ == 'tiff':
			writer = self.vtkTiffWriter
		writer.Write()
		
	def vtkSceneToFile(self, filename, format='tiff'):
		assert format in ['tiff']
		wx.PostEvent(self, VTKSceneToFileEvent(filename = filename, \
			format = format))
	
	def generateLine(self, coordinates, name, color = (1,0,0)):
		"""
		
		@param coordinates:	The points the line should go through, in 
		pixel coordinates of shape [[x1,x2,...],[y1,y2,...]]
		@type coordinates:	2D numpy array
		
		@param name:	The name of the line. This name can be used to
		switch on and off the display of the line with L{showLine}.
		@type name:	String
		
		@param color: RGB(alpha) color encoding of the line, the alpha value
					  is optional
		@type color: 3-tuple or 4-tuple"""
		
		if name in self.lines.keys():
			# name is overwritten, remove old entry from display, because
			# this will be not possible any longer:
			self.showLine(name, show = False)
		
		# add z dimension to coordinates for vtk
		vtkCoords = N.vstack( \
					  (coordinates, N.zeros(coordinates.shape[1]))).transpose()
					  #(coordinates, 10*N.ones(coordinates.shape[1]))).transpose()
		
		points = vtk.vtkPoints()
		for point in vtkCoords:
			points.InsertNextPoint(point)
		
		numberOfPoints = len(vtkCoords)
		
		connections = vtk.vtkCellArray()
		connections.InsertNextCell(numberOfPoints)
		for i in range(numberOfPoints):
			connections.InsertCellPoint(i)
		
		line = vtk.vtkPolyData()
		line.SetPoints(points)
		line.SetLines(connections)
		
		#mapper = vtk.vtkPolyDataMapper()
		
		mapper = vtk.vtkPolyDataMapper2D()
		mapper.SetInput(line)
		self.lines[name] = vtk.vtkActor2D()
		#self.lines[name] = vtk.vtkActor()
		self.lines[name].SetMapper(mapper)
		# vtkActor2D.GetProperty() creates a property, if it does not
		# already exist; setColor() uses RGB encoding
		self.lines[name].GetProperty().SetColor( \
			color[0], color[1], color[2])
		# Set opacity if color tuple has four values
		if len(color)==4:
			self.lines[name].GetProperty().SetOpacity(color[3])
		
		self.showLine(name, show = True)
	
	def showLine(self, name, show = True):
		"""
		
		@param name: The name of the lines to be shown or removed.
		@type name: string
		
		@param show: If True, the line is drawn, if False, the line is
		removed from the screen.
		@type show:	Bool"""
		
		if show:
			self.ren.AddActor2D(self.lines[name])
		else:
			try:
				self.ren.RemoveActor2D(self.lines[name])
			except KeyError:
				pass
				#log('VTKWindow: Line "' + name + '" does not exist.')
	
	def generateSquare(self, corners, name, color = (1,0,0)):
		"""Generates square-shaped polygon with the help of
		method generateLine.
		
		@param corners: Corner points of square in pixel coordinates 
		of shape [[x1,x2],[y1,y2]].
		@type corners:	2D numpy array
		@param name: The name of the square. This name can be used to
		switch on and off the display of the line with L{showLine}.
		@type name:	String"""
		
		x1 = corners[0,0]
		x2 = corners[0,1]
		y1 = corners[1,0]
		y2 = corners[1,1]
		coords = N.array([[x1,x2,x2,x1,x1],[y1,y1,y2,y2,y1]])
		self.generateLine(coords, name, color)
	
	def generateCross(self, center, size, name, color = (1,0,0)):
		"""Generates on ore more cross-shaped polygons.
		
		@param center: center points of crosses in pixel coordinates 
		of shape [[x0,x1,...],[y0,y1,y2]].
		@type center:	2D numpy array
		@param size: width and heigth of the cross in pixels
		@type size: integer or NumPy array of shape (n,) where n is the number
		of crosses (center.shape[1] 
		@param name: The name of the cross. This name can be used to
		switch on and off the display of the line with L{showLine}.
		@type name:	String"""		
		if name in self.lines.keys():
			# name is overwritten, remove old entry from display, because
			# this will be not possible any longer:
			self.showLine(name, show = False)
		assert center.ndim == 2
		numberOfCrosses = center.shape[1]
		# third dimension holds 4 entries for cross coordinates 
		if N.isscalar(size):
			points = center[...,N.newaxis] + N.array( \
				[[[0,0,-size/2,+size/2]],[[-size/2,+size/2,0,0]]])
		else:
			assert size.shape == (center.shape[1],)
			points = center[...,N.newaxis] + N.array( \
				[[[0,0,-1,+1]],[[-1,+1,0,0]]]) * size[...,N.newaxis]/2
				
		vtkPoints = vtk.vtkPoints()
		for x,y in points.reshape(2,-1).T:
			vtkPoints.InsertNextPoint(x,y,0)
		lines = vtk.vtkCellArray()
		for i in xrange(numberOfCrosses):
			lines.InsertNextCell(2)
			lines.InsertCellPoint(i*4)
			lines.InsertCellPoint(i*4+1)
			lines.InsertNextCell(2)
			lines.InsertCellPoint(i*4+2)
			lines.InsertCellPoint(i*4+3)
		crosses = vtk.vtkPolyData()
		crosses.SetPoints(vtkPoints)
		crosses.SetLines(lines)
		mapper = vtk.vtkPolyDataMapper2D()
		mapper.SetInput(crosses)
		self.lines[name] = vtk.vtkActor2D()
		self.lines[name].SetMapper(mapper)
		self.lines[name].GetProperty().SetColor( \
			color[0], color[1], color[2])
		# Set opacity if color tuple has four values
		if len(color)==4:
			self.lines[name].GetProperty().SetOpacity(color[3])
		
		self.showLine(name, show = True)
		
	def generateCircle(self, center, radius, name, segments=100, \
			color=(1,0,0)):
		"""Generates one or more circle-shaped polygons. 
		
		@param center: center points of crosses in pixel coordinates 
		of shape [[x0,x1,...],[y0,y1,y2]].
		@type center:	2D numpy array
		@param radius: radius of the ring in pixel
		@type radius: integer
		@param segments: number of segments in which the circle will 
		be divided
		@type segments: integer
		@param name: name of the ring. This name can be used to
		switch on and off the display of the line with L{showLine}
		@type name: string"""
		if name in self.lines.keys():
			# name is overwritten, remove old entry from display, because
			# this will be not possible any longer:
			self.showLine(name, show=False)
		
		numCenter = center.shape[1]
		if N.isscalar(radius):
			radius = N.ones(numCenter) * radius
		else: 
			assert len(radius) == numCenter
		i = N.linspace(0, 2 * N.pi, segments)
		
		vtkPoints = vtk.vtkPoints()
		points = N.zeros((3,0))
		for (x0, y0), r in zip(center[:2].T, radius):
			coords = N.zeros((3, segments))
			coords[0] = x0 + r * N.cos(i)
			coords[1] = y0 + r * N.sin(i)
			points = N.hstack((points, coords))
		for point in points.T:
			vtkPoints.InsertNextPoint(point)
		
		vtkLines = vtk.vtkCellArray()
		for i in xrange(numCenter):
			vtkLines.InsertNextCell(segments)
			for j in xrange(segments):
				vtkLines.InsertCellPoint(i * segments + j)
			
		vtkCircles = vtk.vtkPolyData()
		vtkCircles.SetPoints(vtkPoints)
		vtkCircles.SetLines(vtkLines)
		
		mapper = vtk.vtkPolyDataMapper2D()
		mapper.SetInput(vtkCircles)
		
		self.lines[name] = vtk.vtkActor2D()
		self.lines[name].SetMapper(mapper)
		# vtkActor2D.GetProperty() creates a property, if it does not
		# already exist; setColor() uses RGB encoding
		self.lines[name].GetProperty().SetColor( \
			color[0], color[1], color[2])
		# Set opacity if color tuple has four values
		if len(color)==4:
			self.lines[name].GetProperty().SetOpacity(color[3])
		
		self.showLine(name, show = True)
		
	def generateEllipse(self, center, majAx, minAx, rotAngle, name, segments=100, \
			color=(1,0,0)):
		"""Generates one or more ellipse-shaped polygons. 
		
		@param center: center points of crosses in pixel coordinates 
		of shape [[x0,x1,...],[y0,y1,y2]].
		@type center:	2D numpy array
		@param majAx: major axis of ellipse in pixels
		@type majAx: float
		@param minAx: minor axis of ellipse in pixels
		@type minAx: float
		@param rotAngle: angle to x-axis in radians
		@type rotAngle: float
		@param segments: number of segments in which the circle will 
		be divided
		@type segments: integer
		@param name: name of the ring. This name can be used to
		switch on and off the display of the line with L{showLine}
		@type name: string"""
		if name in self.lines.keys():
			# name is overwritten, remove old entry from display, because
			# this will be not possible any longer:
			self.showLine(name, show=False)
		
		numCenter = center.shape[1]
		if N.isscalar(majAx):
			majAx = N.ones(numCenter) * majAx
		else: 
			assert len(majAx) == numCenter
		if N.isscalar(minAx):
			minAx = N.ones(numCenter) * minAx
		else: 
			assert len(minAx) == numCenter
		if N.isscalar(rotAngle):
			rotAngle = N.ones(numCenter) * rotAngle
		else: 
			assert len(rotAngle) == numCenter
			
		i = N.linspace(0, 2 * N.pi, segments)
		
		vtkPoints = vtk.vtkPoints()
		points = N.zeros((3,0))
		for (x0, y0), a, b, alpha in zip(center[:2].T, majAx, minAx, rotAngle):
			coords = N.zeros((3, segments))
			coords[0] = x0 + a*N.cos(alpha)*N.cos(i) - b*N.sin(alpha)*N.sin(i)
			coords[1] = y0 + a*N.sin(alpha)*N.cos(i) + b*N.cos(alpha)*N.sin(i)
			points = N.hstack((points, coords))
		for point in points.T:
			vtkPoints.InsertNextPoint(point)
		
		vtkLines = vtk.vtkCellArray()
		for i in xrange(numCenter):
			vtkLines.InsertNextCell(segments)
			for j in xrange(segments):
				vtkLines.InsertCellPoint(i * segments + j)
			
		vtkCircles = vtk.vtkPolyData()
		vtkCircles.SetPoints(vtkPoints)
		vtkCircles.SetLines(vtkLines)
		
		mapper = vtk.vtkPolyDataMapper2D()
		mapper.SetInput(vtkCircles)
		
		self.lines[name] = vtk.vtkActor2D()
		self.lines[name].SetMapper(mapper)
		# vtkActor2D.GetProperty() creates a property, if it does not
		# already exist; setColor() uses RGB encoding
		self.lines[name].GetProperty().SetColor( \
			color[0], color[1], color[2])
		# Set opacity if color tuple has four values
		if len(color)==4:
			self.lines[name].GetProperty().SetOpacity(color[3])
		
		self.showLine(name, show = True)
	
	
	def displayText(self, name, show=True, text='', color=(1,1,1), \
		position=(0,0), fontSize=18):
		position = N.array(position).reshape((2,-1))
		if type(text) != type([]):
			text = [text]
		if show:
			# name is overwritten, remove old entry from display, because
			# this will be not possible any longer:
			if self.textDict.has_key(name):
				for r in self.textDict[name]:
					self.ren.RemoveActor(r)
			# check if position array is empty
			if position.shape[1] == 0:
				return
			textRenderers = []
			for pos, t in zip(position.T, text):
				# create a text actor
				txt = vtk.vtkTextActor()
				txt.SetInput(str(t))
				txtprop=txt.GetTextProperty()
				txtprop.SetFontFamilyToArial()
				txtprop.SetFontSize(fontSize)
				txtprop.SetColor(color[0], color[1], color[2])
				# Set opacity if color tuple has four values
				if len(color)==4:
					txtprop.SetOpacity(color[3])
				txt.SetDisplayPosition(pos[0], pos[1])
				# assign actor to the renderer
				self.ren.AddActor(txt)
				textRenderers.append(txt)
			self.textDict[name] = textRenderers 
		else:
			try:
				self.ren.RemoveActor(self.textDict[name])
			except KeyError:
				pass #warning('VTKWindow: Removing of text actor failed.')
	
	def setCursorToCross(self):
		self.SetCursor(wx.StockCursor(wx.CURSOR_CROSS))
	
	def setCursorToArrow(self):
		self.SetCursor(wx.StockCursor(wx.CURSOR_ARROW))

class PlotControl1dPanel(GladePlotControl1dPanel):
	def __init__(self, vtk1dWindow, channel):
		GladePlotControl1dPanel.__init__(self, vtk1dWindow.controlPanel)
		self.window = vtk1dWindow
		self.channel = channel
	
	def onRangeText(self, evt):
		range_ = float(self.rangeTextCtrl.GetValue())
		self.window.setRangeAndOffset(self.channel, range = range_, \
			updateGUI = False)
	
	def onOffsetText(self, evt):
		offset = float(self.offsetTextCtrl.GetValue())
		self.window.setRangeAndOffset(self.channel, offset = offset, \
			updateGUI = False)
	
	def onRangeUp(self, evt):
		self.window.setRangeAndOffset(self.channel, \
			range = self.window.ranges[self.channel] + 1)
	
	def onRangeDown(self, evt):
		self.window.setRangeAndOffset(self.channel, \
			range = self.window.ranges[self.channel] - 1)
	
	def onOffsetUp(self, evt):
		self.window.setRangeAndOffset(self.channel, \
			offset = self.window.offsets[self.channel] + 1)
	
	def onOffsetDown(self, evt):
		self.window.setRangeAndOffset(self.channel, \
			offset = self.window.offsets[self.channel] - 1)


class VTK1dWindow(VTKWindow):
	"""Window for simple line plots using VTK.
	
	This class can be used to generate a window that holds some
	simple line plots arranged in a vertical way. All plots will
	have the same x-coordinates but different y-coordinates."""
	def __init__(self, n, xlabel, ylabels, \
		pos = (0, 0), size = (100, 100), name = 'VTK-1D'):
		"""Constructor.
		
		n: number of vertically arranged plots
		xlabel: label to be attached to the horizontal axis
		ylabels: list of labels for the vertical axes
		pos: screen position
		size: screen size, smaller than window size
		name: window name"""
		# parent should be gui.shellWindow, but this leads to
		# crashes in Linux, so we put a None for now.
		wx.Frame.__init__(self, None, title = name, pos = pos, \
			style = wx.CAPTION|wx.MINIMIZE_BOX|wx.SYSTEM_MENU|wx.RESIZE_BORDER)
		
		self.panel = wx.Panel(self, -1)
		
		VTKWindow.__init__(self, pos, size)
		
		self.controlPanel = wx.Panel(self)
		controlSizer = wx.BoxSizer(wx.VERTICAL)
		self.controls = []
		self.offsetMode = []
		for i in range(n):
			control = PlotControl1dPanel(self, i)
			linkChoices = [repr(j) for j in range(n)]
			linkChoices.remove(repr(i))
			linkChoices.insert(0, 'x')
			control.linkRadioBox = wx.RadioBox(control, -1, "link", \
				choices = linkChoices, majorDimension=2, \
				style=wx.RA_SPECIFY_COLS)
			control.linkRadioBox.Disable()
			control.Sizer.Add(control.linkRadioBox, 0, wx.EXPAND)
			controlSizer.Add(control, 1)
			self.controls.append(control)
			
			self.offsetMode.append( \
				['auto', 'zero'])
			
		self.controlPanel.SetSizer(controlSizer)
				
		self.sizer1 = wx.FlexGridSizer(rows = 1, cols = 2)
		self.sizer2 = wx.BoxSizer()
		
		self.sizer1.Add(self.controlPanel, 1, wx.EXPAND)
		self.sizer1.Add(self.panel, 1, wx.EXPAND)
		self.SetSizer(self.sizer1)
		
		self.sizer2.Add(self.win, 1, wx.EXPAND)
		self.panel.SetSizer(self.sizer2)
		
		self.SetSize(size)
		
		self.Show()
			
		# start implementing zero line:
		self.zeroLineXArray = vtk.vtkFloatArray()
		self.zeroLineX = N.array((0, 10), dtype = N.float32)
		self.zeroLineXArray.SetVoidArray(self.zeroLineX.data, 2, 1)
		
		self.zeroLineYArray = vtk.vtkFloatArray()
		self.zeroLineY = N.array((0,0 ), dtype = N.float32)
		self.zeroLineYArray.SetVoidArray(self.zeroLineY.data, 2, 1)
		
		self.zeroLineField = vtk.vtkFieldData()
		self.zeroLineField.AddArray(self.zeroLineXArray)
		self.zeroLineField.AddArray(self.zeroLineYArray)
		
		self.zeroLineDataObject = vtk.vtkDataObject()
		self.zeroLineDataObject.SetFieldData(self.zeroLineField)
				
		# The vtkFieldData holds all the data
		self.field = vtk.vtkFieldData()
		
		# The vtkDataObject is needed to pass the data in
		# self.field to the XYPlotActors.
		self.dataObject = vtk.vtkDataObject()
		self.dataObject.SetFieldData(self.field)
		
		# vtkFloatArray -> float32
		self.xArray = vtk.vtkFloatArray()
		self.field.AddArray(self.xArray)
		
		self.yArrays = []
		self.plotters = []
#		self.statistics = []
		for i in range(n):
					
			# vtkFloatArray -> float32
			yArray = vtk.vtkFloatArray()
			self.field.AddArray(yArray)
			self.yArrays.append(yArray)
			
			plotter = vtk.vtkXYPlotActor()
			
			# zero line:
			plotter.AddDataObjectInput(self.zeroLineDataObject)
			plotter.SetDataObjectXComponent(0, 0)
			plotter.SetDataObjectYComponent(0, 1)
			plotter.SetPlotColor(0, 0.6, 0.6, 0.6)
			plotter.GetAxisLabelTextProperty().SetColor(0,0,0)
			plotter.GetAxisTitleTextProperty().SetColor(0,0,0)
			plotter.GetProperty().SetColor(0,0,0)
			
			plotter.AddDataObjectInput(self.dataObject)
			plotter.SetDataObjectPlotModeToColumns()
			plotter.SetXValuesToValue()
			
			# the x coordinates are in the first (0) 
			# dataObject, in the second (1) array:
			plotter.SetDataObjectXComponent(1, 0)
			
			# the y coordinates are in the second (1)
			# dataObject, but in different arrays:
			plotter.SetDataObjectYComponent(1, i + 1)
			
			color = Settings.Display.colorsRGB[i]
			plotter.SetPlotColor(1, color)
									
			plotter.GetPositionCoordinate().SetValue( \
				0.0, (n - i - 1) / n.__float__(), 0)
			plotter.GetPosition2Coordinate().SetValue( \
				1.0, 1.05 / n, 0)
			plotter.SetXTitle(xlabel)
			plotter.SetYTitle(ylabels[i])
			
			self.ren.AddActor2D(plotter)
			self.plotters.append(plotter)
			
#			statistics = vtk.vtkTextActor()
#			statistics.SetInput('no data')
			
#			ySize = self.size[1]
#			yPosition = ySize - 20 - i * ySize / n
#			statistics.SetDisplayPosition(100, yPosition)
			
#			self.ren.AddActor2D(statistics)
#			self.statistics.append(statistics)
		
		self.setFontFactor(0.8)
		
		# set data to zero:
		self.setXValues(N.arange(10))
		self.setYValues(N.ones((n, 10), dtype = N.float32))
		self.ranges = N.ones(n) * 20
		self.offsets = N.zeros(n)
		for i in range(n):
			self.setRangeAndOffset(i)
		
		self.win.todoOnWheel = [self.zoom]
		self.win.todoOnLeftDoubleClick = [self._autoScale]
		self.win.todoOnRightDown = [self.offsetCycle]
		self.win.todoOnLeftDown = [self._dragOffset]
		self.win.todoOnDrag = [lambda clickpos : \
			self._dragOffset(clickpos, start = False)]
		
		self.ren.SetBackground(N.ones(3))
	
	def setFontFactor(self, factor):
		"""Sets the VTK FontFactor.
		
		Bigger values will result in bigger font sizes. However, the
		actual font size also depends on the window size.
		
		@param factor: Try values around 1.0
		@type factor: Float"""
		for p in self.plotters:
			p.GetXAxisActor2D().SetFontFactor(factor)
			p.GetYAxisActor2D().SetFontFactor(factor)
	
	def scaleFont(self, scaling):
		"""Multiplies the VTK FontFactor with scaling
		
		This method changes the VTK FontFactor using
		self.setFontFactor() by the given factor.
		
		@param scaling: The factor to multiply the current FontFactor
		with
		@param scaling: Float""" 
		oldFactor = self.plotters[0].GetXAxisActor2D().GetFontFactor()
		self.setFontFactor(oldFactor * scaling)
	
	def getChannel(self, yClickpos):
		return (len(self.plotters) * yClickpos) / self.GetSize()[1]
	
	def zoom(self, rotation, clickpos):
		channel = self.getChannel(clickpos[1])
		if rotation > 0:
			self.setRangeAndOffset(channel, \
				range = self.ranges[channel] / 1.2)
		else:
			self.setRangeAndOffset(channel, \
				range = self.ranges[channel] * 1.2)
		self.render()
	
	def offsetCycle(self, clickpos):
		channel = self.getChannel(clickpos[1])
		mode = self.offsetMode[channel].pop(0)
		self.offsetMode[channel].append(mode)
		
		self.setOffsetMode(channel, mode)
		
		self.win.todoOnRightDown.append(self.offsetCycle)	
		
	def setOffsetMode(self, channel, mode):
		if mode == 'auto':
			offset = self.yValues[channel].mean()
		elif mode == 'zero':
			offset = 0
		elif mode == 'positive':
			offset = 0.5 * self.ranges[channel]
		elif mode == 'negative':
			offset = -0.5 * self.ranges[channel]
		
		self.setRangeAndOffset(channel, offset = offset)
	
	def autoScale(self, channel):
		values = self.yValues[channel]
		range_ = 1.2 * (values.max() - values.min())
		offset = values.mean()
		self.setRangeAndOffset(channel, range_, offset)
		self.render()
	
	def _autoScale(self, clickpos):
		channel = self.getChannel(clickpos[1])
		self.autoScale(channel)
		self.win.todoOnLeftDoubleClick.append(self._autoScale)
	
	def _dragOffset(self, clickpos, start = True):
		yPos = clickpos[1]
		if start:
			channel = self.getChannel(yPos)
			offset = self.offsets[channel]
			self.dragOffsetParams = [channel, yPos, offset]
			self.win.todoOnLeftDown.append(self._dragOffset)
		else:
			channel, oldPos, offset = self.dragOffsetParams
			if yPos == oldPos:
				return
			pixels = float(self.size[1]) / len(self.plotters)
			scaling = self.ranges[channel] / pixels
			newOffset = offset + (yPos - oldPos) * scaling
			self.setRangeAndOffset(channel, offset = newOffset)
			self.render()
		
	def setXValues(self, values):
		"""Set the x values of the plots.
		
		Pass a numpy array of the appropriate length."""
		self.waitForRender()
		self.xData = values.astype(N.float32)
		self.xArray.SetVoidArray(self.xData.data, \
			self.xData.shape[0], 1)
		
		self.field.Modified()
	
	def setYValues(self, values):
		"""Set the y values of the plots.
		
		@param values:	This array contains the data values to be
		plotted. The number of rows must much the number of channels of
		this VTK1dWindow. It must be contiguous and must have
		dtype = N.float32.
		@type values:	contiguous numpy array, dtype=N.float32"""
		
		assert values.flags.contiguous
		assert len(values) == len(self.yArrays)
		assert values.dtype == N.dtype('float32')
		
		#self.waitForRender()
		
		self.yValues = values
		
#		prec = N.get_printoptions()['precision']
#		N.set_printoptions(precision = 4)
		
		# do not overwrite self.yData here to keep it in memory until
		# vtk gets new data:
		newData = []
		
		for i in range(len(self.yArrays)):
			low, high = self.plotters[i].GetYRange()
			newData.append(N.clip(values[i], low, high).tostring())
			self.yArrays[i].SetVoidArray( \
				newData[i], values.shape[1], 1)
			self.yArrays[i].Modified()
#			self.statistics[i].SetInput('mean: ' + \
#				repr(N.round_(values[i].mean(), decimals = 5))[:6])

		# now self.yData can be overwritten / garbage collected:
		self.yData = newData
		#self.field.Modified()
		self.modified = True
	
	def setXRange(self, ranges):
		self.zeroLineX[0] = ranges[0]
		self.zeroLineX[1] = ranges[1]
		for plotter in self.plotters:
			plotter.SetXRange(ranges[0], ranges[1])
	
	def setRangeAndOffset(self, i, range = None, offset = None, \
		updateGUI = True):
		
		if range == None:
			range = self.ranges[i]
		if offset == None:
			offset = self.offsets[i]
		
		assert range > 0
		
		low = offset - (0.5 * range)
		high = offset + (0.5 * range)
		self.setYRange(i, (low, high))
		
		self.ranges[i] = range
		self.offsets[i] = offset
		
		if updateGUI:
			self.controls[i].rangeTextCtrl.SetValue('%.3e' % range)
			self.controls[i].offsetTextCtrl.SetValue('%.3e' % offset)
	
	def setYRange(self, i, ranges):
		"""Sets the y-Range in the form (low, high).
		
		Does not update the GUI and internal settings. Use
		self.setRangeAndOffset instead.
		
		@param i: The number of the channel to be modified
		@type i: Integer
		
		@param ranges: (low, high)
		@type ranges: Tuple of Floats"""
		self.plotters[i].SetYRange(ranges[0], ranges[1])


class ImagePipeline(object):
	def __init__(self, window, flipped = (False, True), colorMode = 'bw'):
		self.window = window
		self.imageImport = vtk.vtkImageImport()
		self.imageImport.SetDataScalarType( \
			vtk.util.vtkConstants.VTK_SHORT) #@UndefinedVariable
		
		self.continuousAutoscale = False
		
		self.dataHeight, self.dataWidth = 0,0
		
		self.data = N.zeros((10, 10), dtype = N.int16)	
		self.setData(self.data)

		 
		self.magnification = 1
		
		if flipped[0]:
			self.flipperX = vtk.vtkImageFlip()
			self.flipperX.SetInput(self.imageImport.GetOutput())
			self.flipperX.SetFilteredAxis(0)
			data = self.flipperX
		else:
			data = self.imageImport
		
		if flipped[1]:
			self.flipperY = vtk.vtkImageFlip()
			self.flipperY.SetInput(data.GetOutput())
			self.flipperY.SetFilteredAxis(1)
			data = self.flipperY
		
		self.lut = vtk.vtkLookupTable()
		
		self.setColorMode(colorMode)
		# set the color scale to full scale for 12 bit:
		self.setColorScale(0, 4095)
		
		self.col = vtk.vtkImageMapToColors()
		self.col.SetLookupTable(self.lut)
		self.col.SetInput(data.GetOutput())
		self.col.SetOutputFormatToRGBA()
		
		#added by cgk in order to rescale image depending on window size
		self.mag = vtk.vtkImageResample()
		self.mag.SetInputConnection( self.col.GetOutputPort() )
		self.mag.SetAxisMagnificationFactor(0, self.magnification) 	#width
		self.mag.SetAxisMagnificationFactor(1, self.magnification) 	#height
		self.mag.SetAxisMagnificationFactor(2, self.magnification)					#z (doesn't matter here)
		
		self.map = vtk.vtkImageMapper()
		self.map.SetInput(self.mag.GetOutput())
		# The colorlevel and -window have to be set to the
		# following values, because vtkImageMapToColors
		# has an output range of [0, 255] when set to RGB-
		# format.
		self.map.SetColorLevel(127.5)
		self.map.SetColorWindow(255)
		
		self.actor = vtk.vtkActor2D()
		
		#additionally change render size to window size should do the job!
		
		self.actor.SetMapper(self.map)
		
		
	def setMagnification(self, mag):
		self.magnification = mag
		self.mag.SetAxisMagnificationFactor(0, mag) 	#width
		self.mag.SetAxisMagnificationFactor(1, mag) 	#height
		self.mag.SetAxisMagnificationFactor(2, mag)	
		
	def getMagnification(self):
		return self.magnification
	
	def getWindow(self):
		return self.window
	
	def setColorMode(self, mode='bw'):
		"""Sets the color mode to 
			'bw': gray scale
			'hue': linear rainbow color encoding
			'log_hue': logarithmic color encoding
			'transparent_green': transcarency encoding in green channel
		"""
		if mode == 'bw':	# black and white
			self.lut.SetHueRange(0, 0)
			self.lut.SetSaturationRange(0, 0)
			self.lut.SetValueRange(0, 1)
			self.lut.SetAlphaRange(1, 1)
		elif mode == 'hue': 	# rainbow mode
			self.lut.SetHueRange(0.66, 0)
			self.lut.SetSaturationRange(1, 1)
			self.lut.SetValueRange(1, 1)
			self.lut.SetAlphaRange(1, 1)
		elif mode == 'log_hue': 	# logarithmic rainbow mode
			self.lut.SetHueRange(0.66, 0)
			self.lut.SetSaturationRange(1, 1)
			self.lut.SetValueRange(1, 1)
			self.lut.SetAlphaRange(1, 1)
			self.lut.SetScaleToLog10()
		elif mode == 'transparent_green':
			self.lut.SetHueRange(0.3, 0.3)
			self.lut.SetSaturationRange(1, 1)
			self.lut.SetValueRange(0, 1)
			self.lut.SetAlphaRange(0, 1)
		
		self.lut.SetRampToLinear()
		self.lut.Build()
	
	def setColorScale(self, low, high):
		# This method should have an 'updateGUI' argument and
		# should update the associated CameraControlWindow.
		# This functionalitiy is not yet implemented. Maybe
		# it is better to have a 'setColorScale'-method in
		# the CameraManager. This way, the CameraWindow does
		# not need to know its CameraControlWindow.
		if low > high:
			low = high
		self.lut.SetTableRange(low, high)
		self.lut.Build()
	
	def getColorScale(self):
		return self.lut.GetTableRange()
	
	def autoscale(self, upper = True, lower = True):
		"""Updates the color range to the current data.
		
		This method sets the color scale to the minimum and maximum of
		self.data.
		
		@param upper: If False, the old upper range instead of
		self.data.max() is used.
		@type upper: Bool
		
		@param lower: If False, the old lower range instead of
		self.data.min() is used.
		@type lower: Bool"""
		
		range_ = N.array(self.getColorScale())
		if lower:
			range_[0] = self.data.min()
		if upper:
			range_[1] = self.data.max()
		self.setColorScale(range_[0], range_[1])

	def setContinuousAutoscale(self, on):
		"""To switch on and off automatic scaling of every displayed 
		image.
		
		@param on: for switching on (=True) and off (=False)
		@type on: bool """
		self.continuousAutoscale = on
		
		
	def setDataType(self, dataType):
		if dataType == 'int16':
			self.imageImport.SetDataScalarType( \
					vtk.util.vtkConstants.VTK_SHORT) #@UndefinedVariable
		elif dataType == 'int32':
			self.imageImport.SetDataScalarType( \
					vtk.util.vtkConstants.VTK_INT) #@UndefinedVariable
		else:
			info('ImagePipeline: unsupported data type -> abort!')
			return
	
	def setData(self, array):
		#assert array.dtype == N.dtype('int16')
		assert len(array.shape) == 2
		
		if self.data.dtype != array.dtype:
			self.setDataType(array.dtype)
			
		if array.flags.contiguous:
			self.data = array
		else:
			self.data = array.copy()
		
		self.imageImport.CopyImportVoidPointer( \
			array.data, array.nbytes)
		
		dataHeight, dataWidth = self.data.shape
		if dataHeight != self.dataHeight or dataWidth != self.dataWidth:
			self.dataHeight, self.dataWidth = dataHeight, dataWidth
			#self.window.setDynamicResize(self.window.dynamicResize) 
			#this would be the right way to adapt the magnification to a change
			#in frame size (binning, etc.), due to some reason however VTK hangs here...
			#workaround with cameraManager._adaptCamWindowToBinning(), do the rest manually
			#IDEA: put this line into cameraManager._sendToCameraWindow()
		
		self.imageImport.SetWholeExtent( \
			0, self.dataWidth - 1, 0, self.dataHeight - 1, 0, 0)
		self.imageImport.SetDataExtentToWholeExtent()
		
		self.imageImport.Modified()
		

class VTK2dWindow(VTKWindow):
	def __init__(self, parent = None, flipped = (False, True), \
		pos = (-1, -1), size = (-1, -1), title = 'VTK-2D', \
		statusBar = False):
				
		# parent should be gui.shellWindow, but this leads to
		# crashes in Linux, so we put a None for now.
		wx.Frame.__init__(self, parent, title = title, pos = pos, style = \
			wx.CAPTION|wx.MINIMIZE_BOX|wx.SYSTEM_MENU|wx.RESIZE_BORDER)
		
		self.panel = wx.ScrolledWindow(self, -1)
		self.panel.SetScrollbars(1,2,3,4)
		
		VTKWindow.__init__(self, pos, size)
		
		if statusBar:
			statusBar = wx.StatusBar(self)
			self.SetStatusBar(statusBar)
			self.win.todoOnMotion.append(self.updateWxPixelDisplay)
				
		self.sizer1 = wx.BoxSizer()
		self.sizer2 = wx.BoxSizer()
		
		self.sizer1.Add(self.panel, 1, wx.EXPAND)
		self.SetSizer(self.sizer1)
				
		self.sizer2.Add(self.win) 
		self.panel.SetSizer(self.sizer2)
		
		self.Show()
		
		self.imagePipelines = []
		self._addImagePipeline()
		
		
		
		# The axes can be activated by self.setAxes.
		self.axesShown = False
		self.xaxis = vtk.vtkAxisActor2D()
		self.xaxis.SetPosition(0.1, 0.9)
		self.xaxis.SetPosition2(0.1, 0.1)
		self.xaxis.AdjustLabelsOff()
		self.xaxis.SetLabelFormat('%0.1f')
		self.xaxis.SetNumberOfLabels(5)
		
		self.xaxis.SetTitle('x')
		self.xaxis.SetLabelFactor(0.8)
		
		self.yaxis = vtk.vtkAxisActor2D()
		self.yaxis.SetPosition(0.1, 0.1)
		self.yaxis.SetPosition2(0.9, 0.1)
		self.yaxis.AdjustLabelsOff()
		self.yaxis.SetLabelFormat('%0.1f')
		self.yaxis.SetNumberOfLabels(5)
		
		self.yaxis.SetTitle('y')
		self.yaxis.SetLabelFactor(0.8)
		
		#react on window resize for dynamical image resizing
		self.Bind(wx.EVT_SIZE, self.onSize)
	
	# For backwards compatibility.
	@property
	def data(self):
		return self.imagePipelines[0].data
	
	def _addImagePipeline(self, colorMode = 'bw'):
		pipeline = ImagePipeline(self, colorMode = colorMode)
		self.imagePipelines.append(pipeline)
		self.ren.AddActor2D(pipeline.actor)
	
	def _removeImagePipeline(self, index = 0):
		self.ren.RemoveActor2D(self.imagePipelines[index].actor)
		self.imagePipelines.pop(index)
	
	def _getImagePipeline(self, index = 0):
		return self.imagePipelines[index]
	
	def getNumberImagePipelines(self):
		return N.size(self.imagePipelines)

	def updateWxPixelDisplay(self, pos):
		text = 'wx: ' + repr(pos[0]) + ', ' + repr(pos[1])
		self.StatusBar.SetStatusText(text, 0)
	
	def setSize(self, size):
		VTKWindow.setSize(self, size)
		self.SetClientSize(size)
	
	def setDynamicResize(self, flag):
		"""
		Enable dynamic Resize (=adapation of vtkRenderWindow.Size to wxFrameSize) or not?
		
		@param flag: Enable (=True) or not (=False)?
		@type flag: Boolean
		"""
		if not isinstance(flag, bool):
			return
		
		if not len(self.imagePipelines):
			return
		
		self.dynamicResize = flag
		
		oldMag = self.getMagnification()
		
		#info("olDMag: " + str(oldMag))
		
		if flag:
			
			newClientSize = self.resizeFrame()

			newMag = self.getMagnification()
			
			#info("newMag: " + str(newMag))
			
			self.resizeLines(oldMag, newMag)

			self.SetClientSize(newClientSize)
			self.panel.SetClientSize(newClientSize)
			self.win.SetMinSize(newClientSize)
			self.win.SetSize(newClientSize)
			
		else:
			for pip in self.imagePipelines:
				pip.setMagnification(1)
			
			self.resizeLines(oldMag, [1])
			
			pip = self.imagePipelines[0]
			self.win.SetMinSize((pip.dataWidth, pip.dataHeight))
			self.win.SetSize((pip.dataWidth, pip.dataHeight))
			
		newMag = self.getMagnification()
		self.StatusBar.SetStatusText("mag: " + ", ".join("%.2f" % x for x in newMag),4)

	
	def onSize(self, evt):
		"""
		Callback function called everytime the size of the window changes.
		Is responsible for rescaling the camera image and the vtk-objects 
		in the lines[] - array according to the  window size
		Rescaling is performed in such a way as to keep the aspect ratio of the 
		camera image fixed
		"""
		self.Layout()
		if self.dynamicResize:
			oldMag = self.getMagnification()
			
			newClientSize = self.resizeFrame()
			
			newMag = self.getMagnification()
			self.StatusBar.SetStatusText("mag: " + ", ".join("%.2f" % x for x in newMag),4)

			self.resizeLines(oldMag, newMag)
			
			self.SetClientSize(newClientSize)
			self.panel.SetClientSize(newClientSize)
			self.win.SetMinSize(newClientSize)
			self.win.SetSize(newClientSize) #this leads to this callback function being
											#called again in order to set the correct
											#aspect ratio. the window size however doesn't
											#change in the second run, so the callback
											#loop stops after 2 iterations.
	
	def getMagnification(self):
		mag = []
		for pip in self.imagePipelines:
			mag.append(pip.getMagnification())
		return mag
	
	def resizeFrame(self):
		"""
		Set the magnification of the imagePipelines according to the current frame
		and window size.
		Keeps aspect ratio constant, by adapting the window size to the aspect ratio
		Returns the new window size that fits this criterium 
		"""
		aspect = self.imagePipelines[0].dataWidth/float(self.imagePipelines[0].dataHeight)
		clientSize = self.GetClientSize()
		if clientSize[0]<clientSize[1]:
			newClientSize = [clientSize[0], int(clientSize[0]/aspect)]
		else:
			newClientSize = [int(clientSize[1]*aspect), clientSize[1]]
		
		for pip in self.imagePipelines:
			mag = N.min( N.asarray(newClientSize) / \
					N.asarray( (float(pip.dataWidth),float(pip.dataHeight)) ) )
			pip.setMagnification(mag)
			
		return newClientSize
	
	def resizeLines(self, oldMag, newMag):
		"""
		resize the existing line objects according to the magnification set
		
		can also be used when camera binning has changed. for that call with:
		resizeLines([newBinning], [oldBinning])
		"""
		
		if len(oldMag)>1 or len(newMag)>1:
			info("info Resize CamWindow: More than 1 imagePipeline, \
					use the magnification of the 1st one only.")
		
		for i in range(len(self.lines)):
			act = self.lines.values()[i]
			noOfPoints = act.GetMapper().GetInput().GetNumberOfPoints()
			points = act.GetMapper().GetInput().GetPoints()
			for j in range(noOfPoints):
				points.SetPoint(j, N.asarray(points.GetPoint(j))*newMag[0]/oldMag[0] )
	
	# --- Deprecated! For backwards compatibility ---
	def setData(self, array):
		self.imagePipelines[0].setData(array)
		self.modified = True
	
	def getData(self):
		return self.data.copy()
	
	def setColorMode(self, mode = 'bw'):
		self.imagePipelines[0].setColorMode(mode)
		
	def getColorScale(self):
		return self.imagePipelines[0].getColorScale()
	
	def setColorScale(self, low, high):
		self.imagePipelines[0].setColorScale(low, high)
		
	def autoscale(self, upper = True, lower = True):
		for pip in self.imagePipelines:
			pip.autoscale(upper, lower)
	# ---
		
	def setAxes(self, meterPerPixel, shift=(0,0)):
		if meterPerPixel != None:
			self.axesShown = True
			scale = N.asarray(meterPerPixel)
			
			# The window size has to be reversed to be in
			# x, y order.
			size = N.asarray(self.win.GetSize(), \
				dtype = float)[1 : : -1]
			# factor 0.8 is due to the fact that the axes do not
			# cover the whole rendering area
			range_ = 0.8 * scale * size / 2.0 / self.imagePipelines[0].magnification
			range_ = N.repeat(range_.reshape((2,1)), 2, axis=1)
			range_[:,1] *= -1
			range_ = range_ + N.array(shift).reshape((2,1))
			# scale to micro meters:
			range_ *= 1e6
			self.xaxis.SetRange(range_[0,0], range_[0,1])
			self.yaxis.SetRange(range_[1,0], range_[1,1])
			self.ren.AddActor2D(self.xaxis)
			self.ren.AddActor2D(self.yaxis)
		else:
			self.axesShown = False
			self.ren.RemoveActor2D(self.xaxis)
			self.ren.RemoveActor2D(self.yaxis)

class VTK3dWindow(VTKWindow):
	def __init__(self, pos = (0, 0), size = (300, 300), \
		name = 'VTK-3D'):
		VTKWindow.__init__(self, pos, size, name)
		
		self.layout()
		
		self.imageImport = vtk.vtkImageImport()
		self.imageImport.SetDataScalarType( \
			vtk.util.vtkConstants.VTK_DOUBLE)
		
		self.contours = vtk.vtkContourFilter()
		self.contours.SetInput(self.imageImport.GetOutput())
		
		self.plane = vtk.vtkPlane()
		self.plane.SetNormal(0, 1, 0)
		self.plane.SetOrigin(0, 1.4, 0)
		
		self.clipper = vtk.vtkClipPolyData()
		self.clipper.SetInput(self.contours.GetOutput())
		self.clipper.SetClipFunction(self.plane)
		
		self.contMapper = vtk.vtkPolyDataMapper()
		self.contMapper.SetInput(self.clipper.GetOutput())
		self.contMapper.ScalarVisibilityOn()
		
		self.contActor = vtk.vtkActor()
		self.contActor.SetMapper(self.contMapper)
		
		self.ren.AddActor(self.contActor)
		
		self.axes = vtk.vtkAxesActor()
		self.ren.AddActor(self.axes)
		
		self.dataMin = -1
		self.dataMax = 1
		
	def setData(self, data):
		assert data.dtype == N.dtype('float64')
		assert len(data.shape) == 3
		
		self.dataMin = data.min()
		self.dataMax = data.max()
		
		# transpose so that x, y and z are correct in VTK:
		vtkData = data.transpose(2, 1, 0).copy()
		
		size = vtkData.size * 8	# 8 bytes per double
		self.imageImport.CopyImportVoidPointer( \
			vtkData, size)
		dim = vtkData.shape
		self.imageImport.SetWholeExtent( \
			0, dim[2] - 1, 0, dim[1] - 1, 0, dim[0] - 1)
		self.imageImport.SetDataExtentToWholeExtent()
		self.imageImport.Modified()

	def setSpacing(self, dx, dy, dz):
		"""In 1e-6 m."""
		self.imageImport.SetDataSpacing(dx, dy, dz)
	
	def generateContourValues(self, min, max, numberOfContours):
		self.contours.GenerateValues(numberOfContours, \
			min, max)
	
	def setColorRange(self, min, max):
		self.contMapper.SetScalarRange(min, max)
	
	def autoscale(self, numberOfContours):
		self.generateContourValues(self.dataMin, \
			self.dataMax, numberOfContours)
		self.setColorRange(self.dataMin, self.dataMax)

	def setOpacity(self, opacity):
		actProp = self.contActor.GetProperty()
		actProp.SetOpacity(opacity)

	#~ def writeTIFF(self, filename):
		#~ converter = vtk.vtkWindowToImageFilter()
		#~ writer = vtk.vtkTIFFWriter()
		#~ converter.SetInput(self.window)
		#~ converter.Update()
		#~ writer.SetInputConnection(converter.GetOutputPort())
		#~ writer.SetFileName(filename + ".tif")
		#~ writer.Write()
