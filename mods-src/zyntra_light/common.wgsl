// What every stage shares: the time of day, the air between here and the horizon, and the colours' finish.
override warmth: f32 = 0.7;
override saturation: f32 = 1.18;

fn daylight() -> f32 {
    return smoothstep(-0.10, 0.16, frame.sun_direction.y);
}

// 1 while the sun touches the horizon, 0 by full day and by night.
fn sunset() -> f32 {
    let y = frame.sun_direction.y;
    return (1.0 - smoothstep(0.06, 0.42, y)) * smoothstep(-0.24, 0.0, y);
}

// The colour of the air towards d, from what vanilla has there: gold, rose and violet round a low sun, and its halo.
fn air(d: vec3<f32>, base: vec3<f32>) -> vec3<f32> {
    let clear = 1.0 - frame.rain * 0.9;
    let day = daylight();
    let low = sunset();
    let h = 1.0 - clamp(d.y, 0.0, 1.0);
    let h2 = h * h;
    var c = base + vec3<f32>(0.014, 0.026, 0.056) * ((0.6 + 0.8 * h2) * (1.0 - day) * clear * (1.0 - frame.blindness) * (1.0 - frame.darkness));
    if (low > 0.0) {
        let side = 0.5 + 0.5 * d.x * sign(frame.sun_direction.x);
        let glow = low * clear * warmth * (0.12 + 0.88 * side * side);
        let h4 = h2 * h2;
        let h8 = h4 * h4;
        c = mix(c, vec3<f32>(0.52, 0.34, 0.66), glow * h4 * 0.5);
        c = mix(c, vec3<f32>(0.98, 0.44, 0.38), glow * h8 * 0.6);
        c = mix(c, vec3<f32>(1.0, 0.74, 0.38), glow * h8 * h8 * 0.8);
    }
    let s = max(dot(d, frame.sun_direction), 0.0);
    let s4 = s * s * s * s;
    let s16 = s4 * s4 * s4 * s4;
    return c + vec3<f32>(1.0, 0.80, 0.52) * (s16 * (0.13 + 0.20 * s16 * s16 * s16) * max(day * 0.75, low) * clear);
}

// Pale colours gain most, and a gentle curve gives them depth; dark places keep all the light they have.
fn finish(c: vec3<f32>) -> vec3<f32> {
    let high = max(c.r, max(c.g, c.b));
    let low = min(c.r, min(c.g, c.b));
    let grey = dot(c, vec3<f32>(0.2126, 0.7152, 0.0722));
    let v = clamp(mix(vec3<f32>(grey), c, 1.0 + (saturation - 1.0) * (1.4 - (high - low)) * smoothstep(0.03, 0.30, grey)), vec3<f32>(0.0), vec3<f32>(1.0));
    return mix(v, v * v * (3.0 - 2.0 * v), 0.26 * smoothstep(0.10, 0.45, grey));
}
