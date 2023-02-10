import numpy as N


def getFrameRateFromCameraStreamFile(filename):
	streamFile = open(filename + '.MicPyMovie', 'rb')
	startIndices = N.fromfile(streamFile, dtype = N.int16, count = 2)
	stopIndices = N.fromfile(streamFile, dtype = N.int16, count = 2)
	x0 = N.fromfile(streamFile, dtype = N.float64, count = 3)
	x0[2] = 0
	dx = N.fromfile(streamFile, dtype = N.float64, count = 3)
	dx[2] = 1
	numberOfRows = stopIndices[0] - startIndices[0]
	numberOfCols = stopIndices[1] - startIndices[1]
	numberOfPixels = int(numberOfRows) * int(numberOfCols)
	t = []
	for _ in range(10):
		t.append(N.fromfile(streamFile, dtype = N.float64, count = 1)[0])
		N.fromfile(streamFile, \
			dtype = N.uint16, count = numberOfPixels)
	delta_t = N.mean(N.diff(N.array(t)))
	streamFile.close()
	return 1/delta_t
