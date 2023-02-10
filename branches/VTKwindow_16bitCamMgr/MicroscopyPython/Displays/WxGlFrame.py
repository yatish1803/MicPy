"""This module needs packages which are not part of pythonxy. Please install
them via typing

easy_install pygarrayimage motmot.wxglvideo motmot.imops pyglet motmot.wxvideo

into a bash shell."""
from MicroscopyPython.Displays.VTKWindows import wxVTKRenderWindowClick
from MicroscopyPython.FormBuilder.SimpleWindow import SimpleWindow
from MicroscopyPython.Core import atExit
import MicroscopyPython as M
import numpy as N
import wx.lib.newevent

try:
	from motmot.wxglvideo.simple_overlay import DynamicImageCanvas
except ImportError('Could not import external motmot packages. Please ' + \
	'install them manually!'):
	pass


def _displayViaEvent(msg):
	for win in msg.windows:
		if hasattr(msg, 'data'):
			win.displayArray(msg.data)
		if hasattr(msg, 'statusText'):
			statusBar = win.GetStatusBar()
			if statusBar != None:
				statusBar.SetFields(msg.statusText)
			
(GLDisplayEvent, EVT_GL_DISPLAY) = wx.lib.newevent.NewEvent()
M.getApp().bindEvent(EVT_GL_DISPLAY, _displayViaEvent)


def _addDisplay(window):
	# The Hide()/Show() pair prevent a gtk_widget_set_colormap()
	# GTK_WIDGET_REALIZED warning.
	window.mainPanel.Hide()
	try:
		window.overlay_canvas = DynamicImageCanvas(window.mainPanel)
	finally:
		window.mainPanel.Show()
	
	displayPanelSizer = wx.BoxSizer( wx.VERTICAL )
	displayPanelSizer.Add( window.overlay_canvas, 1, wx.EXPAND)
	window.mainPanel.SetSizer( displayPanelSizer )
	displayPanelSizer.Fit( window.mainPanel )
	
	window.numberOfDisplays += 1
	ni = N.random.uniform( 0, 255, window.frameSize).astype(N.uint8)
	id_val = 'id %d'%window.numberOfDisplays
	window.overlay_canvas.set_flip_LR(True)
	window.overlay_canvas.set_rotate_180(True)
	window.overlay_canvas.update_image(id_val, ni)
	window.id_vals.append( id_val )
	window.mainPanel.Layout()


class _WxGlFrame(wx.Frame):
	def _setup(self, frameSize, *args, **kw):
		self.frameSize = frameSize
		wx.InitAllImageHandlers()
		if 'title' in kw:
			self.SetTitle(kw.pop('title'))
		if 'pos' in kw:
			self.SetPosition(kw.pop('pos'))
		
		self.numberOfDisplays = 0
		self.id_vals = []
		self.widgets = {}
		
		_addDisplay(self)
		self.Show()
	
	def displayArray(self, array, id_val='id 1'):
		formatDict = {N.dtype(N.uint8): 'MONO8', N.dtype(N.int16): 'MONO16'}
		format = formatDict[array.dtype]
		self.overlay_canvas.update_image(id_val, array, format, \
			xoffset=0, yoffset=0, sort_add=False)
	
	def postDisplayEvent(self, array, redirect=[], statusText = ['']):
		winList = [self]
		winList.extend(redirect)
		M.getApp().postEvent(GLDisplayEvent(data = array, windows = winList, \
			statusText = statusText))
	
	def setData(self, array):
		self.data = array
		
	def render(self):
		self.postDisplayEvent(self.data)


class MinimalWxGlFrame(_WxGlFrame):
	"""wx frame which can display images and overlaying geometries in an
	OpenGL canvas. It can be used for displaying holograms by using
	self.SetWindowStyle(wx.BORDER_NONE)."""
	def __init__(self, parent, frameSize, *args, **kw):
		wx.Frame.__init__(self, parent, *args, **kw)
		
		mainPanelSizer = wx.BoxSizer( wx.HORIZONTAL )
		self.mainPanel = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		mainPanelSizer.Add( self.mainPanel, 1, wx.EXPAND, 5 )
		
		self._setup(frameSize, *args, **kw)
		
		self.SetSizer( mainPanelSizer )
		self.Layout()
		
		atExit(self.Close)


class SimpleWxGlFrame(SimpleWindow, _WxGlFrame):
	"""wx frame which can display images and overlaying geometries in an
	OpenGL canvas. Toolbar and statusbar are already integrated."""
	def __init__(self, parent, frameSize, *args, **kw):
		SimpleWindow.__init__(self, parent)
		self._setup(frameSize, *args, **kw)
		
		atExit(self.Close)


class WxGl2DFrame(SimpleWxGlFrame):
	"""Display for camera images. Methods must be compatible with those of
	VTK2dWindow."""
	def __init__(self, parent, frameSize, *args, **kw):
		SimpleWxGlFrame.__init__(self, parent, frameSize, *args, **kw)
		self.win = wxVTKRenderWindowClick(self.mainPanel)
		self.win.todoOnMotion.append(self.updateWxPixelDisplay)
	
	def updateWxPixelDisplay(self, pos):
		text = 'wx: ' + repr(pos[0]) + ', ' + repr(pos[1])
		self.statusBar.SetStatusText(text, 0)
		
	def setSize(self, size):
		self.SetClientSize(size)
	
	def setColorMode(self, mode = 'bw'):
		pass
	
	def setColorScale(self, low, high):
		pass
	
	def getColorScale(self):
		return (0.0, 4095.0)
	
	def getData(self):
		return self.data.copy()
	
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
		
		range = N.array(self.getColorScale())
			
		if lower:
			range[0] = self.data.min()
		
		if upper:
			range[1] = self.data.max()
		
		self.setColorScale(range[0], range[1])
	
	def setAxes(self, meterPerPixel):
		pass
	
	def unsetAxes(self):
		pass
	
	def appendToTodoOnLeftDown(self, function):
		self.win.todoOnLeftDown.append(function)
	
	def appendToTodoOnDrag(self, function, button = 'left'):
		if button == 'left':
			self.win.todoOnDrag.append(function)
		elif button == 'right':
			self.win.todoOnRightDrag.append(function)
	
	def clearTodoOnDrag(self, button = 'left'):
		if button == 'left':
			self.win.todoOnDrag = []
		elif button == 'right':
			self.win.todoOnRightDrag = []