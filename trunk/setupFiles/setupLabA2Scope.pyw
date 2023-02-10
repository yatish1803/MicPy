from MicroscopyPython import Settings, Definitions
from MicroscopyPython.Controllers import TheoryController
from MicroscopyPython.GUIElements import MicPyWxApplication, LogWindow
from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython.wxGlade.ScopeControlWindow import ScopeControlWindow
from MicroscopyPython.wxGlade.TheoryControlWindow import TheoryControlWindow
import MicroscopyPython as M
import numpy as N
import pylab as P


# ***** setup a GUI *****

M.application = MicPyWxApplication(shellPos = (1681, 600), \
	shellSize = (640, 422))
gui = M.application
gui.logWindow = LogWindow(pos = (2321, 891))

# ***** setup data acquisition *****

scopeManager = ScopeManager(Settings.NIDAQmx.dllpath, device = 1, \
   channels = (0, 1, 2), \
   definitions = Definitions.NIDAQ.PCI6133, sampleRate = 2000, \
   numberOfSamples = 200)
sm = scopeManager

gui.scopeControlWindow = ScopeControlWindow( \
   scopeManager, pos = (2321, 661))

scopeManager.start()

gui.shellWindow.todoOnClose.extend([ \
   lambda : scopeManager.setState('stop', updateGUI = False)])

scopeManager.addScopeWindow([0, 1, 2], (1681, 0), (500, 600), \
    'ch0, ch1, ch2')

# ***** setup Theory ****

theory = TheoryController()
gui.theoryControlWindow = TheoryControlWindow(theory, \
	pos = (2719, 513))

# ***** Start *****
if __name__ == "__main__":
	gui.mainLoop()
