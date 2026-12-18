shader_type spatial;
render_mode unshaded, cull_disabled;

// Non-PBR painted ramp for compatibility devices. UV.x is a team dye
// coordinate. UV.y selects cloth, burnished trim or luminous glass.
uniform vec3 shadow : source_color = vec3(.029,.157,.49);
uniform vec3 dye : source_color = vec3(.015,.64,1.);
uniform vec3 glint : source_color = vec3(.45,1.,1.);
varying vec3 paint;

void vertex() {
	vec3 n = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	vec3 v = normalize(INV_VIEW_MATRIX[2].xyz);
	vec3 l = normalize(vec3(-.54, .85, -.48));
	float key = dot(n,l);
	float rim = pow(1. - abs(dot(n,v)), 3.);
	float diffuse = .66 + .23*smoothstep(-.45,.15,key) + .16*smoothstep(.25,.75,key);
	float spec = max(0.,dot(normalize(v+l),n));
	float band = smoothstep(.84,.94,spec);
	vec3 base = COLOR.rgb;
	if (UV.x > .0) {
		base = mix(shadow, dye, min(1., UV.x*1.75));
		base = mix(base, glint, smoothstep(.58,1.,UV.x));
	}
	vec3 shade = mix(vec3(.87,.89,1.),vec3(1.,1.,.94),smoothstep(.0, .65,key));
	vec3 lit = base * diffuse * shade + vec3(.14,.22,.32)*rim;
	if(UV.y > 1.5) {
		lit = base + glint * (.02+.42*rim+.35*band+.055*sin(3.*TIME+VERTEX.y*3.));
	} else if(UV.y > .5) {
		lit += vec3(.33,.31,.25) * (band + .44*smoothstep(.56,.64,abs(n.x+.5*n.y)));
	}
	paint = lit;
}

void fragment() {
	ALBEDO = paint;
}
