from wx import glcanvas
import wx.lib.newevent
from OpenGL.GL import * #@UnusedWildImport
from OpenGL.GL.shaders import * #@UnusedWildImport
from MicroscopyPython import Core


def _processPaintEvent(event):
	event.frame.Refresh()
	#event.frame.processPaintEvent(event)
	#wx.PostEvent(event.frame, wx.PaintEvent())
			
(SLMPaintEvent, EVT_SLM_PAINT) = wx.lib.newevent.NewEvent()
Core.bindEvent(EVT_SLM_PAINT, _processPaintEvent)

def _processShaderEvent(event):
	event.frame.processShaderEvent(event)
	
(SLMShaderEvent, EVT_SLM_SHADER) = wx.lib.newevent.NewEvent()
Core.bindEvent(EVT_SLM_SHADER, _processShaderEvent)


class SLMFrame(wx.Frame):
	"""A minimalistic wx frame which compiles shader code for calculation of 
	SLM kinoforms."""

	def __init__(self, parent, id, title, pos=wx.DefaultPosition,
		size=wx.DefaultSize, style=wx.BORDER_NONE | wx.STAY_ON_TOP,
		name='SLM'):
		
		style = style
		super(SLMFrame, self).__init__(parent, id, title, pos, size, \
			wx.DEFAULT_FRAME_STYLE, name)
		# this additional style setting is necessary since frames with 
		# style=wx.BORDER_NONE seem not the receive a resize event at init
		self.SetWindowStyle(style)

		self.GLinitialized = False
		attribList = (glcanvas.WX_GL_RGBA, # RGBA
					  glcanvas.WX_GL_DOUBLEBUFFER, # Double Buffered
					  glcanvas.WX_GL_DEPTH_SIZE, 8) # 8 bit

		# Create OpenGL canvas
		self.canvas = glcanvas.GLCanvas(self, attribList=attribList)

		# Set the event handlers.
		self.canvas.Bind(wx.EVT_ERASE_BACKGROUND, self.processEraseBackgroundEvent)
		self.canvas.Bind(wx.EVT_SIZE, self.processSizeEvent)
		self.canvas.Bind(wx.EVT_PAINT, self.processPaintEvent, )
		self.canvas.Bind(EVT_SLM_SHADER, self.processShaderEvent)
		
		self.shaderCode = None

	# Canvas Proxy Methods

	def GetGLExtents(self):
		"""Get the extents of the OpenGL canvas."""
		return self.canvas.GetClientSize()

	def SwapBuffers(self):
		"""Swap the OpenGL buffers."""
		self.canvas.SwapBuffers()

	# wxPython Window Handlers

	def processEraseBackgroundEvent(self, event):
		"""Process the erase background event."""
		pass # Do nothing, to avoid flashing on MSWin

	def processSizeEvent(self, event):
		"""Process the resize event."""
		if self.canvas.GetContext():
			# Make sure the frame is shown before calling SetCurrent.
			self.Show()
			self.canvas.SetCurrent()
			size = self.GetGLExtents()
			self.OnReshape(size.width, size.height)
			self.canvas.Refresh(False)
		event.Skip()

	def processPaintEvent(self, event):
		"""Processes an SLMPaintEvent."""
		self.canvas.SetCurrent()

		# This is a 'perfect' time to initialize OpenGL ... only if we need to
		if not self.GLinitialized:
			self.OnInitGL()
			self.GLinitialized = True
		
		self.OnDraw()
		event.Skip()
	
	def processShaderEvent(self, event):
		"""Processes an SLMShaderEvent."""
		self.canvas.SetCurrent()
		
		if not self.GLinitialized:
			self.OnInitGL()
			self.GLinitialized = True
		
		glUseProgram(self.shader)
		func = event.func
		args = event.args
		kw = event.kw
		if 'returnList' in kw.keys():
			retList = kw.pop('returnList')
			retList[:] = func(*args, **kw)
		else:
			func(*args, **kw)
	
	def postPaintEvent(self):
		Core.postEvent(SLMPaintEvent(frame=self))
	
	def postShaderEvent(self, func, *args, **kw):
		"""Posts uniform variables to shader.
		
		Example:
			self.postShaderEvent(sendUniform1i, 'n', 3)
		"""
		Core.postEvent(SLMShaderEvent(frame=self, func=func, args=args, kw=kw))

	# SLMFrame OpenGL Event Handlers

	def OnInitGL(self):
		"""Initialize OpenGL for use in the window."""
		glClearColor(0, 0, 0, 0)
		
		# load shader for generation of spots by default
		self.loadShaderCode(self.shaderCode)

		# generate and bind texture object
		glEnable(GL_TEXTURE_2D)
		self.texture = glGenTextures(1)
		glBindTexture(GL_TEXTURE_2D, self.texture)
	
	def OnReshape(self, width, height):
		"""Reshape the OpenGL viewport based on the dimensions of the window."""
		glViewport(0, 0, width, height)
		glMatrixMode(GL_PROJECTION)
		glLoadIdentity()
		glOrtho(0, 1, 0, 1, 0, 1)
		glMatrixMode(GL_MODELVIEW)

	def OnDraw(self, *args, **kwargs):
		"Draw the window."
		glClearColor(0, 0, 0, 0)
		# draw a rectangle and a texture with the same size which can be refered 
		# to by shader code with gl_MultiTexCoord0
		glBindTexture(GL_TEXTURE_2D, self.texture)
		glEnable(GL_TEXTURE_2D)
		glBegin(GL_QUADS)
		glVertex2f(0.0, 0.0)
		glTexCoord2f(0.0, 0.0)
		glVertex2f(1.0, 0.0)
		glTexCoord2f(1.0, 0.0)
		glVertex2f(1.0, 1.0)
		glTexCoord2f(1.0, 1.0)
		glVertex2f(0.0, 1.0)
		glTexCoord2f(0.0, 1.0)
		glEnd()
		
		self.SwapBuffers()
	
	# helper functions for sending uniform variables to shader
	
	def loadShaderCode(self, shaderCode):
		"""Loads a pair of shader codes form a class in file ShaderCode."""
		self.GLinitialized = False
		self.shaderCode = shaderCode
		if shaderCode:
			vertexShader = compileShader(shaderCode.vertexShaderCode, \
				GL_VERTEX_SHADER)
			fragmentShader = compileShader(shaderCode.fragmentShaderCode, \
				GL_FRAGMENT_SHADER)
			self.shader = compileProgram(vertexShader, fragmentShader)
	
	def sendUniform1i(self, name, val):
		loc = glGetUniformLocation(self.shader, name)
		glUniform1i(loc, val)
	
	def sendUniform1f(self, name, val):
		loc = glGetUniformLocation(self.shader, name)
		glUniform1f(loc, float(val))
	
	def sendUniform1fv(self, name, count, *vals):
		loc = glGetUniformLocation(self.shader, name)
		glfloatArray = GLfloat * (1 * count)
		alignedVals = glfloatArray(*vals)
		# glUniform*fv expects a pointer to GLfloat variable. May it is better 
		# to adapt the wrappers for glUniform*fv methods.
		firstValue = GLfloat.from_address(ctypes.addressof(alignedVals))
		glUniform1fv(loc, count, firstValue)
	
	def sendUniform2f(self, name, val1, val2):
		loc = glGetUniformLocation(self.shader, name)
		glUniform2f(loc, float(val1), float(val2))
	
	def sendUniform2fv(self, name, count, *vals):
		loc = glGetUniformLocation(self.shader, name)
		glfloatArray = GLfloat * (2 * count)
		alignedVals = glfloatArray(*vals)
		# glUniform*fv expects a pointer to GLfloat variable. May it is better 
		# to adapt the wrappers for glUniform*fv methods.
		firstValue = GLfloat.from_address(ctypes.addressof(alignedVals))
		glUniform2fv(loc, count, firstValue)
	
	def sendUniform3f(self, name, val1, val2, val3):
		loc = glGetUniformLocation(self.shader, name)
		glUniform3f(loc, float(val1), float(val2), float(val3))
	
	def sendUniform3fv(self, name, count, *vals):
		loc = glGetUniformLocation(self.shader, name)
		glfloatArray = GLfloat * (3 * count)
		alignedVals = glfloatArray(*vals)
		# glUniform*fv expects a pointer to GLfloat variable. May it is better 
		# to adapt the wrappers for glUniform*fv methods.
		firstValue = GLfloat.from_address(ctypes.addressof(alignedVals))
		glUniform3fv(loc, count, firstValue)
		
	def sendUniform4fv(self, name, count, *vals):
		loc = glGetUniformLocation(self.shader, name)
		glfloatArray = GLfloat * (4 * count)
		alignedVals = glfloatArray(*vals)
		# glUniform*fv expects a pointer to GLfloat variable. May it is better 
		# to adapt the wrappers for glUniform*fv methods.
		firstValue = GLfloat.from_address(ctypes.addressof(alignedVals))
		glUniform4fv(loc, count, firstValue)
	
	def sendUniformMatrix2fv(self, name, count, transpose, *vals):
		loc = glGetUniformLocation(self.shader, name)
		glfloatArray = GLfloat * (2 * 2 * count)
		alignedVals = glfloatArray(*vals)
		glUniformMatrix2fv(loc, count, transpose, alignedVals)
	
	def receiveUniform1fv(self, name, count):
		array = [0.0] * (1 * count)
		val = GLfloat(0.0)
		for i in xrange(count):
			loc = glGetUniformLocation(self.shader, name + '[' + str(i) + ']')
			print loc
			glGetUniformfv(self.shader, loc, ctypes.byref(val))
			array[i] = val.value
		return array
	
	def receiveUniform1iv(self, name, count):
		array = [0] * (1 * count)
		val = GLint(0)
		for i in xrange(count):
			loc = glGetUniformLocation(self.shader, name + '[' + str(i) + ']')
			print loc
			glGetUniformiv(self.shader, loc, ctypes.byref(val))
			array[i] = val.value
		return array
	
	# not tested
	def receiveUniform4fv(self, name, count):
		vec4 = GLfloat * 4
		array = vec4 * count
		val = vec4()
		for i in xrange(count):
			loc = glGetUniformLocation(self.shader, name + '[' + str(i) + ']')
			print loc
			glGetUniformfv(self.shader, loc, val)
			array[i] = val.value
		return array