#===============================================================================
# This file contains a class for every pair of OpenGL shader codes. They can 
# be used with 
# 	SLMFrame.loadShaderCode(class).
#===============================================================================

class spots:
	"""Shader codes for holograms that generate spots in the Fourier plane 
	of a lens.
	
	Version 1.20 in GLGS (OpenGL Shader Language) refers to OpenGL 2.1.
	For newer graphics cards a newer version could be used.
	"""
	
	vertexShaderCode = '''
		#version 120
		void main() {
			// transform the vertex position
			gl_Position = gl_ModelViewProjectionMatrix * gl_Vertex;
			// pass through the texture coordinate
			gl_TexCoord[0] = gl_TextureMatrix[0] * gl_MultiTexCoord0;
		}'''
	
	fragmentShaderCode = '''
		#version 120
		const float pi = 3.141; 
		const vec4 white = vec4(1.0, 1.0, 1.0, 1.0);
		const int maxn = 100;
		uniform int n = 1; 						// number of spots
		uniform vec3 spots[maxn]; 				// (x, y, z) in meters
		uniform vec2 props[maxn]; 				// (aperture, intensity) in ratios of 1.0
		uniform float offset[maxn]; 			// phase offset for spots
		uniform float lambda = 1.064e-6; 		// wavelength in meters
		uniform float pixelsize = 8e-6 * 1.32; 	// pixel size in back focal plane in meters
		uniform float f = 4.11e-3; 				// focal length of lens in meters
		uniform vec2 size = vec2(1080, 1080); 	// size of hologram in pixels
		uniform vec2 center = vec2(540, 540); 	// beam center position on hologram 
		uniform vec2 axisangle = vec2(0, 0); 	// incident angle of beam on hologram
		uniform float aperture = 540; 			// aperture radius in pixels
		uniform float zernikeCoeff[12]; 		// Zernike coefficients of for aberration correction
		uniform float na = 1.2; 				// numerical aperture of lens
		uniform float nm = 1.33; 				// refractive index of medium

		void main(void)
		{
			// texture ranges from 0 to 1 in x and y (see SLMFrame.OnDraw())
			vec2 texture = gl_TexCoord[0].xy;
			
			// coordinates on SLM in pixels from center
			vec2 pix = (texture * size - center);
			
			// pixel count for intensity control
			float count = abs(pix.x) * size.x + abs(pix.y);
			
			// polar coordinates: 
			// radius on SLM from center in meters, angle in radians
			vec2 rho = pix * pixelsize * cos(axisangle);
			float rho2 = dot(rho, rho);
			float angle = atan(rho.y, rho.x);
			
			// Zernike radius ranges from -1 to +1 within aperture
			float zer = length(pix) / aperture;
			float zer2 = zer * zer;
			
			// wave number
			float k0 = 2.0 * pi / lambda;
			
			// complex field 
			vec2 field = vec2(0.0, 0.0);
			
			// only if within aperture
			if (length(pix) <= aperture) {
				// Some (older) graphic cards need a fixed boundary in for loops: 
				// n -> maxn
				for(int i=0; i<maxn; i++){
					if (i < n) {
						float intensity = props[i].y;
						if (mod(count, 1.0 / intensity) < 1) {
							vec3 r = spots[i].xyz;
							float aper = props[i].x;
							if (length(pix) <= aperture * aper) {
								// prism (lateral)
								float phi = k0 / f * dot(rho, r.xy);
								
								// and lens (axial)
								phi += nm * k0 * r.z * sqrt(1 - zer2);
								//phi += nm * k0 * r.z * (1 - zer2/2);
								//phi += nm * k0 * r.z * (1 - zer2/2 - zer2*zer2/8); 
								
								// correction of spherical aberrations
								float zernike02 = 2 * zer2 - 1;
								float zernike04 = 6 * zer2*zer2 - 6 * zer2 + 1;
								float zernike06 = 20 * zer2*zer2*zer2 - 30 * zer2*zer2 + 12* zer2 - 1;
								phi += zernikeCoeff[3] * zernike02;
								phi += zernikeCoeff[8] * zernike04;
								phi += zernikeCoeff[11] * zernike06;
								
								// correction of astigmatism
								//float zernike22 = rho2;
								//phi += zernikeCoeff[4] * zernike22 * cos(2 * angle);
								//phi += zernikeCoeff[5] * zernike22 * sin(2 * angle);
								
								// correction of coma
								float zernike13 = 3 * zer2 * zer - 2 * zer;
								phi += zernikeCoeff[6] * zernike13 * cos(angle);
								phi += zernikeCoeff[7] * zernike13 * sin(angle);
								
								// add phase offset
								phi += offset[i];
								
								// sum up electric field
								field += vec2(cos(phi), sin(phi));
							}
						}
					} else {
						continue;
					}
				}
			}
			float phase = 0.0;
			if (field.x != 0.0) {
				phase = atan(field.y, field.x);
			}
			phase = mod(phase + pi, 2*pi) - pi;
			gl_FragColor = white * (phase / 2.0 / pi + 0.5);
		}'''


