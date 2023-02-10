/*
 * holoCalculations.c
 *
 *  Created on: 7 Jul 2010
 *      Author: landen
 *
 *  Call a method from Python with something similar to
 *
 *  import ctypes
 *  dll = ctypes.CDLL(path)
 *  assert 0 == dll._fastGenerateSpotInFourierPlane( \
 *      self.dataArray.ctypes.data, self.dataArray.ctypes.shape, \
 *      posFP.ctypes.data, posFP.ctypes.shape, \
 *      ctypes.c_int(self.axisPosition[0]), ctypes.c_int(self.axisPosition[1]), \
 *      ctypes.c_float(self.axisAngle[0]), ctypes.c_float(self.axisAngle[1]), \
 *      ctypes.c_float(f), ctypes.c_float(wavelength), \
 *      ctypes.c_float(pixelSize))
 */

#include <math.h>
#include <complex.h>

int _fastGenerateSpotInFourierPlane(float *array, const int *shape,
		const float *positions, const int *positions_shape,
		const int axis_pos_x, const int axis_pos_y,
		const float axis_angle_x, const float axis_angle_y,
		const float f, const float wavelength, const float pixelSize) {
	long x, y, k;
	int dim_x = shape[0], dim_y = shape[1];
	int pos_dim_y = positions_shape[1];
	const float pi = acos(-1);
	for (x=0; x<dim_x; x++) {
		for (y=0; y<dim_y; y++) {
			float *val;
			val = array + dim_y*x + y;
			float x_holo, y_holo;
			x_holo = (x-axis_pos_x)*cos(axis_angle_x)*pixelSize;
			y_holo = (y-axis_pos_y)*cos(axis_angle_y)*pixelSize;
			float complex value = 0 + 0i;
			for (k=0; k<pos_dim_y; k++) {
				float x_spot, y_spot, z_spot;
				x_spot = positions[k+0*pos_dim_y];
				y_spot = positions[k+1*pos_dim_y];
				z_spot = positions[k+2*pos_dim_y];
				float temp_r;
				float complex temp_c;
				temp_r = pi*z_spot/(wavelength*pow(f,2))*(pow(x_holo,2) +
						pow(y_holo,2)) + 2*pi/(wavelength*f)*(x_holo*x_spot +
								y_holo*y_spot);
				temp_c = temp_r + 0i;
				value += cexpf(I*temp_c);
			}
			*val = cargf(value);
		}
	}
	return 0;
}
