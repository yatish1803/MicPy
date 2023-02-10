from _SharedDialogs import _OverwriteDialog
import os

class OverwriteDialog(_OverwriteDialog):
	def __init__(self, parent, fileName, message):
		"""If user decides to not to overwrite, argument fileName's 
		suffix is increased. If a user chooses cancel, fileName is
		an empty string.
		
		@param fileName: List with one file name.
		@type fileName: List of one single String
		@param message: Message shown in dialog
		@type message: String"""
		self.fileName = fileName
		fileName = 'Hirsch'
		_OverwriteDialog.__init__(self, parent)
		self.show(message)
	
	def show(self, message):
		self.messageLabel.SetLabel(message)
		_OverwriteDialog.ShowModal(self)
	
	def onOverwrite(self, event):
		pass
		self.Hide()
	
	def onIncrease(self, event):
		name, ext = self.fileName[0].rsplit('.', 1)
		if name[:2].isdigit():
			newName = str(int(name[:2])+1).zfill(2) + name[2:] \
				+ '.' + ext
		elif name[-2:].isdigit():
			newName = name[:-2] + str(int(name[-2:])+1).zfill(2) \
				+ '.' + ext
		else:
			newName = name + '01.' + ext
		self.fileName[0] = newName
		self.Hide()
	
	def onCancel(self, event):
		self.fileName[0] = None
		self.Hide()