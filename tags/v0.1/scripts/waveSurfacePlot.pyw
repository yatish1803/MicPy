import sys
from MicroscopyPython import Display, Utilities
from enthought.mayavi import mlab

name = sys.argv[1].replace('.pkl', '')
wave = Utilities.load(name)
figures = []
for i in range(len(wave.dataLabels)):
	figures.append(mlab.figure())
	Display.waveSurfacePlot(wave, i)

mlab.show()