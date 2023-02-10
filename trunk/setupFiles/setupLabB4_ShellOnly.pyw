#***** setupTheory.py *****

# This file is a setup file for MicroscopyPython. It will start a
# session that can be used to do theoretical computations.

from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow
import MicroscopyPython as M #@UnusedImport
import numpy as N #@UnusedImport
import matplotlib.pyplot as P #@UnusedImport


app = MicPyWxApplication()

logWindow = LogWindow()

app.mainLoop()
