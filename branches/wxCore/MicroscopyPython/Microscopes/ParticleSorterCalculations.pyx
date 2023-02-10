import numpy as np
cimport numpy as np

# get x position for velocity < max velocity
cdef inline double x_a(double t, double t1, double v1, double a1, double x1): 
	return a1/2*(t-t1+v1/a1)**2+x1-v1**2/2/a1

# get x position for max velocity
cdef inline double x_b(double t, double t2, double v2, double x2): 
	return x2+v2*(t-t2)

# get velocity for a parameter set
cdef inline double v(double t, double t1, double v1, double a1): 
	return a1*(t-t1)+v1

def _calculateTrapPath(np.ndarray[np.float64_t, ndim=2] path not None, \
	np.ndarray[np.float64_t, ndim=2] trapStartCoordinates not None, \
	double xend, \
	np.ndarray[np.float64_t, ndim=1] t not None, \
	double t1, \
	double v1, double v2, double a1, \
	double flowVelocity):
	
	cdef int length = path.shape[1]
	cdef int i, i_p
	cdef double x1, y1, xi, yi, vi, x2, t2
	upwards = True
	
	i = 0
	for (x1, y1) in trapStartCoordinates.T:
		upwards = (x1 < xend)
		xi = x1
		i_p = i
		while (xi < xend) == upwards and i < length:
			vi = v(t[i-i_p], t1, v1, a1)
			if (vi <= v2) == upwards:
				xi = x_a(t[i-i_p], t1, v1, a1, x1)
				x2 = xi
				t2 = t[i-i_p]
			else:
				xi = x_b(t[i-i_p], t2, v2, x2)
			yi = y1 + flowVelocity * (t[i])
			path[0,i] = xi
			path[1,i] = yi
			i += 1
					
	return i  