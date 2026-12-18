shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never;
varying float pulse;

void vertex(){
	vec3 o = MODEL_MATRIX[3].xyz;
	float t = TIME*(0.52+0.22*cos(o.x))+o.z*3.4;
	pulse = max(0.0,sin(t*1.65));
	VERTEX += vec3(sin(t)*0.36,cos(t*0.67+o.x)*0.53,cos(t)*0.49);
}

void fragment(){
	float d = length(UV-0.5)*2.0;
	ALBEDO = COLOR.rgb;
	ALPHA = pulse*(0.27*pow(max(0.0,1.-d),2.0)+.83*(1.0-smoothstep(0.,0.18,d)));
}
