// Include after common.gdshaderinc. Road pixels only, before view-space conversion.
// Inputs are the unpainted dry layer, the terrain normal and additive light.
void street_surface(vec2 wp, float x, float y, float inter, float dist, float fw,
        inout vec3 albedo, inout float roughness, inout vec3 normal_ws, inout vec3 emission) {
    vec2 du = dFdx(wp);
    vec2 dv = dFdy(wp);
    vec2 footprint = abs(du) + abs(dv);
    float pixel = max(max(footprint.x, footprint.y), .0005);
    // Clamp the derivative spikes at +/-50 m and at the axis switch.
    float fx = clamp(fw - .01, .0015, max(pixel, .0015));
    float fy = clamp(fwidth(y), .0015, max(pixel, .0015));
    float ax = abs(x);
    float ay = abs(y);
    float street = (1.0 - inter) * smoothstep(8.0, 9.35 + fy, ay);
    float fine = max(min(footprint.x, footprint.y), pixel * .30); // grain is judged by the shorter side of the pixel: the texture filter looks after the longer
    float close_mix = (1.0 - smoothstep(34.0, 60.0, dist)) *
                      (1.0 - smoothstep(.07, .38, pixel));

    // Keep the two catchment scales in world space, even through intersections.
    mat2 rot = mat2(vec2(.8, .6), vec2(-.6, .8));
    vec4 basin = textureGrad(noise_tex, wp * .0247, du * .0247, dv * .0247);
    vec4 stain = textureGrad(noise_tex, rot * wp * .113 + .31, rot * du * .113, rot * dv * .113);
    float broad = basin.r - .5;
    float mid = stain.r - .5;
    float chips = 0.0;
    float grit = 0.0;
    float stone = 0.0;
    vec2 grain_n = vec2(0.0);
    vec2 ripple = vec2(0.0);
    if (dist < 60.0) {
        vec4 flake = textureGrad(noise_tex, wp * .57, du * .57, dv * .57);
        chips = (flake.r - .5) * close_mix;
        // BA is a packed wave normal. Keep moving water off the dry aggregate.
        if (raining > 0.0 && pixel < .09) {
            vec4 wave = textureGrad(noise_tex, wp * .72 + TIME * vec2(.073, -.104),
                                    du * .72, dv * .72);
            ripple = (wave.ba - .5) * raining * close_mix *
                     (1.0 - smoothstep(.012, .09, pixel));
        }
        if (dist < 32.0 && fine < .028) {
            // The 512 px asphalt slice at 0.91 m gives ~14 mm stones.
            vec3 uv = vec3(wp * 1.1, 19.0);
            vec4 chip_a = textureGrad(atlas_alb, uv, du * 1.1, dv * 1.1);
            vec4 chip_n = textureGrad(atlas_nra, uv, du * 1.1, dv * 1.1);
            float detail = (1.0 - smoothstep(12.0, 32.0, dist)) *
                           (1.0 - smoothstep(.006, .028, fine));
            grit = (chip_a.a - .5) * detail;
            stone = clamp((chip_a.g - .061) * 10.0 + (chip_a.a - .5) * .85,
                          -.62, .82) * detail;
            grain_n = (chip_n.rg * 2.0 - 1.0) * vec2(.32, -.32) * detail;
        }
    }

    // A pair of compressed ruts per four metre lane, with a softer rubber halo.
    float lane = mod(x, 4.0) - 2.0;
    float drift = (.39 * broad + .115 * mid) * (1.0 - smoothstep(.15, .65, fx));
    float wheel_d = abs(abs(lane - drift) - .82);
    float wheel = (1.0 - smoothstep(.065, .27 + fx, wheel_d)) * street;
    float rubber = (1.0 - smoothstep(.12, .58 + fx, wheel_d)) * street;
    float resolve = 1.0 - smoothstep(.18, .95, fx);
    wheel *= resolve;
    rubber *= resolve;
    vec3 base = mix(vec3(.067, .076, .098), clamp(albedo, vec3(.028), vec3(.14)), .29);
    base *= 1.0 + .49 * broad + .30 * mid + .19 * chips;
    base *= 1.0 - .15 * rubber - .105 * wheel;
    float dry = clamp(.72 + .12 * (roughness - .7) + .15 * mid - .12 * rubber - .15 * wheel, .32, .84);

    // The outer 54 cm is a poured channel with the same two metre pitch as the kerb.
    float channel = smoothstep(7.46 - .5 * fx, 7.46 + .5 * fx, ax) * street;
    float lip = abs(ax - 7.46);
    float cut = abs(mod(y + 1.0, 2.0) - 1.0);
    float joint = max(clamp(.5 + (.013 - lip) / fx, 0.0, min(1.0, .026 / fx)) * street,
                      clamp(.5 + (.008 - cut) / fy, 0.0, min(1.0, .016 / fy)) * channel);
    float trough = (1.0 - smoothstep(.09, .39 + fx, abs(ax - 7.78))) * street * resolve;
    base = mix(base, vec3(.137, .145, .16) * (1.0 + .49 * mid + .24 * chips), channel);
    base *= 1.0 - .28 * trough - .18 * channel * smoothstep(7.84, 8.0 + fx, ax);
    dry = mix(dry, .66, channel);

    // Bank down into the channel, with a narrow turned edge on the saw line.
    float bank = sign(ax - 7.78) * .042 * trough * channel;
    float groove = sign(ax - 7.46) * .096 * street *
                   (1.0 - smoothstep(.003, .022 + fx, lip));
    vec2 bevel = vec2(-sign(x) * (bank + groove) * (1.0 - smoothstep(.012, .09, fx)), 0.0);
    float inlay = 0.0;
    // Match the axis choice in terrain. At the shared square street is zero.
    bool swapped = abs(mod(wp.x - 1180.0 + 50.0, 100.0) - 50.0) >= 8.0 || inter > .5;
    float seal = 0.0;
    float seam = 0.0;
    if (dist < 60.0) {
        // Unwrap the station so neither repairs nor sealant break at mid-block.
        vec2 road_p = swapped ? wp.yx : wp;
        float row = floor((road_p.x - lane) * .25);
        float station = road_p.y + 9.0 * h12(vec2(row, 13.0));
        vec2 id = vec2(row, floor(station / 9.0));
        vec2 seed = h22(id);
        vec2 shift = h22(id + 52.4) - .5;
        vec2 p = vec2(lane, mod(station, 9.0) - 4.5);
        float zone = street * close_mix * (1.0 - channel);

        // Saw-cut rectangle, one clipped corner, dark perimeter and exposed inside edge.
        vec2 r = p - shift * vec2(1.32, 3.75);
        vec2 extent = vec2(.42 + seed.y * .71, .64 + (shift.x + .5) * 1.55);
        vec2 edge = abs(r) - extent;
        float corner = (r.x + r.y - extent.x - extent.y + .21) * .7071;
        float box_d = max(max(edge.x, edge.y), corner) + chips * .034;
        vec2 out_dir = edge.x > edge.y ? vec2(sign(r.x), 0.0) : vec2(0.0, sign(r.y));
        if (corner > max(edge.x, edge.y)) { out_dir = vec2(.7071); }
        float pw = max(.004, dot(abs(out_dir), vec2(fx, fy)));
        float repair = zone * step(.735, seed.x);
        inlay = clamp(.5 - box_d / pw, 0.0, 1.0) * repair;
        seam = clamp(.5 + (.021 - abs(box_d)) / pw, 0.0, min(1.0, .042 / pw)) * repair;
        float rim = clamp(.5 + (.011 - abs(box_d + .038)) / pw, 0.0, min(1.0, .022 / pw)) * repair;
        base = mix(base, base * vec3(.58, .61, .66) * (.93 + .25 * seed.y), inlay);
        base += vec3(.043, .039, .031) * rim;
        dry = mix(dry, .57 - .085 * wheel, inlay);
        bevel -= out_dir * sign(box_d) * (.10 * seam);

        // A wandering hot-pour ribbon with a finer fork. Fade both ends inside
        // the cell so the next lane can have a different repair history.
        vec2 c = p - shift * vec2(.86, 1.92);
        float bend = abs(c.y + .62) * .31 - abs(c.y - .42) * .44;
        float jag = .14 * abs(fract(c.y * 1.34 + seed.y) - .5) *
                    (1.0 - smoothstep(.04, .32, fy)) + .35 * mid + .16 * chips;
        float line = c.x - (bend + jag) * sign(shift.x);
        float branch = line - c.y * sign(shift.x) * .78;
        float cw = fx + .72 * fy;
        float ribbon = clamp(.5 + (.027 + chips * .035 - abs(line)) / cw, 0.0, min(1.0, .054 / cw));
        float fork = clamp(.5 + (.014 - abs(branch)) / (cw + fy), 0.0, min(1.0, .028 / (cw + fy)));
        fork *= smoothstep(-.02 - fy, .02 + fy, c.y) * (1.0 - smoothstep(.48, .96, c.y));
        float ends = 1.0 - smoothstep(1.15 + seed.y, 2.05 + seed.y, abs(c.y));
        seal = max(ribbon, fork) * ends * zone * step(seed.x, .29) *
               (1.0 - smoothstep(1.50, 1.93, abs(lane)));
        bevel.x += sign(line) * seal * .053;
    }
    float tar = max(seam, seal);
    base = mix(base, vec3(.021, .024, .033), tar);
    base *= 1.0 - .66 * joint;
    dry = mix(dry, .32, tar);
    float tooth = (1.0 - .52 * wheel) * (1.0 - .82 * tar) * (1.0 - .58 * channel);
    base *= 1.0 + stone * tooth;

    // Paint in metres. Integrate thin strokes over the pixel, then converge
    // repeated bars to their duty cycle when several fall in one footprint.
    float nick = .038 * chips + .016 * grit;
    vec3 sx = vec3(ax - .22, ax - 4.0, mod(x, 1.30) - .65);
    vec3 half_w = vec3(.085, .09, .32) + nick;
    vec3 strips = clamp(.5 + (half_w - abs(sx)) / fx, vec3(0.0), min(vec3(1.0), 2.0 * half_w / fx));
    strips.z = mix(strips.z, .4923, smoothstep(.42, 1.3, fx));
    float phase = mod(ay - 13.5, 6.0) - 3.0;
    float dash = mix(clamp(.5 + (1.65 - abs(phase)) / fy, 0.0, 1.0), .55, smoothstep(1.6, 5.5, fy));
    float run = smoothstep(13.6 - .5 * fy, 13.6 + .5 * fy, ay);
    float zebra = clamp(.5 + (1.65 - abs(ay - 11.15)) / fy, 0.0, min(1.0, 3.3 / fy));
    float stop = clamp(.5 + (.20 + nick - abs(ay - 13.8)) / fy, 0.0, min(1.0, .4 / fy));
    stop *= clamp(.5 - x * sign(y) / fx, 0.0, 1.0);
    float margin = clamp(.5 + (7.40 - ax) / fx, 0.0, 1.0);
    float center = strips.x * run;
    float white = max(strips.y * dash * run, max(stop, strips.z * zebra) * margin);
    float wear = .55 * mid + .86 * chips + .52 * grit - .09 * wheel;
    float intact = smoothstep(-.30 - pixel, -.13 + pixel, wear);
    float paint = max(center, white) * street * (.23 + .77 * intact);
    vec3 enamel = mix(vec3(.47, .465, .43), vec3(.58, .37, .13), center); // measured against the sun here: brighter than this and the lines glow at noon
    enamel *= .92 + .21 * chips + .18 * stone - .21 * wheel;
    base = mix(base, enamel, paint);
    dry = mix(dry, .47 + .09 * chips, paint);

    // A small outward roll on the raised edges of the thermoplastic.
    vec3 sides = vec3(sign(sx.x) * sign(x), sign(sx.y) * sign(x), sign(sx.z));
    vec3 rolls = 1.0 - smoothstep(vec3(.001), vec3(.011 + .5 * fx), abs(abs(sx) - half_w));
    float roll_x = dot(sides * rolls, vec3(run, run * dash, zebra * margin));
    roll_x += sign(x) * max(strips.z * zebra, stop) *
              (1.0 - smoothstep(.001, .011 + .5 * fx, abs(ax - 7.40)));
    float roll_y = sign(ay - 11.15) * strips.z * margin *
                    (1.0 - smoothstep(.001, .011 + .5 * fy, abs(abs(ay - 11.15) - 1.65)));
    roll_y += sign(ay - 13.8) * clamp(.5 - x * sign(y) / fx, 0.0, 1.0) * margin *
              (1.0 - smoothstep(.001, .011 + .5 * fy, abs(abs(ay - 13.8) - .20)));
    roll_y += sign(phase) * run * strips.y *
              (1.0 - smoothstep(.001, .011 + .5 * fy, abs(abs(phase) - 1.65)));
    bevel = bevel * (1.0 - paint) + vec2(roll_x, sign(y) * roll_y) *
            (.145 * street * intact) * (1.0 - smoothstep(vec2(.005), vec2(.045), vec2(fx, fy)));

    // Shallow depressions fill first. A stain survives in the deepest parts
    // between showers, but only current wetness can create standing water.
    float wet = clamp(max(wetness, .66 * night), 0.0, 1.0); // the streets are washed at dusk, so that the signs have something to stand in
    float low = broad * .85 + mid * .54 + chips * .15 + .074 * rubber +
                .059 * wheel + .19 * trough + .048 * inlay + .08 * seam - .048 * paint + .07 * inter;
    float blur = min(pixel * .18, .15) + .03;
    float damp = smoothstep(.128 - blur, .259 + blur, low);
    float pool = smoothstep(.0, .47, wet) *
                 smoothstep(.312 - .27 * wet - blur, .39 - .27 * wet + blur, low);
    float film = max(.82 * damp, wet * clamp(.88 + low * .88, .55, 1.0));
    float gloss = clamp(.255 - .115 * wheel - .071 * paint - .06 * tar - .046 * trough, .105, .28);
    roughness = mix(mix(dry, gloss, film), .052 + .026 * raining, pool);
    albedo = base * (1.0 - (.42 - .19 * paint) * film) * (1.0 - .21 * pool);
    vec2 slopes = (swapped ? bevel.yx : bevel) + grain_n * tooth * (1.0 - .74 * paint);
    slopes *= 1.0 - .70 * film;
    slopes = mix(slopes, (stain.ba - .5) * .021 + ripple * .105, pool);
    normal_ws = normalize(normal_ws + vec3(slopes.x, 0.0, slopes.y));
    emission += enamel * (.011 * night * paint * (1.0 - pool));
}

// How wet a street is at a point: x = a film that gives everything a sheen, y = standing water. The road's colour and its mirror both follow this.
vec2 street_wet(vec2 wp, float x, float y, float inter, float wet, float pixel) {
    float broad = texture(noise_tex, wp * .0247).r - .5;
    float mid = texture(noise_tex, mat2(vec2(.8, .6), vec2(-.6, .8)) * wp * .113 + .31).r - .5;
    float street = (1.0 - inter) * smoothstep(8.0, 9.35, abs(y));
    float lane = mod(x, 4.0) - 2.0;
    float wheel_d = abs(abs(lane - .39 * broad - .115 * mid) - .82);
    float low = broad * .85 + mid * .54 + (.13 * (1.0 - smoothstep(.10, .45, wheel_d)) + .19 * (1.0 - smoothstep(.09, .39, abs(abs(x) - 7.78)))) * street + .07 * inter;
    float blur = min(pixel * .18, .15) + .03;
    return vec2(max(.82 * smoothstep(.128 - blur, .259 + blur, low), wet * clamp(.88 + low * .88, .55, 1.0)),
                smoothstep(.0, .47, wet) * smoothstep(.312 - .27 * wet - blur, .39 - .27 * wet + blur, low));
}
