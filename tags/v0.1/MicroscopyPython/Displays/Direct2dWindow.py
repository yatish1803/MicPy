import wx
from MicroscopyPython.Utilities import numpyArrayToBitmap

import MicroscopyPython as M

class Direct2dWindow(wx.Frame):
	"""wx-window for  fast display of 2d data. It displays bitmaps.
	A method for the conversion of NumPy arrays to bitmaps is provided.
	"""
	
	def __init__(self, title, pos, size):
		"""Constructor: Creates a direct-2d-window with the given 
		parameters. 
		
		"""
		wx.Frame.__init__(self, parent = M.getShell(), \
		 title = title, pos = pos, size = size)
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