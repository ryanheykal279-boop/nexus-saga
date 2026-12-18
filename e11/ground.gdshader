shader_type spatial;
render_mode unshaded, cull_disabled;
varying vec2 ground;
void vertex(){
	ground = (MODEL_MATRIX * vec4(VERTEX,1.0)).xz;
}
float hash(vec2 p){
	vec3 p3 = fract(p.xyx * .1031);
	p3 += dot(p3,p3.yzx + 33.33);
	return fract((p3.x + p3.y)*p3.z);
}
float noise(vec2 p) {
	vec2 a=floor(p), b=smoothstep(vec2(0.),vec2(1.),fract(p));
	return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);
}
void fragment(){
	vec2 p=ground;
	float n=noise(p*.52)+.35*noise(p*2.4);
	vec3 col=mix(vec3(.075,.215,.23),vec3(.26,.49,.35),smoothstep(.15,1.35,n));
	col+=floor(n*4.)*.014;
	float bank=abs(p.x+.25*sin(p.y*1.7)+.15*sin(p.y*3.1));
	if(bank<3.15) {
		float flow=noise(p*vec2(2.,.8)+vec2(0.,TIME*.65));
		col=mix(vec3(.065,.34,.45),vec3(.19,.69,.64),smoothstep(.3,3.1,bank)+flow*.14);
		col+=vec3(.29,.30,.26)*step(.93,flow+smoothstep(2.65,3.14,bank)*.55);
	}
	float rim=min(42.-abs(p.x),28.-abs(p.y));
	ALBEDO=col*mix(.36,1.,smoothstep(-.5,3.,rim));
}
