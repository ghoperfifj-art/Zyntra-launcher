// Ores in their own colours, as bright in a dark cave as in the sun: the picture near by, the plain colour from afar,
// and a bright rim on every block. Lava is a thin net that hides nothing.
fn colour_of(id: u32) -> vec3<f32> {
    switch id {
        case 1u: { return vec3<f32>(0.46, 0.49, 0.57); } // coal
        case 2u: { return vec3<f32>(0.95, 0.75, 0.60); } // iron
        case 3u: { return vec3<f32>(0.95, 0.49, 0.31); } // copper
        case 4u: { return vec3<f32>(1.00, 0.84, 0.18); } // gold
        case 5u: { return vec3<f32>(1.00, 0.17, 0.13); } // redstone
        case 6u: { return vec3<f32>(0.24, 0.40, 1.00); } // lapis
        case 7u: { return vec3<f32>(0.33, 0.98, 0.95); } // diamond
        case 8u: { return vec3<f32>(0.18, 0.95, 0.36); } // emerald
        case 9u: { return vec3<f32>(0.97, 0.94, 0.88); } // quartz
        case 10u: { return vec3<f32>(0.80, 0.46, 0.38); } // debris
        case 11u: { return vec3<f32>(0.86, 0.10, 0.66); } // adamant
        case 12u: { return vec3<f32>(1.00, 0.66, 0.10); } // amber
        case 13u: { return vec3<f32>(0.74, 0.46, 1.00); } // astral
        case 14u: { return vec3<f32>(0.12, 0.60, 1.00); } // cobalt
        case 15u: { return vec3<f32>(0.45, 1.00, 0.80); } // mythril
        case 16u: { return vec3<f32>(0.98, 0.08, 0.40); } // ruby
        case 17u: { return vec3<f32>(0.40, 0.30, 1.00); } // sapphire
        case 18u: { return vec3<f32>(0.80, 0.86, 0.95); } // silver
        case 19u: { return vec3<f32>(0.62, 0.73, 0.80); } // titanium
        default: { return vec3<f32>(1.0, 1.0, 1.0); }
    }
}

fn material(input: MaterialInput) -> Surface {
    let p = input.position + frame.camera_position;
    let n = abs(input.normal);
    let dist = length(input.position);
    if (input.material == 40u) {
        if (fract((p.x + p.y + p.z) * 0.5) > 0.10 + dist * 0.0012) {
            discard;
        }
        return Surface(vec4<f32>(0.80, 0.29, 0.05, 1.0));
    }
    var at = p.xy;
    if (n.y > 0.5) {
        at = p.xz;
    } else if (n.x > 0.5) {
        at = p.zy;
    }
    let e = abs(fract(at) - 0.5);
    let rim = 0.045 + dist * 0.0012;
    let edge = smoothstep(0.5 - rim * 1.5, 0.5 - rim, max(e.x, e.y));
    let own = colour_of(input.material);
    let far = smoothstep(10.0, 44.0, dist);
    let picture = mix(own * 0.30, input.albedo.rgb, input.albedo.a);
    let face = mix(picture, own, 0.22 + 0.50 * far);
    let shade = (0.74 + 0.26 * n.y + 0.10 * n.x) * mix(1.0, 0.62, smoothstep(40.0, 200.0, dist));
    return Surface(vec4<f32>(mix(face, own * 1.1 + 0.06, edge * 0.9) * shade, 1.0));
}
