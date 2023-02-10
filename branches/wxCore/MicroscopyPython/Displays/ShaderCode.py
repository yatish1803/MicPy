#===============================================================================
# This file contains a class for every pair of OpenGL shader codes. They can 
# be used with 
# 	SLMFrame.loadShaderCode(class).
#===============================================================================

class spots:
	"""Shader codes for holograms that generate spots in the Fourier plane 
	of a lens."""
	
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
		uniform vec4 spots[maxn]; // (x, y, z in meters, amplitude)
		uniform float lambda = 1.064e-6;
		uniform float pixelsize = 8e-6;
		uniform float f = 400e-3;
		uniform vec2 size = vec2(1080, 1080);
		uniform vec2 center = vec2(540, 540);
		uniform vec2 axisangle = vec2(0, 0);
		uniform float offset[maxn]; 

		void main(void)
		{
			// texture ranges from 0 to 1 in x and y
			vec2 xy = gl_TexCoord[0].xy; 
			// coordinates on SLM in meters
			vec2 rho = (xy - center / size) * cos(axisangle) * pixelsize * size; 
			vec2 field = vec2(0.0, 0.0); // complex field
			// Some (older) graphic cards need a fixed boundary in for loops: 
			// n -> maxn
			for(int i=0; i<maxn; i++){
				if (i < n) {
					vec3 r = spots[i].xyz;
					// prism (lateral)
					float phi = 2.0 * pi / lambda / f * dot(rho, r.xy); 
					// and lens (axial)
					phi -= 2.0 * pi * dot(rho, rho) * r.z / lambda / f / f; 
					phi += offset[i];
					field += vec2(cos(phi), sin(phi));
				} else {
					continue;
				}
			}
			float phase = 0.0;
			if (field.x != 0.0) {
				phase = atan(field.y, field.x);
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