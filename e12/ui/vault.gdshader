shader_type canvas_item;
render_mode unshaded;

float ridge(float x) {
	return abs(fract(x)-.5);
}
void fragment(){
	vec2 p = UV*2.-1.;
	float x = abs(p.x);
	float cloud = sin(5.*p.x+2.*p.y+sin(6.*p.y-2.*x))*.04;
	vec3 light = mix(vec3(.02,.31,.40), vec3(.34,.12,.48), smoothstep(-.49,.49,p.x));
	vec3 sky = vec3(.014,.030,.079)+light*(1.0-smoothstep(.1,1.0,length(vec2(x-.61,p.y+.02))))*.77;
	sky += (.025+cloud)*smoothstep(-1.,.2,p.y);
	sky += light*exp(-abs(p.y-.11)*9.);
	for(int i=0;i<3;i++){
		float k = float(i);
		float y = .23+k*.12-ridge(x*5.+k)*.15-ridge(x*9.-k*.2)*.08-.24*x;
		sky = mix(sky,vec3(.03,.06,.13)+light*.08*(2.-k),smoothstep(y,y+.004,p.y));
	}
	sky *= 1.-smoothstep(.68,1.23,p.y)*.92;
	COLOR = vec4(sky,1.);
}
