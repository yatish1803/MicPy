#***** setupGUI.py *****

# This file is a sample file for how to use MicroscopyPython. No
# hardware is accessible. To customize MicroscopyPython, make a copy
# of this file and modify it.

from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication
from math import *
from scipy.constants import *
import MicroscopyPython as M
import numpy as N
import pylab as P


M.application = MicPyWxApplication( \
	shellPos = (0,614), \
	shellSize = (700,380))

M.getApp().mainLoop()