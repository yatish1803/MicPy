import sys
import numpy as N
import pylab as P

from MicroscopyPython import DataStructures, Display, Theory, Utilities

name = sys.argv[1].replace('.pkl', '')
channels = [0,1,2]
powerRiseTime = 0.5e-3

# load and sort scan data
scan = Utilities.load(name)
stream = Utilities.waveFrom1dStreamSelectedChannels(name + 'Stream', channels)
sorted, ref = Theory.sortStreamWave(stream, [0,1,2], scan)
del stream

# generate bead scan
info=scan.fastLaserScanInformation
emptyTime = info['stepTime'] * info['emptyRatio']
start = emptyTime + info['darkTimes'][1] + powerRiseTime
stop = info['stepTime'] - info['darkTimes'][0]
bead = DataStructures.waveSlice(sorted, 3, start, stop)
meanBead = DataStructures.waveApplyReduction(bead, N.mean, 3)

#generate empty scan
start = info['darkTimes'][1] + powerRiseTime
stop = emptyTime - info['darkTimes'][0]
empty = DataStructures.waveSlice(sorted, 3, start = start, stop = stop)
empty = Theory.sortMultiplexedEmptyScan(empty, scan.fastLaserScanInformation['emptyShift'])
empty = DataStructures.waveApplyReduction(empty, N.mean, 3)

del sorted

# take difference of bead scan and empty scan and find bead positions
disp = Theory.processScans(bead, [0,1,2], empty, [0,1,2], N.ones(3))
meanDisp = DataStructures.waveApplyReduction(disp, N.mean, 3)

Utilities.store(meanDisp, name + '_scanPreview')

P.figure()
P.subplot(2,2,1)
Display.waveImagePlot(meanDisp, 2)
P.subplot(2,2,2)
l1 = meanDisp.data[2].min()
l2 = meanDisp.data[2].max()
Display.waveImagePlot(meanDisp, 2, ranges = (l1, l2))
P.subplot(2,2,3)
Display.waveImagePlot(meanDisp, 2, cmap = P.cm.gray)
P.subplot(2,2,4)
Display.waveImagePlot(meanDisp, 2, ranges = (l1, l2), cmap = P.cm.gray)
P.show()

