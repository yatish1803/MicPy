import numpy as N
import ctypes as C


class FFTW:
	"""
		
	"""
	def __init__(self,dataPoints):
		
		self.fftw3f = C.cdll.LoadLibrary("libfftw3f-3.dll")
		#erstellung des Arrays
		self.dataPoints = dataPoints
		ff_array_model = C.c_float*2
		ff_array_model = ff_array_model*dataPoints
		self.ff_array_X = ff_array_model()
		self.ff_array_K = ff_array_model()
		self.createPlan1D(self.ff_array_X, self.ff_array_K, dataPoints)
		
	def createPlan1D(self, Xraum, Kraum, dataPoints):
		plan_model = C.c_int32*2
		self.plan = plan_model()
		self.plan[1] = self.fftw3f.fftwf_plan_dft_3d(1,1,dataPoints,\
						Kraum,Xraum,1,0) # backward = 1 , fftwf_measure = 0U
		self.plan[0] = self.fftw3f.fftwf_plan_dft_3d(1,1,dataPoints\
												,Xraum,Kraum,-1,0)# forward = -1
	
	def NumpyToComplex(self, nump):
		
		assert nump.shape[0] == self.dataPoints
		for i in range(0,self.dataPoints):
			self.ff_array_X[i][0] = C.c_float(nump[i])
			self.ff_array_X[i][1] = 0
	
	def X_ComplexToNumpy(self):
		nump_real   = N.zeros(self.dataPoints,dtype = float)
		nump_img	= N.zeros(self.dataPoints,dtype = float)
		for i in range(0,self.dataPoints):
			nump_real[i]	= self.ff_array_X[i][0]
			nump_img[i]	 = self.ff_array_X[i][1]
		return nump_real,nump_img
	
	def K_ComplexToNumpy(self):
		nump_real   = N.zeros(self.dataPoints,dtype = float)
		nump_img	= N.zeros(self.dataPoints,dtype = float)
		for i in range(0,self.dataPoints):
			nump_real[i]	= self.ff_array_K[i][0]
			nump_img[i]	 = self.ff_array_K[i][1]
		return nump_real,nump_img
	
	def AutoCorr(self,numpArray):
		self.NumpyToComplex(numpArray)
		self.fftw3f.fftwf_execute(self.plan[0])
		#return self.K_ComplexToNumpy()
		
		
		
		for i in range(0, self.dataPoints):
			buffer = self.ff_array_K[i][0]
			self.ff_array_K[i][0] = self.ff_array_K[i][0]*\
				self.ff_array_K[i][0] + self.ff_array_K[i][1]\
					*self.ff_array_K[i][1] 
			self.ff_array_K[i][1] = 0
			"""buffer*self.ff_array_K[i][1]*2"""
		
		self.fftw3f.fftwf_execute(self.plan[1])
		
		return self.X_ComplexToNumpy()	
