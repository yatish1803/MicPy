#include <Python.h>
#include "C:\Python26\Lib\site-packages\numpy\core\include\numpy\arrayobject.h"

#include <math.h>

static PyObject *
MicPyC_equallySpacedHistogram(PyObject *self, PyObject *args)
{
	PyArrayObject *data, *lower, *upper;
	double binsize;
	if (!PyArg_ParseTuple(args,
			"O!O!O!d",
			&PyArray_Type, &data,
			&PyArray_Type, &lower,
			&PyArray_Type, &upper,
			&binsize))
		return NULL;

	if (data->nd != 2 || data->descr->type_num != PyArray_FLOAT) {
		PyErr_SetString(PyExc_ValueError,
			"data array must be two-dimensional and of type float");
		return NULL;
	}

	if (lower->nd != 1 || lower->descr->type_num != PyArray_FLOAT) {
		PyErr_SetString(PyExc_ValueError,
			"lower array must be one-dimensional and of type float");
		return NULL;
	}

	if (upper->nd != 1 || upper->descr->type_num != PyArray_FLOAT) {
		PyErr_SetString(PyExc_ValueError,
			"upper array must be one-dimensional and of type float");
		return NULL;
	}

	PyArrayObject *histogram;

	int histNDimensions = data->dimensions[0];

	if (histNDimensions != lower->dimensions[0] ||
			histNDimensions != upper->dimensions[0]) {
		PyErr_SetString(PyExc_ValueError,
			"len(upper) and len(lower) must match data.shape[0]");
		return NULL;
	}

	int histDimension[histNDimensions];
	int dim;
	for (dim = 0; dim < histNDimensions; dim++){
		float length =
			*(float*)(upper->data + dim * upper->strides[0]) -
			*(float*)(lower->data + dim * lower->strides[0]);
		histDimension[dim] = ceil(length / binsize);
	}
	histogram = (PyArrayObject*)PyArray_ZEROS(
		histNDimensions, histDimension, PyArray_FLOAT, 0);

	if (histogram == NULL) {
		PyErr_SetString(PyExc_MemoryError, "histogram too large");
		return NULL;
	}

	int i, offset, index, outside;
	float value;
	for (i = 0; i < data->dimensions[1]; i++){
		index = 0;
		outside = 0;
		for (dim = 0; dim < histNDimensions; dim++){
			value = *(float*)(data->data + dim * data->strides[0] + i * data->strides[1]);
			offset = (value - *(float*)(lower->data + dim * lower->strides[0])) / binsize;
			if (offset < 0 || offset >= histDimension[dim]) {
				outside = 1;
				break;
			}
			index += offset * histogram->strides[dim];
		}
		if (outside == 0)
			*(float*)(histogram->data + index) += 1;
	}

	return (PyObject*)histogram;
}

static PyObject *
MicPyC_meanSquareDisplacement(PyObject *self, PyObject *args)
{
	// Parse the arguments to a numpy array and and integer
	PyArrayObject *data;
	int shift;
	if (!PyArg_ParseTuple(args,
			"O!i",
			&PyArray_Type, &data,
			&shift))
		return NULL;
	
	// Check for data type of the input data
	if (data->descr->type_num != PyArray_FLOAT) {
		PyErr_SetString(PyExc_ValueError,
			"data array must be of type float");
		return NULL;
	}
	
	// Check the value of shift
	if (shift < 0 || shift >= data->dimensions[0]) {
		PyErr_SetString(PyExc_ValueError,
			"shift needs to be positive and < data.shape[0]");
		return NULL;
	}
	
	// Build up result numpy array
	PyArrayObject *result;
	int resultNDimensions = data->nd - 1;
	int resultDimension[resultNDimensions];
	int dim;
	for (dim = 0; dim < resultNDimensions; dim++) {
		resultDimension[dim] = data->dimensions[dim + 1];
	}
	result = (PyArrayObject*)PyArray_ZEROS(
		resultNDimensions, resultDimension, PyArray_FLOAT, 0);
	
	// setup counter for current index
	int current[resultNDimensions];
	for (dim = 0; dim < resultNDimensions; dim++) {
		current[dim] = 0;
	}
	
	// Setup variables needed for the big loop
	int running = 1;
	void *dataPointer;
	void *resultPointer;
	int numberOfPairs;
	int i;
	numberOfPairs = data->dimensions[0] - shift;
	float diff;
	
	// The big loop that processes the data
	while (running == 1) {
	
		// Find the positions of the data to process
		// and where the result shall be placed
		dataPointer = (void*)data->data;
		resultPointer = (void*)result->data;
		// Apply the current position counter
		for (dim = 0; dim < resultNDimensions; dim++) {
			dataPointer += current[dim] * data->strides[dim + 1];
			resultPointer += current[dim] * result->strides[dim];
		}
		
		// Compute squared differences
		// and store them in the result array
		for (i = 0; i < numberOfPairs; i++) {
			diff = *(float*)(dataPointer + (i * data->strides[0]));
			diff -= *(float*)(dataPointer + ((i + shift) * data->strides[0]));
			diff = diff * diff; 
			*(float*)resultPointer += diff;
		}
		
		// Find mean value of squared differences
		*(float*)resultPointer /= numberOfPairs;
		
		// Increment the current index and stop iteration if necessary
		for (dim = 0; dim <= resultNDimensions; dim++) {
			current[dim] += 1;
			if (current[dim] >= resultDimension[dim]) {
				current[dim] = 0;
				if (dim == resultNDimensions - 1) {
					running = 0;
				}
			}
			else {
				break;
			}
		}
	}
	
	return (PyObject*)result;
}


static PyMethodDef MicPyCMethods[] = {
	{"equallySpacedHistogram",
		MicPyC_equallySpacedHistogram,
		METH_VARARGS,
		"Build up n-dimensional histogram.\n""\n"
		"This function generates a histogram from the given data.\n"
		"\n"
		"@param data: The data to be histogramed. The first axis\n"
		"has length n that defines the dimension of the histogram.\n"
		"The second axis has length m and is the number of counts\n"
		"that will fill the histogram.\n"
		"@type data: 2D-Numpy-Array, dtype: float32\n"
		"\n"
		"@param lower: The lower border of the histogram."
		"@type lower: 1D-Numpy-Array, length n\n"
		"\n"
		"@param upper: The upper border of the histogram."
		"@type upper: 1D-Numpy-Array, length n\n"
		"\n"
		"@param binsize: The size of the bins in the units of the\n"
		"data. This binsize is used for all dimensions.\n"
		"@type binsize: positive Float\n"},
	{"meanSquareDisplacement",
		MicPyC_meanSquareDisplacement,
		METH_VARARGS,
		"Find mean square displacement.\n""\n"
		"This function finds one value of the mean square\n"
		"displacement of the given data for the given temporal shift.\n"
		"The data can be multidimensional. The msd is always applied\n"
		"in the first dimension, reducing the number of dimensions by\n"
		"one. Thus, the input array needs to be at least 2d.\n"
		"\n"
		"@param data: The data to be processes. This data is shifted\n"
		"by the given shift and the difference to the unshifted data\n"
		"is found. Then the differences are squared. The mean value\n"
		"is the result.\n"
		"@type data: Numpy-Array, dtype: float32, at least 2d\n"
		"\n"
		"@param shift: The temporal shift the msd shall be found for,\n"
		"given in indices.\n"
		"@type shift: positive Integer\n"}};

PyMODINIT_FUNC
initMicPyC(void)
{
	(void) Py_InitModule("MicPyC", MicPyCMethods);
	import_array();
}
