import numpy as N


def generateMicPyVoltageHeader(sampleRate, x0, scaled, ranges, \
	offsetVoltage, labels):
	"""Generate a String to be used as a header in MicPyVoltage files.
	
	This function returns a 
	@param sampleRate: The sampleRate to store, in Herz.
	@type sampleRate: Float
	
	@param x0: The coordinate of the first value, in seconds.
	@type x0: Float
	
	@param scaled: Defines wether the values are scaled in volts or are
	raw data.
	@type scaled: Bool
	
	@param ranges: The ranges of data acquisition that were active
	during acquisition, in volts.
	@type ranges: [[low, high], [low, high], ...]
	
	@param offsetVoltage: An offset of the signals in volts which is
	added before digitalization
	@type ranges: Float array
	
	@param labels: The names of the channels. Only 100 characters are
	stored per channel.
	@type labels: List of Stings
	
	@return: A String that shall be written to a file. Aftwards the
	data can be written to the same file. The file is then a
	.MicPyVoltage file.
	@rtype: String"""
	n = len(ranges)
	assert n == len(labels)
	
	header = 'MicPyVoltage, vers. 2011-05-10'
	
	generalInformation = N.array( \
		(n, sampleRate, x0, scaled), \
		dtype = float)
	header += generalInformation.tostring()
	
	for i in range(n):
		header += labels[i].ljust(100)[:100]
		header += N.array(ranges[i], dtype = float).tostring()
		header += N.array(offsetVoltage[i], dtype = float).tostring()
	
	return header
	
def decomposeMPV(inputMPV, points):
	"""Function loads the MicPyVoltage (MPV) inputMPV and saves a new
	MPV file for each dataLabel in inputMPV.
	
	@param inputMPV: file name of the MPV file (without '.MicPyVoltage' !)
	@type inputMPV: string

	@param points: maximum number of points in one the MPV file. If length of
	the waves inputMPV are larger, they are split. 
	@type points: integer
	
	@return: New MicPyVoltage files, named like 'inputMPV + _ + dataLabel[0]', ..."""
	import MicroscopyPython.DataStructures.Convert.MicPyVoltage as \
		ConvertVoltage
	
	w, file, _, _, _ = ConvertVoltage.waveFrom1dStream(inputMPV, noData = True)
	file.close()		
		
		
	for i in range(len(w.dataLabels)):
		data = ConvertVoltage.waveFrom1dStreamSelectedChannels(inputMPV, [i])	
		
		length = data.data.shape[1]
		num = N.int(N.floor(length / points))
		endPoints = length - (num * points)
		for j in range(num):
			data1 = N.zeros([1,points])
			data1[0,0:points] = data.data[0,j*points:(j+1)*points]
			data.data = data1
			data.shape = (data1.shape[1],)
			data1 = 0
			ConvertVoltage.waveTo1dStream(data, [0], \
				inputMPV + '_' + w.dataLabels[i] + '_' + str(j))
			data = 0
			data = ConvertVoltage.waveFrom1dStreamSelectedChannels( \
				inputMPV, [i])
		if (endPoints > 0):
			j += 1
			data1 = N.zeros([1,endPoints])
			data1[0,0:endPoints] = data.data[0,j*points:(j*points + endPoints)]
			data.data = data1
			data.shape = (data1.shape[1],)
			data1 = 0
			ConvertVoltage.waveTo1dStream(data, [0], \
				inputMPV + '_' + w.dataLabels[i] + '_' + str(j))
			data = 0
			data = ConvertVoltage.waveFrom1dStreamSelectedChannels( \
				inputMPV, [i])
		
		data = 0
