from build import part
BED=['','-room','-far']
def parts(level=0):
    state=[None,'room','distant'][level]
    return [part('caned-chaise',state=state),part('ticking-pad',state=state)]
def make(add):
    add('padded-chaise', 'Daybed in ticking', 'Furniture',
        'chaise longue lounger daybed wicker recliner bent wood veranda cushion striped cotton bedroom seat low-poly',
        'A fitted cushion seated on the six-legged cane frame. Both pieces share the same floor pivot.',
        parts(0), (38, 22),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'A fitted cushion seated on the six-legged cane frame. Both pieces share the same floor pivot.'),
            ('room', 'Room', 'A lighter frame and seat with the open work and curled arms.', parts(1)),
            ('distant', 'Distant', 'Turned feet and the back rails baked at small scale, padded with a plain cushion.', parts(2)),
        ])
