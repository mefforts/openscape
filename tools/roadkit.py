"""Street furniture for the city, metres, Y up. Made by Astra (OpenAI) to a brief of ours; the kerbs were taken into city.py:kerbed."""
from math import atan, cos, degrees, pi, sin

from kit import B, run


STEEL = 'brushed'
PAINT = 'paint'
CAST = 'concrete'
INK = '202939'
IRON = '475366'
EDGE = 'acb9c3'
STONE = 'd3cfc3'
HONEY = 'ffad32'
FROST = '87efff'


def _hex(b, x, y, z, radius, tint):
    """Flat hex head for hardware viewed only from above. Wind toward +Y."""
    points = [(x + radius*cos(i*pi/3), y, z - radius*sin(i*pi/3)) for i in range(6)]
    b.poly(points, [tuple(range(6))], STEEL, tint, orient=False)


def _button(b, x, y, z):
    """Six-sided truncated tactile dome, open on the underside."""
    v = [(x + r*cos(i*pi/3), y + h, z + r*sin(i*pi/3))
         for r, h in ((.036, 0), (.024, .009)) for i in range(6)]
    faces = [(i, (i+1) % 6, (i+1) % 6 + 6, i+6) for i in range(6)]
    b.poly(v, faces + [tuple(range(6, 12))], PAINT, 'ffcf65')


def rk_drain():
    b = B(203)
    # Long axis follows the kerb. The black bed closes the holes over analytic terrain.
    b.box((0,-.008,0), (.92,.024,.48), STEEL, '111622')
    for s in (-1, 1):
        with b.at((0,0,s*.22), (0,90*s,0)):
            b.extr([(-.02,.004), (.02,.004), (.02,.014), (.014,.020), (-.02,.020)],
                   .92, STEEL, EDGE)
        b.box((s*.429,.012,0), (.062,.016,.4), STEEL, IRON)
        # Swept slots point into the spine. Keep each rib inside the frame.
        for i in range(9):
            x = (i-4)*.084
            b.prism([(x-.044,s*.018), (x-.008,s*.018), (x+.047,s*.2), (x+.011,s*.2)],
                    .004,.017, STEEL, '718093')
        with b.detail():
            for z in (-.14, .14):
                _hex(b, s*.429, .021, z, .019, EDGE)
            b.box((s*.35,.020,0), (.055,.004,.018), PAINT, HONEY)
    b.box((0,.011,0), (.796,.014,.036), STEEL, IRON)
    b.save('rk_drain', .16, 8)


def rk_manhole_a():
    # Round casting with a bright turned rim and two interrupted rings of tread.
    b = B(204)
    b.lathe([(.42,-.024), (.42,.005), (.407,.012)], STEEL, '85919d', 24, smooth=False)
    b.cyl((0,.012,0), (0,.014,0), .384, layer=STEEL, tint=INK, n=24)
    b.cyl((0,.014,0), (0,.017,0), .352, layer=STEEL, tint=IRON, n=24)
    b.cyl((0,.017,0), (0,.021,0), .105, .096, STEEL, EDGE, 8, smooth=False)
    for i in range(12):
        with b.at(r=(0,30*i,0)):
            if i % 6 == 0:
                b.box((0,.018,.286), (.114,.004,.039), STEEL, '121925')
            else:
                b.box((0,.019,.281), (.026,.004,.102), STEEL, '81909f')
            with b.detail():
                with b.at((0,.017,.169), (0,15,0)):
                    b.box((.043,.002,0), (.022,.004,.064), STEEL, '96a2aa')
    with b.detail():
        for x in (-.029, .029):
            b.box((x,.022,0), (.025,.003,.092), STEEL, INK)
        for s in (-1, 1):
            _hex(b, s*.365, .015, 0, .015, EDGE)
    b.save('rk_manhole_a', .21, 8)


def rk_manhole_b():
    # Clipped utility hatch with paired removable leaves and recessed pull slots.
    b = B(205)
    outline = [(-.41,-.29), (-.29,-.41), (.29,-.41), (.41,-.29),
               (.41,.29), (.29,.41), (-.29,.41), (-.41,.29)]
    b.prism(outline, -.024, .009, STEEL, EDGE)
    b.prism([(x*.94,z*.94) for x,z in outline], .009,.012, STEEL, INK)
    for angle in (0, 180):
        with b.at(r=(0,angle,0)):
            b.prism([(.01,-.365), (.268,-.365), (.365,-.268), (.365,.268),
                     (.268,.365), (.01,.365)], .012,.016, STEEL, '566373')
            b.box((.053,.017,.19), (.035,.003,.128), STEEL, INK)
            b.box((.053,.017,-.22), (.035,.003,.058), PAINT, HONEY)
            with b.detail():
                for i in range(-3, 4):
                    z = i*.082
                    b.prism([(.10,z-.044), (.31,z+.016), (.31,z+.035), (.10,z-.025)],
                            .016,.021, STEEL, '97a6ac')
                for z in (-.318, .318):
                    _hex(b, .196, .018, z, .022, INK)
    b.save('rk_manhole_b', .21, 8)


def rk_stud():
    b = B(206)
    # Low drive-over casting with protected lenses on BOTH traffic faces.
    with b.at(r=(0,90,0)):
        b.extr([(-.098,-.006), (.098,-.006), (.098,.007), (.053,.036),
                (-.053,.036), (-.098,.007)], .156, STEEL, '687788')
    for s in (-1, 1):
        with b.at((0,.022,s*.076), (s*degrees(atan(.029/.045)),0,0)):
            b.box((0,0,0), (.119,.006,.037), PAINT, 'fff1b2', emit=2.15)
    with b.detail():
        b.box((0,.037,0), (.085,.003,.026), PAINT, HONEY)
    b.save('rk_stud', .09, 8)


