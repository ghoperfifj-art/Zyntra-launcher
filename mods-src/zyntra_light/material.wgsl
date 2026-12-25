// Light with a colour: a warm sun, a cool shade, golden fire; water that mirrors the sky; and the air in front of far things.
override water: bool = true;
override haze: f32 = 0.45;
override shadows: bool = false;

fn ripples(p: vec2<f32>, t: f32) -> vec2<f32> {
    var g = vec2<f32>(0.80, 0.60) * cos(dot(p, vec2<f32>(0.80, 0.60)) * 1.3 + t * 1.1) * 0.050;
    g += vec2<f32>(-0.50, 0.86) * cos(dot(p, vec2<f32>(-0.50, 0.86)) * 2.3 + t * 1.7) * 0.042;
    g += vec2<f32>(0.20, -0.98) * cos(dot(p, vec2<f32>(0.20, -0.98)) * 4.1 - t * 2.3) * 0.034;
    g += vec2<f32>(-0.96, -0.28) * cos(dot(p, vec2<f32>(-0.96, -0.28)) * 7.3 + t * 3.1) * 0.022;
    return g;
}

// How much of the sun (by night, the moon) reaches the point: the shadow map's answer, or open sky without one.
fn reached(input: MaterialInput, dist: f32) -> f32 {
    let open = smoothstep(0.78, 0.98, input.light.y);
    if (!shadows || frame.has_shadow == 0u) {
        return open;
    }
    let p = shadow_position(input.position + input.normal * (0.05 + frame.shadow_center_texel * 1.6 + dist * 0.003));
    let o = 0.75 / frame.shadow_resolution;
    var s = textureSampleCompareLevel(shadow_map, shadow_sampler, p.xy + vec2<f32>(-o, -o * 0.4), p.z);
    s += textureSampleCompareLevel(shadow_map, shadow_sampler, p.xy + vec2<f32>(o * 0.4, -o), p.z);
    s += textureSampleCompareLevel(shadow_map, shadow_sampler, p.xy + vec2<f32>(o, o * 0.4), p.z);
    s += textureSampleCompareLevel(shadow_map, shadow_sampler, p.xy + vec2<f32>(-o * 0.4, o), p.z);
    return mix(s * 0.25 * smoothstep(0.2, 0.7, input.light.y), open, smoothstep(0.75, 0.97, dist / max(frame.shadow_distance, 1.0)));
}

