from MicroscopyPython.DataStructures import Wave
from Theory.Physics import downSample
import numpy as N
import wave as wavModule


def waveToWav(wave, selection, name):
	assert len(selection) == 2
	i = Wave.waveGetIndicesFromSelection(wave, selection)
	data = []
	outputRate = 44100
	for j in i:
		d = wave.data[j]
		if 1/wave.dx[0] > outputRate:
			downSampling = N.ceil(1/(wave.dx[0] * outputRate))
			outputRate = 1 / (wave.dx[0] * downSampling)
			d = downSample(d, downSampling)
		else:
			outputRate = 1/wave.dx[0]
		d -= d.mean()
		scaling = 2**15/N.max([d.max(), N.abs(d.min())])
		data.append(d * scaling)
	
	data = N.array(data).transpose()
	data = data.astype(N.int16)
	file = wavModule.open(name + '.wav', 'wb')
	file.setnchannels(2)
	file.setsampwidth(2)
	file.setframerate(outputRate)
	file.writeframes(data.tostring())
	file.close()
