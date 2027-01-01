#version 120
uniform sampler2D texture;
varying vec2 uv;
void main() {
    vec4 c = texture2D(texture, uv);
    if (c.a < 0.1) discard;
    gl_FragData[0] = c;
}