fn material(input: MaterialInput) -> Surface {
    let dist = max(length(input.position), 0.001);
    let look = input.position / dist;
    let here = frame.dimension == 0;
    let clear = 1.0 - frame.rain * 0.85;
    let day = daylight();
    let low = sunset();
    let fire = input.light.x;
    let open = input.light.y;
    let lamp = select(frame.moon_direction, frame.sun_direction, frame.sun_direction.y > -0.02);

    // the colour of the light
    var light = input.lightmap;
    if (here) {
        let sun = reached(input, dist) * clear * (0.30 + 0.70 * max(dot(input.normal, lamp), 0.0));
        let shade = mix(vec3<f32>(1.08, 1.13, 1.24), vec3<f32>(0.84, 0.93, 1.08), day) * select(1.0, 0.74, shadows);
        let lit = mix(vec3<f32>(1.38, 1.44, 1.54), mix(vec3<f32>(1.19, 1.12, 1.01), vec3<f32>(1.38, 0.99, 0.66), low * warmth), day);
        light *= mix(vec3<f32>(1.0), mix(shade, lit, sun), open * (1.0 - 0.55 * fire));
    }
    light *= 1.0 + vec3<f32>(0.16, -0.01, -0.24) * (warmth * fire * fire * (1.0 - open * day));

    var c = input.albedo.rgb * input.tint.rgb * light;
    var alpha = input.albedo.a * input.tint.a;
    if (input.fluid == 1u && water) {
        c = input.tint.rgb * (0.34 + 0.45 * input.albedo.rgb) * light;
        alpha = input.albedo.a * 0.86;
        if (input.face == 1u) {
            let g = ripples(input.position.xz + frame.camera_position.xz, frame.time) / (1.0 + dist * 0.035);
            let n = normalize(vec3<f32>(-g.x, 1.0, -g.y));
            let k = 1.0 - clamp(dot(n, -look), 0.0, 1.0);
            let sky = smoothstep(0.2, 0.95, open);
            let mirror = (0.03 + 0.92 * k * k * k * k * k) * sky;
            var r = reflect(look, n);
            r.y = abs(r.y);
            var above = mix(frame.fog_color, frame.sky_color, sqrt(r.y));
            var spark = 0.0;
            if (here) {
                above = air(r, above);
                let s = max(dot(r, lamp), 0.0);
                let s8 = s * s * s * s * s * s * s * s;
                let s64 = s8 * s8 * s8 * s8 * s8 * s8 * s8 * s8;
                spark = s64 * s64 * s64 * (0.25 + 0.75 * day) * clear * sky;
            }
            c = mix(c, above, mirror) + vec3<f32>(0.90, 0.81, 0.65) * spark;
            alpha = clamp(mix(alpha, 0.98, mirror) + spark, 0.0, 1.0);
        }
    } else {
        c *= 1.0 + input.emission * 0.22;
        if (here) {
            // grass and leaves against the sun let it through
            let through = max(dot(look, frame.sun_direction), 0.0);
            let green = clamp((input.tint.g - input.tint.b) * 3.0, 0.0, 1.0);
            c += c * vec3<f32>(0.55, 0.50, 0.10) * (through * through * through * through * green * open * day * clear);
            if (frame.wetness > 0.01) {
                let wet = frame.wetness * smoothstep(0.9, 1.0, open) * f32(input.normal.y > 0.5 && frame.precipitation == 1u);
                let k = 1.0 + min(look.y, 0.0);
                c = mix(c * (1.0 - 0.24 * wet), frame.fog_color, wet * (0.04 + 0.42 * k * k * k * k));
            }
            if (frame.in_water > 0.01) {
                // light that the waves gather on the bottom
                let q = (input.position + frame.camera_position).xz + input.position.y * 0.3;
                let a = sin(q.x * 1.7 + frame.time * 0.9 + sin(q.y * 1.3)) * sin(q.y * 1.9 - frame.time * 0.8 + sin(q.x * 1.1));
                let b = 1.0 - abs(a);
                c *= 1.0 + b * b * b * b * 0.55 * frame.in_water * open * day * max(input.normal.y, 0.25);
            }
        }
    }
    c = finish(c);

    // the air: vanilla's two fogs (the edge of the drawn world; water, lava, the Nether, a boss), and a thin haze
    let edge = clamp(frame.render_distance / 10.0, 4.0, 64.0);
    var fog = select(clamp((dist - frame.render_distance) / edge + 1.0, 0.0, 1.0), 0.0, frame.fog_start > 1.0e8);
    if (frame.dimension == -1 || frame.eye_in != 0u || frame.fog_end < frame.render_distance - 0.5) {
        fog = max(fog, clamp((dist - frame.fog_start) / max(frame.fog_end - frame.fog_start, 0.001), 0.0, 1.0));
    }
    let clean = here && frame.eye_in == 0u;
    if (clean && dist > 20.0) {
        fog = max(fog, (1.0 - exp((20.0 - dist) * 0.0045)) * haze * (0.55 + 0.45 * low + 0.45 * frame.rain) * smoothstep(0.1, 0.8, max(open, frame.eye_light_smooth.y)));
    }
    if (fog > 0.003) {
        var tone = frame.fog_color;
        if (clean) {
            tone = air(vec3<f32>(look.x, max(look.y, 0.0), look.z), tone);
        }
        c = mix(c, tone, fog);
    }
    return Surface(vec4<f32>(c, alpha));
}
