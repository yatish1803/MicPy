from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.Displays.Chaco import Chaco2dSlicer
from MicroscopyPython.Displays.Matplotlib import wave1dPlot, waveImagePlot
import matplotlib.pyplot as P


def autoPlot(wave, selection):
	plotWave = Wave.waveReduceDimensions(wave)

	if plotWave.nDims == 1:
		P.figure()
		wave1dPlot(plotWave, selection)

	if plotWave.nDims == 2:
		P.figure()
		waveImagePlot(plotWave, selection)

	if plotWave.nDims == 3:
		s = Chaco2dSlicer(wave)
		s.setDataset(selection)