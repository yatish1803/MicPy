#***** __init__.py *****

# This is the initialization file of the MicroscopyPython software.

import Core

application = Core.MicPyApplication()

def getApp():
	return application

def getShell():
	return getApp().getShell()

def getModulePath():
	return __path__[0]

def getLogAssistant():
	return getApp().getLogAssistant()