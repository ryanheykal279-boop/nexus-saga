shader_type spatial;
render_mode unshaded,cull_disabled,depth_prepass_alpha;
uniform float pulse = 0.0;
uniform float hit = 0.0;
void fragment(){
	float rim=pow(1.0-abs(dot(normalize(NORMAL),VIEW)),2.2);
	float gleam=smoothstep(0.6,1.0,cos(VERTEX.y*4.0-pulse*4.0));
	vec3 c=mix(vec3(0.43,0.015,0.48),vec3(1.0,0.12,0.75),0.25+0.38*gleam+0.28*NORMAL.y);
	ALBEDO=mix(c,vec3(1.0,0.81,1.0),clamp(1.6*rim+hit,0.0,1.0));
	ALPHA=0.57+0.43*smoothstep(0.05,0.63,rim);
}
