shader_type spatial;
render_mode unshaded,cull_disabled;
uniform float strength = 1.0;
void fragment(){
	ALBEDO=mix(vec3(0.21,0.04,0.46),COLOR.rgb,strength);
}
