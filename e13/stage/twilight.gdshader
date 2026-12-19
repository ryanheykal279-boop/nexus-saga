shader_type canvas_item;
render_mode unshaded, blend_disabled;

uniform sampler2D mist : repeat_enable, filter_linear_mipmap;
uniform vec2 span = vec2(1280.0, 720.0);
uniform float breeze = 0.0;

void fragment() {
	// Two scales of the same tile, sheared along the prevailing wind.
	vec2 p = (UV - 0.5) * span / 720.0;
	vec2 wind = vec2(breeze, 0.);
	vec2 q = vec2(p.x, p.y*1.55 + 0.36*p.x);
	float vapor = texture(mist, q*0.83 - wind*0.36).r;
	float grain = texture(mist, q*vec2(2.3, 4.1) - wind).r;
	float height = p.y + 0.33;
	vec3 sky = mix(vec3(.016,.037,.112), vec3(.091,.27,.49), smoothstep(-.31,.43,height));
	float cloud = smoothstep(.31,.72, vapor*.67 + grain*.33);
	float arc = abs(p.y + .15 + p.x*.21 - vapor*.12);
	sky += vec3(.17,.49,.57) * (cloud+.09) * exp(-arc*8.);
	sky += vec3(.37,.19,.43) * cloud * smoothstep(.05, .68,p.x);
	sky = mix(sky, vec3(.66,.86,.96) + vec3(.38,-.16,-.11)*smoothstep(-.2,.66,p.x),
		smoothstep(.27,.55,height+.065*cloud));
	sky *= 1.0 - .65*smoothstep(.53,1.43,abs(p.x));
	COLOR = vec4(sky,1.);
}
