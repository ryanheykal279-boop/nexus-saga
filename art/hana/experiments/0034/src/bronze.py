"""003.4 metal inks, authored on the rest pose in Hana's centimetre coordinates.

The engraved marks stay on the metal while the narrow reflection follows the eye.
Use with the lab Graph and dot(N, light) socket. No external images or drivers.
"""

BRONZE = ('Pauldron • burnished bronze', 'Burnished tiger bronze')
GILT = ('Brooch • antique brass', 'Trim • warm gilt', 'Gilded brass',
        'Glove • stamped bronze', 'Boot • eyelets', 'Aged metal · tool ring')
IRON = ('Armor • blued iron', 'Mask • tempered charcoal', 'Mask • jaw return',
        'Mask • visor housing', 'Mask • soft seals', 'Mask • honed edge')


def apply(g,m,key):
    name=m.name
    if name not in BRONZE+GILT+IRON and not name.startswith(('Mask • copper rim','Visor •')):
        return False

    def add(a,b):
        return g.op('ADD',a,b)

    def mul(a,b):
        return g.op('MULTIPLY',a,b)

    def gap(a,b):
        return g.op('ABSOLUTE',g.op('SUBTRACT',a,b))

    def fade(d,r,w):
        return g.op('SUBTRACT',1,g.step(d,r,w))

    def dot(a,b):
        return g.vector('DOT_PRODUCT',a,b)

    def pigment(scale,detail,label):
        brush=g.node('TexNoise',label)
        g.feed(brush.inputs['Vector'],g.vector('MULTIPLY',p,scale))
        brush.inputs['Scale'].default_value=1.
        brush.inputs['Detail'].default_value=detail
        brush.inputs['Roughness'].default_value=.42
        return brush.outputs[0]

    p=g.geom['Position']
    x,y,z=g.split(p)
    view=g.geom['Incoming']
    n=g.geom['Normal']
    if name.startswith('Visor •') or name=='Mask • copper rim':
        # Centre catch and a second hot filament sit inside the recessed slit.
        hot=fade(gap(x,0.),.61,.59)
        flare=fade(gap(x,-3.1),.46,.4)
        dim=fade(gap(x,0.),5.2,1.45)
        spark=mul(add(hot,flare),dim)
        if name=='Visor • luminous core':
            g.end(g.mix(g.mix('FFAA36','FFF5BD',spark),add(2.4,mul(spark,6.1)),1.,'MULTIPLY'))
        elif name=='Visor • amber':
            g.end(g.mix(g.mix('DC4B11','FF8B15',dim),add(.93,mul(spark,1.65)),1.,'MULTIPLY'))
        elif name=='Mask • copper rim':
            g.end(g.mix('54262A','DF651E',add(mul(dim,.43),mul(spark,.44))))
        else:
            g.end(g.mix('291823','AF471F',mul(dim,.63)))
        return True

    if name in IRON:
        shadow,mid,light={
            'Armor • blued iron':('18131F','302436','50404A'),
            'Mask • soft seals':('0E0A18','1B1421','251A27'),
            'Mask • visor housing':('14101D','221A26','342532'),
            'Mask • honed edge':('483141','876464','CEA487'),
            'Mask • jaw return':('17111F','2B1F2A','392D39'),
            'Mask • tempered charcoal':('241C2B','44333E','60515A')
        }[name]
        paint=g.mix(shadow,mid,g.step(key,.05,.045))
        paint=g.mix(paint,light,g.step(key,.62,.018))
        if name.startswith('Mask'):
            # Feather the reflected amber into charcoal above and below the V.
            slit=add(154.03,mul(.469,gap(x,0.)))
            bloom=mul(fade(gap(z,slit),.67,1.49),fade(gap(x,0.),4.7,2.0))
            paint=g.mix(paint,'DD5B28',mul(bloom,.26),'ADD','Reflected amber')
            if name=='Mask • tempered charcoal':
                ridgeline=mul(fade(gap(x,0.),.056,.024),g.step(z,147.9,1.6))
                paint=g.mix(paint,'BF9683',mul(ridgeline,.56))
                paint=g.mix(paint,mul(pigment((.59,.37,.23),2,'Forged grain'),2.),.26,'MULTIPLY')
        g.end(paint)
        return True

    # The two side bends of the ring and the ends of each lamella receive
    # narrow bands of light, separated by a low-contrast umber horizon.
    large=name in BRONZE
    gold=name in GILT and name!='Aged metal · tool ring'
    palette=(('37212B','76493A','B57A50','E5B879','FFF0BC') if gold else
             ('301E2A','65404C','9A8583','CAB2A1','F9E5D0') if not large else
             ('381D2A','764036','97513A','D7885C','FFE0A6'))
    shadow,mid,light,gleam,white=palette
    cast=pigment((.34,.46,.39),1.5,'Hammered patches')
    chip=pigment((1.35,1.23,1.46),1.8,'Small nicks')
    field=add(key,mul(g.op('SUBTRACT',cast,.5),.23))
    paint=g.mix(shadow,mid,g.step(field,.02,.08))
    paint=g.mix(paint,light,g.step(field,.48,.048))
    paint=g.mix(paint,gleam,mul(g.step(field,.91,.04),.32))
    # Compressed skyline on the convex surface. Reflect the eye ray about
    # the normal so the band travels when inspected in three-quarter view.
    reflected=g.vector('REFLECT',view,n)
    sky=dot(reflected,(.19,.04,-.98))
    horizon=fade(gap(sky,.15),.105,.043)
    paint=g.mix(paint,shadow,mul(horizon,.52),label='Umber horizon')
    lit=g.step(field,.13,.16)
    if large:
        # Oblique break in the warm strip. Position also breaks the
        # uniformity on the flatter ribbed bands below the pauldron.
        if name.startswith('Pauldron'):
            axis=add(add(x,mul(add(z,-136.),.45)),19.4)
        else:
            axis=add(add(x,mul(add(z,-112.),-.34)),5.65)
        bend=add(axis,add(mul(g.op('SUBTRACT',cast,.5),2.),mul(sky,1.34)))
        broad=mul(fade(gap(bend,0.),2.12,.79),lit)
        narrow=mul(fade(gap(bend,-.55),.52,.22),broad)
        paint=g.mix(paint,gleam,mul(broad,.72),label='Copper wash')
        paint=g.mix(paint,white,mul(narrow,.69),label='Tapered catch')
        # Long, broken chisel marks, shorter dark pits. Quantize instead of
        # adding unbounded noise to the entire surface.
        rake=g.node('CombineXYZ')
        for port,vec in zip(rake.inputs,[(.32,.18,.15),(.09,.51,.15),(-2.2,1.1,5.7)]):
            g.feed(port,dot(p,vec))
        etch=g.node('TexNoise','Brushed metal')
        g.feed(etch.inputs['Vector'],rake.outputs[0])
        etch.inputs['Scale'].default_value=1.
        etch.inputs['Detail'].default_value=1.
        scratch=mul(g.step(etch.outputs[0],.69,.037),lit)
        paint=g.mix(paint,white,mul(scratch,.26))
        paint=g.mix(paint,shadow,mul(g.step(chip,.717,.03),.50))
        paint=g.mix(paint,shadow,mul(fade(cast,.332,.039),.17))
        paint=g.mix(paint,mul(cast,2.),.23,'MULTIPLY')
    else:
        paint=g.mix(paint,gleam,mul(lit,fade(gap(sky,.49),.24,.065)))
        paint=g.mix(paint,shadow,mul(g.step(chip,.71,.04),.26))
    # Tight, key-facing specular accent. Use the true sun direction to
    # prevent a permanent white patch on the plate's shadow side.
    hv=g.vector('ADD',view,g.sun['Direction'])
    h=g.node('VectorMath')
    h.operation='NORMALIZE'
    g.feed(h.inputs[0],hv)
    flash=dot(n,h.outputs[0])
    if name.startswith('Pauldron'):
        # Fragment the reflected skyline using the hammered surface. Keep
        # the broad light copper-coloured rather than a white plastic spot.
        facet=add(flash,mul(g.op('SUBTRACT',cast,.5),.097))
        paint=g.mix(paint,gleam,mul(g.step(facet,.963,.009),.48))
        paint=g.mix(paint,white,mul(g.step(facet,.996,.003),.74))
        # The UV returns on the rolled lips. Two broken blade-thin glints.
        uv=g.node('UVMap')
        uv.uv_map='Weave'
        along,across,_=g.split(uv.outputs[0])
        lip=fade(gap(across,.073),.018,.012)
        shear=fade(gap(across,.935),.011,.009)
        cut=mul(g.step(chip,.51,.075),g.step(field,.31,.18))
        paint=g.mix(paint,white,mul(add(lip,shear),cut))
    else:
        paint=g.mix(paint,white,g.step(flash,.984 if large else .949,.009))
    edge=fade(dot(n,view),.26,.08)
    paint=g.mix(paint,gleam,mul(edge,mul(lit,.59)))
    g.end(paint)
    return True
