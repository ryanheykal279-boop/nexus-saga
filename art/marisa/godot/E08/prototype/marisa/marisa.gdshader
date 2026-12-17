shader_type spatial;
render_mode unshaded, cull_disabled;

// D04 inputs are linear sRGB. The Compatibility framebuffer expects display RGB.
uniform int family;
uniform bool echo_image = false;
uniform vec3 Base;
uniform vec3 Shadow;
uniform vec3 Light;
uniform vec3 Blush;
uniform vec3 Depth;
uniform vec3 Bounce;
uniform vec3 Glint;
uniform vec3 Deep;
uniform vec3 Halo;
uniform vec3 Limb;
uniform vec3 Tint;
uniform float Gloss;
uniform float Sheen;
uniform float Edge;
uniform float Horizon;
varying vec3 wn;
void vertex() {
    wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

vec3 tones(float d, vec3 edges) {
    vec3 a = mix(Shadow, Base, smoothstep(edges.x-edges.z, edges.x+edges.z, d));
    return mix(a, Light, smoothstep(edges.y-edges.z, edges.y+edges.z, d));
}
float spot(vec2 p,vec2 c,vec2 r) {
    return 1.0-smoothstep(0.05,1.0,length((p-c)/r));
}
void fragment() {
    vec3 n=normalize(wn);
    vec3 v=normalize(mat3(INV_VIEW_MATRIX)*VIEW);
    vec3 key=normalize(vec3(-0.42,0.71,0.68));
    float d=max(dot(n,key),0.54*dot(n,normalize(vec3(0.35,0.42,-0.83))));
    float shine=dot(n,normalize(v+key));
    float rim=1.0-clamp(abs(dot(n,v)),0.0,1.0);
    vec2 p=vec2(abs(UV2.x),UV2.y);
    vec3 col=Base;
    if (family==3) {
        col=tones(d,vec3(0.09,0.77,0.115));
        float cheek=spot(p,vec2(0.056,1.445),vec2(0.039,0.021));
        float nose=spot(p,vec2(0.0,1.441),vec2(0.012));
        col=mix(col,Blush,0.28*cheek+0.12*nose);
        col=mix(col,vec3(0.45,0.11,0.14),0.58*spot(p,vec2(0.0,1.441),vec2(0.004,0.0028)));
        col=mix(col,vec3(1.0,0.42,0.46),0.35*spot(p,vec2(0.002,1.4145),vec2(0.023,0.006)));
        col=mix(col,Shadow,0.16*smoothstep(1.459,1.493,p.y));
    } else if (family==4) {
        float u=UV.x*6.28318;
        float h=1.0-UV.y;
        float wave=sin(7.0*u+2.4*h);
        col=tones(d+0.01*wave,vec3(0.17,0.84,0.075));
        col=mix(col,Depth,0.27*(1.0-smoothstep(-0.12,0.60,d)));
        float band=abs(h-0.54-0.093*sin(u)-0.01*wave);
        float sheen=(1.0-smoothstep(0.018,0.062,band))*(0.69+0.28*wave);
        col=mix(col,vec3(1.0,0.94,1.0),sheen*Gloss*smoothstep(-0.18,0.57,d));
        col=mix(col,Light,smoothstep(0.60,0.92,rim)*0.57);
        col=mix(col,Depth,0.45*smoothstep(0.88,1.0,rim));
    } else if (family==5) {
        col=tones(d,vec3(0.096,0.691,0.065));
        col=mix(col,Light,0.16*smoothstep(-0.25,1.0,d));
        col=mix(col,Bounce,Sheen*smoothstep(0.86,1.0,shine));
        col=mix(col,Bounce,0.15*smoothstep(0.70,0.97,rim));
        col*=1.0-0.41*smoothstep(0.68,1.0,rim);
    } else if (family==6) {
        float h=reflect(-v,n).y*0.5+Horizon;
        vec3 env=mix(Shadow,vec3(0.96,0.34,0.07),smoothstep(0.0,0.20,h));
        env=mix(env,vec3(0.23,0.045,0.02),smoothstep(0.23,0.42,h));
        env=mix(env,Light,smoothstep(0.46,0.57,h));
        env=mix(env,Base,smoothstep(0.64,0.93,h)*0.6);
        col=mix(tones(d,vec3(0.03,0.57,0.08)),env,0.70);
        col=mix(col,Glint,max(smoothstep(0.97,0.994,shine),0.64*smoothstep(0.53,0.90,rim)));
    } else if (family==7) {
        vec2 iris=(p-vec2(0.044,1.4737))*vec2(65.0,61.0);
        float rad=length(iris);
        col=mix(Base,Deep,smoothstep(-0.25,0.35,iris.y));
        col=mix(col,Limb,smoothstep(0.215,0.89,iris.y));
        col=mix(col,Halo,1.0-smoothstep(-0.96,0.04,iris.y));
        col=mix(col,Halo,0.24*(1.0-smoothstep(0.02,0.12,abs(rad-0.53))));
        col=mix(col,Deep,smoothstep(0.82,1.12,rad));
    } else if (family==8) {
        col=mix(Base,Shadow,smoothstep(1.472,1.491,p.y+(0.05-p.x)*0.12));
    } else {
        col=mix(Base,Tint,Edge*(1.0-smoothstep(-0.28,0.72,d)));
    }
    if (echo_image) {
        col = mix(vec3(0.12,0.008,0.38),vec3(0.95,0.36,1.0),dot(col,vec3(0.33))+0.6*rim);
        col += vec3(0.2,0.07,0.26)*step(0.88,fract(UV2.y*46.0));
    }
    vec3 srgb=mix(12.92*col,1.055*pow(max(col,vec3(0.0)),vec3(1.0/2.4))-0.055,step(vec3(0.0031308),col));
    ALBEDO=OUTPUT_IS_SRGB ? srgb : col;
}
