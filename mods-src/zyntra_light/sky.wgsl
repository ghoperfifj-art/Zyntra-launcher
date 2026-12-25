// Deeper overhead by day, gold and rose at sunset, a pale river of stars across the night.
fn sky(input: SkyInput) -> vec4<f32> {
    let d = input.direction;
    let up = clamp(d.y, 0.0, 1.0);
    let clear = 1.0 - frame.rain * 0.9;
    let day = daylight();
    let night = (1.0 - day) * clear;
    var base = input.color.rgb;
    base = mix(base, base * vec3<f32>(0.58, 0.76, 1.0), smoothstep(0.03, 0.75, up) * day * clear * 0.75);
    let river = dot(d, vec3<f32>(0.37, 0.48, 0.795));
    let high = smoothstep(0.02, 0.45, up);
    base += (vec3<f32>(0.020, 0.036, 0.098) + vec3<f32>(0.120, 0.112, 0.190) * exp(-river * river * 14.0)) * high * night;
    var c = air(d, base);
    let m = max(dot(d, frame.moon_direction), 0.0);
    let m8 = m * m * m * m * m * m * m * m;
    let m64 = m8 * m8 * m8 * m8 * m8 * m8 * m8 * m8;
    c += vec3<f32>(0.42, 0.55, 0.90) * (m8 * 0.06 + m64 * 0.16) * night;
    return vec4<f32>(c, input.color.a);
}
