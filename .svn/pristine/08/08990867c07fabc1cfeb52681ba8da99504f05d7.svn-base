import wx
import subprocess

from _ScriptExecutionWindow import _ScriptExecutionWindow
import MicroscopyPython as M

class ScriptButtonDropTarget(wx.FileDropTarget):
	def __init__(self, scriptExecutionWindow, buttonNumber):
		wx.FileDropTarget.__init__(self)
		self.scriptExecutionWindow = scriptExecutionWindow
		self.buttonNumber = buttonNumber
	
	def OnDropFiles(self, x, y, filenames):
		path = filenames[0].replace('\\', '/')
		self.scriptExecutionWindow.setPath(self.buttonNumber, path)

class ScriptExecutionWindow(_ScriptExecutionWindow):
	def __init__(self, parent, pos):
		_ScriptExecutionWindow.__init__(self, parent)
		self.SetPosition(pos)
		
		self.buttons = [self.button0, self.button1, self.button2, \
				self.button3, self.button4]  
		self.paths = ['' for i in range(len(self.buttons))]
		for i in range(len(self.buttons)):
			dt = ScriptButtonDropTarget(self, i)
			self.buttons[i].SetDropTarget(dt)
	
	def getEventPath(self, evt):
		button = evt.GetEventObject()
		buttonNumber = self.buttons.index(button)
		return self.paths[buttonNumber]
		
	def onButton(self, evt):
		path = self.getEventPath(evt)
		command = 'execfile("' + path + '")'
		M.getShell().shell.run(command)
	
	def onEdit(self, evt):
		path = self.getEventPath(evt)
		subprocess.Popen(['scite', path])
	
	def setPath(self, buttonNumber, path):
		self.paths[buttonNumber] = path
		text = path + '\nPress middle mouse button to edit'
		tt = wx.ToolTip(text)
		self.buttons[buttonNumber].SetToolTip(tt)
		file = path.split('/')[-1]
		self.buttons[buttonNumber].SetLabel(file.split('.')[0])
	
	def OnClose(self, evt):
		self.Show(False)