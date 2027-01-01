#version 120
// Только тени: картинка Майнкрафта не меняется, затененные места становятся темнее.
uniform sampler2D colortex0;
uniform sampler2D depthtex0;
uniform sampler2D shadowtex0;
uniform mat4 gbufferProjectionInverse;
uniform mat4 gbufferModelViewInverse;
uniform mat4 shadowModelView;
uniform mat4 shadowProjection;
uniform vec3 shadowLightPosition;
const int shadowMapResolution = 2048;
const float shadowDistance = 96.0;
const float sunPathRotation = -30.0;
varying vec2 uv;

void main() {
    vec4 color = texture2D(colortex0, uv);
    float depth = texture2D(depthtex0, uv).r;
    if (depth < 1.0) {
        vec4 view = gbufferProjectionInverse * vec4(vec3(uv, depth) * 2.0 - 1.0, 1.0);
        view /= view.w;
        vec4 pos = gbufferModelViewInverse * view;
        pos.xyz += normalize(mat3(gbufferModelViewInverse) * shadowLightPosition) * 0.15;
        vec4 clip = shadowProjection * (shadowModelView * pos);
        vec3 s = clip.xyz / clip.w * 0.5 + 0.5;
        if (s.x > 0.0 && s.x < 1.0 && s.y > 0.0 && s.y < 1.0 && s.z < 1.0) {
            float shade = 0.0;
            for (int x = -1; x <= 1; x++) {
                for (int y = -1; y <= 1; y++) {
                    float d = texture2D(shadowtex0, s.xy + vec2(x, y) / 2048.0).r;
                    shade += step(d, s.z - 0.0006);
                }
            }
            float fade = clamp((88.0 - length(view.xyz)) / 16.0, 0.0, 1.0);
            color.rgb *= 1.0 - 0.38 * (shade / 9.0) * fade;
        }
    }
    gl_FragData[0] = color;
}
