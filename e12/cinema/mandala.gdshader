shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform float phase = 0.0;
uniform int style = 0;
uniform vec3 tint : source_color;
const vec3 pearl = vec3(1.0,0.97,0.88);
const vec3 gold = vec3(1.0,0.71,0.23);

float line(float d,float w,float aa){
	return 1.0-smoothstep(w,w+aa,abs(d));
}

void fragment(){
	vec2 p = (UV-0.5)*2.0;
	float r = length(p);
	float a = atan(p.y,p.x+0.00001);
	float aa = clamp(fwidth(r),0.003,0.04);
	float t = phase;
	float fade = smoothstep(0.0,0.12,t)*(1.0-smoothstep(0.70,1.0,t));
	float ring = line(r-0.70,0.006,aa)+line(r-0.54,0.004,aa);
	float light = exp(-r*r*3.5);
	float metal = 0.0;
	float white = 0.0;
	if(style==0){
		// A lotus opens in two ranks above the ripples.
		float roll = 0.32*sin(t*3.14);
		float petal = 0.46+0.23*cos(8.0*a+roll);
		float bud = 0.36-0.14*cos(8.0*a+roll);
		white = line(r-petal,0.012,aa)+line(r-bud,0.008,aa);
		light += (1.0-smoothstep(petal-0.02,petal,r))*0.48;
		metal = line(r-bud*0.91,0.007,aa);
		ring += line(r-0.26-0.69*t,0.011,aa)+line(r-0.68-0.25*t,0.004,aa);
	}else if(style==1){
		// A turning masquerade of foil diamonds and overlapping star points.
		float ray = abs(sin(a*6.0+t*2.4));
		float tile = abs(r-0.81)+0.15*ray;
		metal = line(tile-0.12,0.008,aa)+line(r-0.94,0.004,aa);
		white = line(r-0.69+ray*0.38,0.01,aa);
		float inner = 0.43-0.21*abs(sin(a*3.0-t*2.8));
		metal += line(r-inner,0.008,aa);
		light += (1.0-smoothstep(0.07,0.11,tile))*0.64;
	}else{
		float d = r-1.0+pow(1.0-t,3.0);
		light = exp(-abs(d)*9.0)+max(0.0,1.0-1.6*r);
		white = line(d,0.009,aa)+0.7*line(d+0.12,0.004,aa);
		ring = exp(-abs(d)*23.0);
		metal = line(d+0.042,0.006,aa)*step(0.0,sin(a*24.0-t*9.0));
		fade = 1.0-smoothstep(0.19,1.0,t);
	}
	ALBEDO = mix(mix(tint,pearl,clamp(white+0.4*ring,0.0,1.0)),gold,clamp(metal,0.0,1.0));
	ALPHA = clamp(0.47*light+ring+white+metal,0.0,1.0)*fade;
}
