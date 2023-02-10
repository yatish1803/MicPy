#===============================================================================
# handythread.py of Cookbook/Multithreading 
#===============================================================================

import itertools
import sys
import threading


def applyParallel(f, l, threads = None, return_ = False, *args_f):
	"""Apply function f to each element of list l in parallel.
	
	Based on Code from http://www.scipy.org/Cookbook/Multithreading. 
	Original name of method was 'foreach'."""
	if threads == None:
		threads = 5
	if threads>1:
		iteratorlock = threading.Lock()
		exceptions = []
		if return_:
			n = 0
			d = {}
			i = itertools.izip(itertools.count(), l.__iter__())
		else:
			i = l.__iter__()


		def runall():
			while True:
				iteratorlock.acquire()
				try:
					try:
						if exceptions:
							return
						v = i.next()
					finally:
						iteratorlock.release()
				except StopIteration:
					return
				try:
					if return_:
						n, x = v
						d[n] = f(x, *args_f)
					else:
						f(v, *args_f)
				except:
					e = sys.exc_info()
					iteratorlock.acquire()
					try:
						exceptions.append(e)
					finally:
						iteratorlock.release()
		
		threadlist = [threading.Thread(target=runall) for _ in xrange(threads)]
		for t in threadlist:
			t.start()
		for t in threadlist:
			t.join()
		if exceptions:
			a, b, c = exceptions[0]
			raise a, b, c
		if return_:
			r = d.items()
			r.sort()
			return [v for (n,v) in r]
	else:
		if return_:
			return [f(v, *args_f) for v in l]
		else:
			for v in l:
				f(v, *args_f)
			return
