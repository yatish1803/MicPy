#***** setupTheory.py *****

# This file is a setup file for MicroscopyPython. It will start a
# session that can be used to do theoretical computations.

import numpy as N
import pylab as P

import MicroscopyPython as M
from MicroscopyPython import Controllers, GUIElements, wxGlade

M.application = GUIElements.MicPyWxApplication( \
	shellPos = (118,644), \
	shellSize = (700,380))
gui = M.application

gui.logWindow = GUIElements.LogWindow(pos = (818, 893))

theory = Controllers.TheoryController()
gui.theoryControlWindow = wxGlade.TheoryControlWindow(theory, \
	pos = (118, 135))

M.Utilities.rebuildMicPyC()
import MicroscopyPython.MicPyC

gui.mainLoop()
