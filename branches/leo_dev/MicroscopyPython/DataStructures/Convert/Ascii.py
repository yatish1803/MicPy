from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.Utilities import load


def waveFromAfmAscii(filename, dataLabels):
	"""Load AFM measurement results to a 2D-L{Wave}.
	
	This function will use L{load} with the parameter 'afm-ascii' to
	load the data in the given file. The '\Scan size:' information in
	the header is used to find the correct dx value of the returned
	L{Wave}. A square scan region with equal dx in both dimensions is
	assumed.
	
	@param filename: Name of the ascii file that contains the AFM data
	@type filename: String
	
	@param dataLabels: The labels of the different datasets in the
	ascii file. See L{Wave.__init__}
	@type dataLabels: List of Strings
	
	@return: The data in the ascii file is scaled with 1e-9 if the
	exported units are 'nm'. All other units are left unscaled.
	@rtype: 2D-L{Wave}"""
	
	data = load(filename, 'AFM-ascii')
	data = data[:, -1::-1]
	
	infile = file(filename + '.asc')
	
	for line in infile:
		if line[:11] == '\Scan size:':
			scanSize = 1e-9 * float(line[12:-3])
			break
	
	dx = scanSize / (data.shape[1] - 1)

	return Wave.Wave(data, dataLabels, [0.0, 0.0], [dx, dx], ['x', 'y'])
