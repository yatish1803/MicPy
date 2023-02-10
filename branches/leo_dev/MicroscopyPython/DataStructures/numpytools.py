import numpy as N

def cycleIter(array, count=-1, ret=False, axis=0):
	"""Repeatedly iterates over an axis of an array.
	
	Returns an Iterator object yielding a Numpy array.
	
	Note that the reference to the items is yielded, so an array can also been 
	modified. If count < 0, the iterator does not stop. Otherwise, it 
	iterates over the array count times.
	
	If ret is True, the iterator returns at the end of the array.
	
	Warning: Be careful when using this iterator with a for loop and count < 0.  
	Usually, the loop will not terminate. In most cases, you should use
		
		iter = cycleIter(array)
		subarray = iter.next()
		subarray[:] = [...] # or 
		var = subarray
		
	"""
	# N.rollaxis returns a view an array
	a = N.rollaxis(array, axis)
	n = 0
	while n < count or count < 0:
		for i in a:
			yield i
		if ret:
			for i in a[-1::-1]:
				yield i
		n += 1

def indexedCycleIter(array, count=-1, ret=False, axis=0, startIndex=0):
	"""Repeatedly iterates over an axis of an array. An iteration index is 
	yielded in addition.
	
	Returns an Iterator object yielding a tuple (Integer, NumPy array).
	
	Note that the reference to the items is yielded, so an array can also been 
	modified. If count < 0, the iterator does not stop. Otherwise, it 
	iterates over the array count times.
	
	If ret is True, the iterator returns at the end of the array.
	
	Warning: Be careful when using this iterator with a for loop and count < 0.  
	Usually, the loop will not terminate. In most cases, you should use
		
		iter = indexedCycleIter(array)
		i, subarray = iter.next()
		subarray[:] = [...] # or 
		var = subarray
		
	"""
	for ind, it in enumerate(cycleIter(array, count, ret, axis)):
		if ind >= startIndex:
			yield ind, it
