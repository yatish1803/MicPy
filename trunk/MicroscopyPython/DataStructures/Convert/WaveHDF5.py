from MicroscopyPython.Core import info
from MicroscopyPython.DataStructures import Wave
import os.path


def waveToHDF5(wave, filename, force=False):
	if not force and os.path.exists(filename):
		info('wavetoHDF5: file already exists')
	else:
		Wave.waveSaveAsHDF5(wave, filename)