def rk_expansion():
    b = B(207)
    # Eight replaceable bays, two rails, interleaved steel fingers over a rubber seal.
    b.box((0,-.014,0), (16,.036,.326), STEEL, INK)
    for i in range(8):
        with b.at((-7+2*i,0,0)):
            for s in (-1, 1):
                with b.at((0,0,s*.111), (0,90*s,0)):
                    b.extr([(-.052,.004), (.052,.004), (.052,.018), (.043,.024),
                            (-.043,.024), (-.052,.018)], 1.994, STEEL, '94a1b1')
                with b.detail():
                    for x in (-.82, -.28, .28, .82):
                        _hex(b, x, .025, s*.111, .027, INK)
            for j in range(6):
                x = (j-2.5)/3
                s = (-1)**j
                b.prism([(x-.149,s*.059), (x+.149,s*.059), (x+.12,-s*.033),
                         (x-.12,-s*.033)], .004,.018, STEEL, '798896')
    b.save('rk_expansion', .19, 8)


def rk_bollard():
    b = B(208)
    # Octagonal cast foot, waisted shaft, light ring tucked below a broad hood.
    b.lathe([(.184,-.025), (.184,.042), (.166,.062), (.137,.0625), (.121,.14)],
            STEEL, IRON, 8, smooth=False)
    b.lathe([(.118,.132), (.097,.25), (.097,.55), (.127,.73)],
            PAINT, '264159', 8, smooth=False)
    b.lathe([(.119,.68), (.132,.714), (.132,.756)], PAINT, HONEY, 8, smooth=False)
    b.cyl((0,.756,0), (0,.776,0), .128, .11, STEEL, INK, 8, False)
    b.cyl((0,.776,0), (0,.904,0), .106, .113, PAINT, FROST, 8, False, emit=1.85)
    b.lathe([(.144,.904), (.144,.942), (.118,.969)], STEEL, '3c5065', 8, smooth=False)
    b.cyl((0,.970,0), (0,.974,0), .094, layer=PAINT, tint=HONEY, n=8)
    for angle in (0, 90, 180, 270):
        with b.at(r=(0,angle,0)):
            b.box((0,.84,.114), (.027,.128,.022), STEEL, INK)
            with b.detail():
                _hex(b, .107,.063,.107, .014, EDGE)
                b.box((0,.411,.098), (.028,.219,.007), STEEL, INK)
                b.box((0,.494,.103), (.014,.044,.004), PAINT, FROST, emit=.7)
    b.colbox((0,.48,0), (.25,.96,.25))
    with b.far():
        b.cyl((0,0,0), (0,.77,0), .146, .116, PAINT, '294258', 6)
        b.cyl((0,.77,0), (0,.905,0), .11, layer=PAINT, tint=FROST, n=6, emit=1.65)
        b.cyl((0,.905,0), (0,.97,0), .14, .108, STEEL, IRON, 6)
    b.save('rk_bollard', .52, 12)


def rk_island():
    b = B(209)
    # A drive-over apron between two high noses. Crossing runs across X.
    b.box((0,-.01,0), (1.72,.06,3.32), CAST, 'bebbb3')
    b.colbox((0,-.01,0), (1.72,.06,3.32))
    nose = [(-.86,-.67), (.86,-.67), (.86,.11), (.73,.40),
            (.43,.61), (.19,.67), (-.19,.67), (-.43,.61), (-.73,.40), (-.86,.11)]
    for angle in (0, 180):
        with b.at(r=(0,angle,0)):
            b.box((.594,.022,0), (.372,.008,2.98), PAINT, 'e99324')
            with b.detail():
                for i in range(-6, 7):
                    for x in (.512, .676):
                        _button(b, x, .026, i*.229)
            with b.at((0,0,2.33)):
                b.prism(nose, -.04,.144, CAST, STONE)
                b.prism([(x*.987,z*.979) for x,z in nose], .144,.168, PAINT, HONEY)
                b.prism([(x*.934,z*.914) for x,z in nose], .168,.186, STEEL, IRON)
                # Flared socket and clipped shield. Keep light visible at grazing angles.
                b.box((0,.223,0), (.71,.074,.45), STEEL, INK, taper=.83)
                b.extr([(-.30,.26), (.30,.26), (.255,.798), (.188,.865),
                        (-.188,.865), (-.255,.798)], .25, PAINT, '284057')
                b.box((0,.737,0), (.536,.054,.266), PAINT, FROST, emit=1.65)
                for height in (.326, .49):
                    for s in (-1, 1):
                        with b.at((0,0,.134)):
                            b.extr([(0,height), (s*.218,height+.102),
                                    (s*.218,height+.186), (0,height+.084)],
                                   .018, PAINT, HONEY, emit=.27)
                b.colbox((0,.073,-.067), (1.58,.226,1.20))
                b.colbox((0,.523,0), (.56,.674,.28))
    with b.far():
        b.box((0,-.01,0), (1.72,.06,3.32), CAST, STONE)
        for s in (-1, 1):
            b.box((0,.081,s*2.33), (1.60,.202,1.34), CAST, STONE)
            b.box((0,.525,s*2.33), (.56,.68,.26), PAINT, '284057')
            b.box((0,.737,s*2.33), (.57,.062,.27), PAINT, FROST, emit=1.55)
    b.save('rk_island', .58, 12)


if __name__=='__main__':
    run([rk_drain, rk_manhole_a, rk_manhole_b,
         rk_stud, rk_expansion, rk_bollard, rk_island])
