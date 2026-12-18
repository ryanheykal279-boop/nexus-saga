shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
varying vec2 ink;
varying float haze;

// UV.x is flexibility. Rock, stem roots and wood are fixed.
void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (UV.x > 0.0) {
		float wind = 0.6 * sin(TIME*1.65+p.x*0.8+p.z*0.46) + 0.4*sin(3.0*TIME+p.z*1.2);
		VERTEX.xz += UV.x*vec2(wind, wind*0.46);
	}
	ink = p.xz+vec2(-0.34,0.69)*p.y;
	vec2 boundary = abs(p.xz)-vec2(46.0,31.0);
	haze = smoothstep(1.3,16.0,max(boundary.x,boundary.y));
}

void fragment() {
	float broad = texture(grain,ink*0.125).r;
	float fleck = texture(grain,ink*vec2(.51,.81)+broad*.13).r;
	float value = .80 + .48*broad + .3*(fleck-.5);
	vec3 col = COLOR.rgb*value;
	col *= mix(vec3(.59,.74,.86),vec3(1.09,1.05,.99),smoothstep(.26,.72,broad+.13*fleck));
	col += smoothstep(.69,.84,fleck)*max(.0,COLOR.g-.18)*vec3(.34,.32,.22);
	ALBEDO = mix(col,vec3(.21,.48,.57),0.87*haze);
}
