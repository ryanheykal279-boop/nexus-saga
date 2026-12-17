shader_type canvas_item;
render_mode unshaded;

uniform vec3 left_tint : source_color = vec3(0.054,0.25,0.34);
uniform vec3 right_tint : source_color = vec3(0.25,0.10,0.37);

void fragment(){
	vec2 p = UV * 2.0 - 1.0;
	vec3 ink = vec3(0.024,0.04,0.105);
	vec3 tint = mix(left_tint,right_tint,smoothstep(-0.68,0.68,p.x));
	float haze = 1.0 - smoothstep(0.12,1.3,length(p * vec2(0.83,0.91)));
	float light = 0.035 * cos(30.0*p.x + p.y * 12.0) + 0.025 * cos(53.0*p.x + p.y * 22.0);
	vec3 sky = mix(ink,tint, haze * (0.9 + light));
	float radius = length(p * vec2(1.78,1.0));
	float rim = smoothstep(0.988,1.0,cos(radius*19.0));
	sky += (0.02 * rim + 0.028 * pow(max(0.0,cos((abs(p.x)+0.24*p.y)*21.0)),14.0))*haze;
	COLOR = vec4(sky,1.0);
}
