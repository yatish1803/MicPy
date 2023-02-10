#pragma rtGlobals=1		// Use modern global access method.

// This function creates an equally spaced wave from the piezo log data that was created by the 
// current version (16.1.2010) of Micpy. "refWave" determines the number of points and scaling of 
// the output wave.
// V1.0 (Tim)
Function XYpiezoLogs2wave(refWave, [subOffset])
	wave refWave
		// number of points and scaling are taken from this wave.		
	variable subOffset	
		// if set to 1 the first Position is defined as zero. (default: 0)
	
	subOffset =  paramIsdefault(subOffset) ? 0 : subOffset
	
	wave t_
	wave x_
	wave y_
	
	
	nvar h_startTime
	duplicate/O t_ t_sub
	t_sub -= h_startTime
	
		
	duplicate/O refWave piezoLogX
	duplicate/O refWave piezoLogY
	piezoLogX = 0
	piezoLogY = 0	
	
	variable n, t_pnt, next_pnt
	// set alle positions without the last one:
	for (n=0; n<numpnts(t_sub)-1; n+=1)
		t_pnt = x2pnt(piezoLogX, t_sub[n])
		next_pnt = x2pnt(piezoLogX, t_sub[n+1])		
		piezoLogX[t_pnt, next_pnt-1] = x_[n]
		piezoLogY[t_pnt, next_pnt-1] = y_[n]		
	endfor
	// set the last position:
	t_pnt = x2pnt(piezoLogX, t_sub[n])	
	piezoLogX[t_pnt, ] = x_[n]
	piezoLogY[t_pnt, ] = y_[n]	
		
	piezoLogY *= -1
	
	if (subOffset)
		variable sub = piezoLogX[0] 
		piezoLogX -= sub
		sub = piezoLogY[0] 
		piezoLogY -= sub
	endif
		
	killwaves/Z t_sub
End