class kVector:
	vertexShaderCode = '''
		#version 120
		void main() {
			// transform the vertex position
			gl_Position = gl_ModelViewProjectionMatrix * gl_Vertex;
			// pass through the texture coordinate
			gl_TexCoord[0] = gl_TextureMatrix[0] * gl_MultiTexCoord0;
		}'''
	
	fragmentShaderCode = '''
		#version 120
		const float pi = 3.141; 
		const vec4 white = vec4(1.0, 1.0, 1.0, 1.0);
		const int maxn = 100;
		uniform int n = 1;
		uniform vec3 k = vec3(0.0, 0.0, 0.0); 
		uniform float lambda = 1.064e-6;
		uniform float pixelsize = 8e-6;
		uniform float f = 400e-3;
		uniform vec2 size = vec2(1080, 1080);
		uniform vec2 center = vec2(540, 540);
		uniform vec2 axisangle = vec2(0, 0);
		uniform float aperture = 540;

		void main(void)
		{
			// texture ranges from 0 to 1 in x and y
			vec2 xy = gl_TexCoord[0].xy; 
			// coordinates on SLM in meters
			vec2 rho = (xy - center / size) * cos(axisangle) * pixelsize * size; 
			float phase = 0.0;
			if (length(rho) <= aperture * pixelsize) {
				phase = 2.0 * pi * dot(xy, vec2(k.x,k.y));
			}
			phase = mod(phase + pi, 2*pi) - pi;
			gl_FragColor = white * (phase / 2.0 / pi + 0.5);
		}'''


class RichardBowman:
	"""Shader code for holographic optical tweezers written by Richard Bowman 
	from the group of Miles Pagett. 
	
	The code is part of a LabView VI and sent to a process which compiles the 
	code on the graphics card. No vertex shader is sent, which should result  
	in a standard vertex shader
		
		void main() {
			gl_Position = gl_ModelViewProjectionMatrix * gl_Vertex;
		}
	
	It is not clear under which conditions this code can be used."""
		
	fragmentShaderCode = '''
		const vec4 white = vec4(1,1,1,1);
		const float pi = 3.1415;
		uniform int n;
		uniform float totalA;
		uniform vec4 spots[200];
		uniform vec2 centre=vec2(0.5,0.5);
		uniform vec2 size=vec2(7000,7000);
		uniform float f=16000;
		uniform float k=9.36;
		uniform float blazing[32];
		uniform vec4 zernikeCoefficients[3];
		uniform float nasmoothness=0.0;
		uniform float aspect = 1.0;
		void main(void)
		{
		    float totalr=0.0;
		    float totali=0.0;
		    float phase;
		    float amplitude;
		    vec2 xy=(gl_TexCoord[0].xy-centre)*size;
		    float phi=atan(xy.x,xy.y);
		    float length;
		    vec4 pos=vec4(xy / f, 1.0 - dot(xy, xy) / 2.0 / f / f, phi / k);
		    vec4 na;
		    float sx;
		    float x=0.0;//xy.x/size.x*2.0;
		    float y=0.0;//xy.y/size.y*2.0;
		    float r2=x*x+y*y;
		    vec4 zerna=vec4(2.0*x*y,2.0*r2-1.0,x*x-y*y,3.0*x*x*y-y*y*y);
		    vec4 zernb=vec4((3.0*r2-2.0)*y,(3.0*r2-2.0)*x,x*x*x-3.0*x*y*y,4.0*x*y*(x*x-y*y));
		    vec4 zernc=vec4((4.0*r2-3.0)*zerna[0],6.0*r2*r2-6*r2+1,(4.0*r2-3.0)*zerna[2],x*x*x*x-6.0*x*x*y*y+y*y*y*y);
		    int j=0;
		    for(int i=0; i<n; i++){
		        j=4*i;
		        amplitude=spots[j+1][0];
		        phase=k*dot(spots[j],pos)+spots[j+1][1];
		        na = spots[j+2];
		        amplitude *= 1.0-smoothstep(1.0,1.05,dot(na.xy-xy/size,na.xy-xy/size)/na[2]/na[2]);
		        length=sqrt(dot(spots[j+3].xyz,spots[j+3].xyz));
		        if(length>0.0){
		            sx=k*dot(vec4(pos.xyz,1.0*length),spots[j+3]);
		            if(sx!=0.0) amplitude*=sin(sx)/sx;
		        }
		        totalr += amplitude*sin(phase);
		        totali += amplitude*cos(phase);
		    }
		    amplitude = sqrt(totalr*totalr+totali*totali);
		    phase=atan(totalr,totali);
		    if(amplitude==0.0) phase=0.0;
		    if(totalA>0.0){
		        phase *= clamp(amplitude/totalA,0.0,1.0);
		    }
		    phase += dot(zernikeCoefficients[0],zerna) + dot(zernikeCoefficients[1],zernb) + dot(zernikeCoefficients[2],zernc);
		    phase = mod(phase + pi, 2*pi) -pi;
		    int phint = int(floor((phase/2.0/pi +0.5)*30.9999999));
		    float alpha = fract((phase/2.0/pi +0.5)*30.9999999);
		    gl_FragColor = white * blazing[phint]*(1.0-alpha)+blazing[phint+1]*alpha;
		}'''