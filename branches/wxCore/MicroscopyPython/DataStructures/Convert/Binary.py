from MicroscopyPython.DataStructures import Wave
import numpy as N


def waveFromBin(filename, channelNames, dt):
	"""Legacy function to read deprecated .bin files.
	
	Reads a .bin file in interleaved format with the number of
	channels according to channelNames.
	
	@return: The data in a correctly scaled wave.
	@rtype: L{Wave.Wave}"""
	
	data = N.fromfile(filename + '.bin', dtype = N.float64)
	
	data = data.reshape(-1, len(channelNames))
	data = data.transpose()
	
	return Wave.Wave(data, channelNames, x0 = [0], dx = [dt], \
		coordinateLabels = ['t'], copy = False)
