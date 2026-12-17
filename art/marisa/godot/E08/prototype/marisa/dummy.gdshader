shader_type spatial;
render_mode unshaded;
uniform vec3 tint : source_color;
void fragment() {
	float light = dot(NORMAL,normalize(vec3(-0.41,0.62,0.68)));
	float edge = pow(1.0-clamp(dot(VIEW,NORMAL),0.0,1.0),2.0);
	vec3 shade = mix(tint*vec3(0.52,0.38,0.67),tint,smoothstep(0.15,0.32,light));
	ALBEDO = shade + vec3(0.2,0.14,0.10)*smoothstep(0.81,0.98,light)+edge*0.16;
}
