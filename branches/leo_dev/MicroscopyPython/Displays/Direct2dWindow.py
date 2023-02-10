import wx
import numpy as N

import MicroscopyPython as M

class Direct2dWindow(wx.Frame):
	"""wx-window for  fast display of 2d data. It displays bitmaps.
	A method for the conversion of NumPy arrays to bitmaps is provided.
	"""
	
	def __init__(self, title, pos, size,**kw):
		"""Constructor: Creates a direct-2d-window with the given 
		parameters. 
		
		"""
		wx.Frame.__init__(self, parent = M.getShell(), \
		 title = title, pos = pos, size = size,**kw)
		self.dc = wx.ClientDC(self)
		self.Show(True)
		
	def displayArray(self, data):
		"""Displays data, essentially a 2d numpy array.
		
		@param data: the data to be displayed
		@type data: 2d numpy array"""
		bmp = numpyArrayToBitmap(data)
		self.displayBitmap(bmp)
		
	def displayBitmap(self, bmp):
		"""Displays a bitmap.
		
		@param bmp: bitmap to be displayed
		@type bmp: wx.bitmap """
		
		self.dc.DrawBitmap(bmp, 0, 0)


def numpyArrayToBitmap(array):
	"""Converts a 2D NumPy array to a wx.Bitmap. dtype must be 
	N.uint8! Otherwise it will be converted and you will have to 
	accept the consequences.
	
	@param array: The NumPy array that is to be converted
	@type array: 2D NumPy array  """
	
	size = array.shape	
	if not array.dtype==N.uint8:
		array = N.asarray(array, dtype=N.uint8)
	pixeldata = array[:,:,N.newaxis].repeat(3, 2)
	revpixels = pixeldata.tostring()
	return wx.BitmapFromBuffer(size[1],size[0],revpixels)
