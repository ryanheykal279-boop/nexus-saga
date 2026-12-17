shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;

uniform sampler2D palette : source_color, filter_nearest, repeat_disable;
uniform sampler2D face : filter_linear, repeat_disable;
uniform sampler2D cloth : filter_linear, repeat_disable;
uniform float combat = 0.0;
uniform vec3 key_dir = vec3(-0.43,0.62,0.68);
varying vec3 local_pos;
varying vec3 local_n;
void vertex(){
    local_n = NORMAL;
    local_pos = VERTEX;
}
void fragment(){
    // The Compatibility renderer works in sRGB. The data atlases stay linear.
    vec3 pigment = texture(palette,UV).rgb;
    int group_id = int(floor(UV.x*16.0));
    vec3 n = normalize(local_n) * (FRONT_FACING ? 1.0 : -1.0);
    vec3 sun = normalize(key_dir);
    float light = dot(n,sun);
    float facing = abs(dot(normalize(NORMAL),VIEW));
    float line = 1.0-smoothstep(.07,.22,facing);
    float lit = smoothstep(.08,.13,light);
    float shine = smoothstep(.69,.74,light);
    vec3 rgb = pigment*(vec3(.55,.50,.64)+.38*lit+.23*shine);
    if (group_id == 1) {
        vec2 uv = clamp(UV2,vec2(.003),vec2(.997));
        vec2 dir_uv = vec2(sun.x>0.0?1.0-uv.x:uv.x,uv.y);
        vec3 sdf = texture(face,dir_uv*vec2(1.,.5)).rgb;
        float yaw = degrees(atan(abs(sun.x),sun.z));
        float dist = mix(mix(sdf.x,sdf.y,clamp((yaw-32.)/32.,0.,1.)),sdf.z,clamp((yaw-64.)/28.,0.,1.));
        dist -= .24*clamp(1.-yaw/32.,0.,1.);
        vec3 strokes = texture(face,vec2(uv.x,.5+.5*uv.y)).rgb;
        float front = smoothstep(.008,.05,local_pos.z);
        float band = max(smoothstep(.465,.477,dist),1.-smoothstep(-.47,-.38,light));
        rgb = mix(pigment,vec3(.68,.39,.315),band);
        rgb = mix(rgb,vec3(.49,.235,.24),smoothstep(.54,.59,dist)*.83);
        rgb = mix(rgb,vec3(.68,.285,.225),front*(.73*strokes.r+.38*strokes.g));
        rgb = mix(rgb,vec3(.924,.413,.35),.14*front*strokes.b);
    } else if (group_id == 2) {
        float wave = local_pos.y+.018*sin(28.*local_pos.x+local_pos.z*7.);
        float streak = 1.-smoothstep(.004,.014,abs(wave-1.634));
        float bristles = smoothstep(-.4,.35,sin(268.*local_pos.x+51.*local_pos.y));
        rgb += vec3(.23,.16,.24)*streak*lit*(.52+.48*bristles);
    } else if (group_id == 3 || group_id == 10) {
        rgb = pigment;
        line = 0.;
    } else if (group_id == 4) {
        rgb = mix(pigment,vec3(1.,.91,.58),.5*(1.-smoothstep(0.,.014,abs(local_pos.x))));
        line = 0.;
    } else if (group_id == 5) {
        float flute = dot(reflect(-VIEW,normalize(NORMAL)),vec3(.23,.93,.22));
        float strip = abs(flute-.52+.08*sin(98.*local_pos.x));
        rgb = mix(rgb,vec3(1.,.75,.48),lit*(1.-smoothstep(.045,.14,strip))*.78);
        // Compress the reflection to a broken diagonal and an umber horizon.
        float hammer = sin(121.*local_pos.y+48.*local_pos.x)*sin(87.*local_pos.x-16.*local_pos.z);
        float axis = local_pos.x + .45*(local_pos.y-1.36)+.194+.008*hammer;
        if (local_pos.y < 1.21) axis=local_pos.x-.34*(local_pos.y-1.12)+.056+.006*hammer;
        float sheen = 1.-smoothstep(.009,.025,abs(axis));
        rgb *= vec3(.85,.78,.79)+hammer*.043;
        rgb = mix(rgb,vec3(.99,.74,.46),lit*sheen*.78);
        rgb += vec3(.21,.13,.065)*shine*line;
    } else if (group_id == 6) {
        float slit = abs(local_pos.y-1.54-.47*abs(local_pos.x));
        rgb += vec3(.29,.104,.019)*(1.-smoothstep(.002,.019,slit));
    } else if (group_id == 7) {
        vec2 coord=clamp(UV2,.003,.997);
        vec3 dye=texture(cloth,vec2(.5*(coord.x+combat),coord.y)).rgb;
        rgb*=1.-.34*dye.x-.27*dye.z;
        rgb+=dye.y*vec3(.17,.13,.12);
    } else if (group_id == 8) {
        rgb=mix(vec3(.61,.33,.25),pigment,smoothstep(-.08,.05,light));
        float jaw = 1.443 + abs(local_pos.x)*.42;
        rgb = mix(rgb,vec3(.51,.262,.24),smoothstep(jaw-.003,jaw+.003,local_pos.y));
    } else if (group_id == 9) {
        rgb+=vec3(.045,.021,.045)*shine;
    }
    ALBEDO = mix(rgb,rgb*vec3(.46,.34,.53),line*.88);
}
