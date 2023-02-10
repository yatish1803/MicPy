from MicroscopyPython.DataStructures import Wave
import MicroscopyPython
import numpy as N


def waveToIgorText(wave, filename, force = False):
	"""Export wave to IGOR text file.
	
	This function will write the data given in wave to the file given
	in filename. The format of the file is the IGOR text file format so
	that dragging and dropping the generated file to IGOR is possible.
	An IGOR-wave for every data set in the MicroscopyPython-wave is
	generated. The name of the dataset is used as the wave name in
	IGOR. '.' is replaced with '_' and '-' is replaced with 'neg' to
	generate proper names. Additionally, the length of the name is
	confined to 30 characters. If the dataset label is longer, it is
	shortened from the beginning. The file also contains information on
	scaling so that the data scaling in IGOR will be the same as in
	MicroscopyPython.
	
	If the file already exists, its contents will be overwritten.
	
	@param wave: The data to be saved.
	@type wave: L{Wave.Wave}
	
	@param filename: filename without extension
	@type filename: String"""
	
	outFile = MicroscopyPython.getApp().openCheckOverwrite( \
		filename + '.itx', 'w', force)
	outFile.write('IGOR\n')

	igorTypeDict = {
		N.dtype(N.float32).name : 'S',
		N.dtype(N.float64).name : 'D',
		N.dtype(N.int32).name : 'I',
		N.dtype(N.int16).name : 'W',
		N.dtype(N.uint16).name : 'W/U'}
	
	for label in wave.dataLabels:
		igorLabel = label.replace('-', 'neg').replace('.', '_')
		igorLabel = igorLabel.replace('(', '_').replace(')', '_')
		if igorLabel in ['x', 'y', 'z', 't']:
			igorLabel += '_'
		igorLabel = igorLabel[-30:]
		
		outFile.write('WAVES/' + igorTypeDict[wave.data.dtype.name])
		outFile.write('/N = (')
		for dim in range(len(wave.shape)):
			outFile.write(repr(N.int(wave.shape[dim])))
			if not dim == len(wave.shape) - 1:
				outFile.write(', ')
		outFile.write(') ' + igorLabel + '\n')
		outFile.write('BEGIN\n')
		
		data, _ = Wave.waveGetData(wave, label)
		data = data.transpose(N.roll(range(wave.nDims), -2))
		
		for slice in data:
			text = repr(slice.ravel().tolist())
			text = text[1: -1].replace(', ', '\t')
			outFile.write(text + '\n')
		
		outFile.write('END\n')
		
		for dimIndex in range(wave.nDims):
			outFile.write('X ' + generateIgorSetScaleString(igorLabel, \
				dimIndex, wave.x0[dimIndex], wave.dx[dimIndex], \
				wave.coordinateLabels[dimIndex]) + '\n')
	
	outFile.close()

def writeIgorMacro(filename, macroName, commandStrings):
	outFile = file(filename + '.ipf', 'w')
	outFile.write('macro ' + macroName + '()\n')
	
	for command in commandStrings:
		outFile.write('   ' + command + '\n')
	
	outFile.write('end\n')
	outFile.close()
	
def generateIgorGBLoadWaveString(filename, numberOfDataSets, \
	baseName, dtypePython, dtypeIgor = N.float64, skip = 0):
	"""Generate a string that loads binary file in IGOR.
	
	@param filename:	The filename of the binary file to be loaded. The
	.MicPyVoltage extension is added automatically.
	@type filename:	String
	"""
	
	string = 'GBLoadWave/O/B/V/N = ' + baseName

	# define types:
	typeDict = {
	N.dtype(N.int16).name : '16',
	N.dtype(N.float32).name : '2',
	N.dtype(N.float64).name : '4'}
	
	string += '/S=' + repr(skip)
	
	string += '/T={' + typeDict[N.dtype(dtypePython).name] + ', '
	string += typeDict[N.dtype(dtypeIgor).name] + '}'
	
	string += '/W = ' + repr(numberOfDataSets) + ' '
	
	string += '"' + filename + '.MicPyVoltage"'
	
	return string

def generateIgorSetScaleString(waveName, dimensionIndex, x0, dx, \
	coordinateLabel):
	
	dims = ['x', 'y', 'z', 't']
	
	string = 'SetScale/P ' + dims[dimensionIndex] + ' '
	string += repr(x0) + ', '
	string += repr(dx) + ', "'
	string += coordinateLabel + '", '
	string += waveName
	
	return string

def generateIgorSetVariableString(variableName, value):
	return 'variable/G ' + variableName + ' = ' + repr(value)

def generateIgorScaleString(waveName, scaling):
	return waveName + ' *= ' + repr(scaling)

def writeIPFAccordingTo1dStream(filename):
	streamFile = MicroscopyPython.getApp().openCheckOverwrite( \
		filename + '.MicPyVoltage', 'rb')

	versionString = streamFile.read(30)
	
	(nChannels, sampleRate, t0) = N.fromfile(streamFile, count = 3, \
		dtype = float)
	
	if versionString == 'MicPyVoltage, vers. 2008-05-05':
		dtype = N.float64
		skip = 54 + (nChannels * 116)
		scaled = True
	elif versionString == 'MicPyVoltage, vers. 2008-07-16':
		dtype = N.float32
		skip = 54 + (nChannels * 116)
		scaled = True
	elif versionString == 'MicPyVoltage, vers. 2008-12-16':
		skip = 62 + (nChannels * 116)
		scaled = N.fromfile(streamFile, count = 1, dtype = float)[0]
		if scaled:
			dtype = N.float32
		else:
			dtype = N.int16
	
	else:
		print 'Wrong version'

	dataLabels = []
	ranges = []
	for ch in range(int(nChannels)):
		dataLabels.append(streamFile.read(100).rstrip())
		ranges.append(N.fromfile(streamFile, count = 2, dtype = float))
	ranges = N.array(ranges)
	
	if not scaled:
		scaling = 2 * ranges.max(1) / (2 ** 16 - 1)
	
	streamFile.close()

	baseName = 'signal'

	commands = [generateIgorGBLoadWaveString( \
		filename, numberOfDataSets = nChannels, baseName = baseName, \
		dtypePython = dtype, skip = skip)]
	for ch in range(nChannels):
		waveName = baseName + repr(ch)
		if not scaled:
			commands.append(\
				generateIgorScaleString(waveName, scaling[ch]))
		commands.append(generateIgorSetScaleString( \
			waveName, dimensionIndex = 0, \
			x0 = t0, dx = 1/sampleRate, coordinateLabel = 't'))

	writeIgorMacro(filename, 'read_' + filename, commands)
