###########################################################################
## Python code generated with wxFormBuilder (version Jun 11 2009)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _OverwriteDialog
###########################################################################

class _OverwriteDialog ( wx.Dialog ):
	
	def __init__( self, parent ):
		wx.Dialog.__init__  ( self, parent, id = wx.ID_ANY, title = wx.EmptyString, pos = wx.DefaultPosition, size = wx.Size( 428,111 ), style = wx.DEFAULT_DIALOG_STYLE|wx.STAY_ON_TOP )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		bSizer2 = wx.BoxSizer( wx.VERTICAL )
		
		self.messageLabel = wx.StaticText( self, wx.ID_ANY, u"Message", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.messageLabel.Wrap( -1 )
		bSizer2.Add( self.messageLabel, 0, wx.ALL|wx.ALIGN_CENTER_HORIZONTAL, 5 )
		
		bSizer3 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.overwriteButton = wx.Button( self, wx.ID_ANY, u"Overwrite", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer3.Add( self.overwriteButton, 0, wx.ALL, 5 )
		
		self.increaseButton = wx.Button( self, wx.ID_ANY, u"Increase number", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer3.Add( self.increaseButton, 0, wx.ALL, 5 )
		
		self.cancelButton = wx.Button( self, wx.ID_ANY, u"Cancel", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer3.Add( self.cancelButton, 0, wx.ALL, 5 )
		
		bSizer2.Add( bSizer3, 1, wx.ALIGN_CENTER_HORIZONTAL|wx.TOP, 5 )
		
		self.SetSizer( bSizer2 )
		self.Layout()
		
		# Connect Events
		self.overwriteButton.Bind( wx.EVT_BUTTON, self.onOverwrite )
		self.increaseButton.Bind( wx.EVT_BUTTON, self.onIncrease )
		self.cancelButton.Bind( wx.EVT_BUTTON, self.onCancel )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onOverwrite( self, event ):
		event.Skip()
	
	def onIncrease( self, event ):
		event.Skip()
	
	def onCancel( self, event ):
		event.Skip()
	

