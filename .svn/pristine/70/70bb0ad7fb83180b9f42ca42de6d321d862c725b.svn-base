#pragma rtGlobals=1		// Use modern global access method.

Menu "MicPy-Import"
	"\\M0Load .MicPyVoltage File...", LoadMicPyVoltage("")
	"\\M0Load .MicPyVoltage File (unscaled) ..", LoadMicPyVoltage("",scale=0)	
	"\\M0Load .MicPyVoltage File and append...", appendMicPyVoltage()
End

// Reads the header of a *.MicPyVoltage file and loads the waves. Existing waves with the same name will be overwritten.
// pathToFile -> can contain the name of the file to open. An dialog will appear if the string is invalid or empty.
// startTime   -> If 1 the x-offset of the waves is set to the absolute time of the measurement. If not the waves start at t = 0.
//                     default: startTime = 0
// scale		-> If the data, that will be loaded, is unscaled, "scale" = 1 will scale the data.
//			    default: scale = 1
Function  LoadMicPyVoltage(pathToFile,[startTime, scale])
	string pathToFile
	variable startTime
	variable scale
	
	// set default value
	startTime = ParamIsDefault(startTime) ? 0 : startTime
	scale = ParamIsDefault(scale) ? 1 : 0
	
	// ********************************
	// Read the header
	// ********************************	
	variable refNum
	Open/R/T=".Mi*" refNum as pathToFile
	if (refNum == 0)
		return -1						// User canceled
	endif
	print ""
	print "# Reading MicPyVoltage file.."
	print "# Filename: " + S_fileName
	print ""
	string/G h_fileName = S_fileName
	// ToDo: Print more Information about the loaded data here.
	
	// 30 byte string containing the version information
	variable stringLength = 30 
	string/G h_version
	string strName
	variable i	
	variable bytesToSkip	
	FReadLine/N=(stringLength) refNum, h_version
	do
	while (stringmatch(removeEnding(h_version, " ") ,h_version) != 1)
	if (stringmatch(h_version, "MicPyVoltage, vers. 2008-12-16"))
		// 4*8 byte		
		variable/G h_numberOfChannels
		FBinRead/f=5/b=3 refNum, h_numberOfChannels
		
		variable/G h_sampleRate
		FBinRead/f=5/b=3 refNum, h_sampleRate
		
		variable/G h_startTime
		FBinRead/f=5/b=3 refNum, h_startTime
		variable/G h_scaledAcquisition
		FBinRead/f=5/b=3 refNum, h_scaledAcquisition
		
		//100 byte string + 2*8 byte float per channel

		for (i=0; i<h_numberOfChannels; i+=1)
			strName = "h_"+num2str(i)+"_channelName"
			string/G $(strName)
			stringLength = 100 
			FReadLine/N=(stringLength) refNum, $strName

			SVAR tmp_str = $strName; string tmp_str1
			do			
				tmp_str1 = tmp_str; tmp_str = removeEnding(tmp_str, " ")
			while (stringmatch(tmp_str1,tmp_str ) != 1)
						
			strName = "h_"+num2str(i)+"_upperRange"
			variable/G $strName
			FBinRead/f=5/b=3 refNum, $strName
			
			strName = "h_"+num2str(i)+"_lowerRange"
			variable/G $strName
			FBinRead/f=5/b=3 refNum, $strName
			
		endfor
		bytesToSkip = 30 + 4*8 + h_numberOfChannels * 116
	elseif (stringmatch(h_version, "MicPyVoltage, vers. 2011-05-10"))
		// 4*8 byte		
		variable/G h_numberOfChannels
		FBinRead/f=5/b=3 refNum, h_numberOfChannels
		
		variable/G h_sampleRate
		FBinRead/f=5/b=3 refNum, h_sampleRate
		
		variable/G h_startTime
		FBinRead/f=5/b=3 refNum, h_startTime
		variable/G h_scaledAcquisition
		FBinRead/f=5/b=3 refNum, h_scaledAcquisition
		
		//100 byte string + 2*8 byte float per channel
		for (i=0; i<h_numberOfChannels; i+=1)
			strName = "h_"+num2str(i)+"_channelName"
			string/G $(strName)
			stringLength = 100 
			FReadLine/N=(stringLength) refNum, $strName

			SVAR tmp_str = $strName; string tmp_str2
			do			
				tmp_str2 = tmp_str; tmp_str = removeEnding(tmp_str, " ")
			while (stringmatch(tmp_str2,tmp_str ) != 1)
						
			strName = "h_"+num2str(i)+"_upperRange"
			variable/G $strName
			FBinRead/f=5/b=3 refNum, $strName
			
			strName = "h_"+num2str(i)+"_lowerRange"
			variable/G $strName
			FBinRead/f=5/b=3 refNum, $strName
			
			strName = "h_"+num2str(i)+"_offsetVoltage"
			variable/G $strName
			FBinRead/f=5/b=3 refNum, $strName
			
			
		endfor
		bytesToSkip = 30 + 4*8 + h_numberOfChannels * (116+8)
		
	else
		print "! Wrong version: " + h_version
		print "! Only \"MicPyVoltage, vers. 2008-12-16 and vers. 2011-05-10 \" is supported so far."
		print "Loading canceled"
		return -1
	endif
	
	Close refNum
	
	// ********************************
	// Load the waves from the file
	// ********************************
	// ToDo: may be the "open" and "FBinRead" command can be used to read only a part of a file. 
	
	variable timeOffset = 0
	if (startTime) 
		timeOffset = h_startTime
	endif

	if (h_scaledAcquisition)
		// scaled acquisition
		GBLoadWave/Q/O/B/V/N = signal/S = (bytesToSkip)/T={2, 2}/W = (h_numberOfChannels) S_fileName	
	else
		// unscaled acqusition
		if (scale == 1)
			// scale the data (data stored as float)
			GBLoadWave/Q/O/B/V/N = signal/S = (bytesToSkip)/T={16, 2}/W = (h_numberOfChannels) S_fileName
			for (i=0; i<h_numberOfChannels; i+=1)			
				wave tmp_wave = $("signal" + num2str(i))
				nvar upperRange = $("h_" + num2str(i) + "_upperRange")			
				tmp_wave = 	2.0*upperRange / (2^12-2 ) * tmp_wave /// !!! is 12 bit valid for all NiDaQ cards ?? 
			endfor			
		else
			// do not scale the data (data stored as int16)
			GBLoadWave/Q/O/B/V/N = signal/S = (bytesToSkip)/T={16, 16}/W = (h_numberOfChannels) S_fileName
		endif
	endif
	
	for (i=0; i<h_numberOfChannels; i+=1)			
		SetScale/P x timeOffset, 1.0/h_sampleRate, "s", $("signal" + num2str(i))
		SVAR tmp_str = $("h_" + num2str(i) + "_channelName")
		
		Duplicate/O $( "signal" + num2str(i) ), $tmp_str
		Killwaves/Z  $( "signal" + num2str(i) )
	endfor		

End

// If unscaled data is loaded, this function can be used to convert the integer wave into a float wave.
Function convert2Float(iw)
	wave iw
	make/S/O/N=(numpnts(iw)) $(nameofwave(iw) + "_tmp");
	wave ow_tmp = $(nameofwave(iw) + "_tmp")
	ow_tmp = iw
	setscale/P x, leftX(ow_tmp), deltaX(ow_tmp), "s", ow_tmp
	duplicate/O ow_tmp iw
	killwaves/Z ow_tmp	
End


Function appendMicPyVoltage()
	
	String savedDF= GetDataFolder(1)
	NewDataFolder/O tmp
	SetDataFolder tmp
	loadMicPyVoltage("")
	SetDataFolder savedDF

	svar h_0_channelName
	string iw1s = h_0_channelName
	
	wave iw1s_new = $(":tmp:"+iw1s)
	
	concatenate/O/NP {$(iw1s), iw1s_new }, $(iw1s)
	
	killdataFolder	 tmp
End