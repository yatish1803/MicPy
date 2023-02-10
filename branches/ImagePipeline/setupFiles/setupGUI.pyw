#***** setupGUI.py *****

# This file is a sample file for how to use MicroscopyPython. No
# hardware is accessible. To customize MicroscopyPython, make a copy
# of this file and modify it.

import numpy as N
import pylab as P
from scipy.constants import *
from math import *

import MicroscopyPython as M
from MicroscopyPython import GUIElements

M.application = GUIElements.MicPyWxApplication( \
	shellPos = (0,614), \
	shellSize = (700,380))

M.getApp().mainLoop()