# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version Sep  8 2010)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _STIRFstopImagingDialog
###########################################################################

class _STIRFstopImagingDialog ( wx.Dialog ):
	
	def __init__( self, parent ):
		wx.Dialog.__init__ ( self, parent, id = wx.ID_ANY, title = u"stop imaging", pos = wx.DefaultPosition, size = wx.Size( 200,100 ), style = wx.DEFAULT_DIALOG_STYLE )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		bSizer1 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.dismiss_button = wx.Button( self, wx.ID_ANY, u"dismiss", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer1.Add( self.dismiss_button, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.save_button = wx.Button( self, wx.ID_ANY, u"save", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer1.Add( self.save_button, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.SetSizer( bSizer1 )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.dismiss_button.Bind( wx.EVT_BUTTON, self.onDismissButtonClick )
		self.save_button.Bind( wx.EVT_BUTTON, self.onSaveButtonClick )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onDismissButtonClick( self, event ):
		event.Skip()
	
	def onSaveButtonClick( self, event ):
		event.Skip()
	

