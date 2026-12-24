"""Eight fixed ties on four training wires, in the same frame as the tree."""
from pearline import layout
from cordpins import ROWS

TITLE='trained-on-four-wires'
def make(add):
    add(TITLE,'Trained on four wires','Garden',
        'pear espalier garden training ties four wires fruit orchard tree leafless winter trained wall',
        'A winter pear with each arm supported by one russet loop. The back of the planting bed is 208 mm behind the origin at ground level. Face the arms towards +Z.',
        layout()+ROWS,(21.,13.),summary='All eight ties use the same small mesh. They pass around the timber of the tree and a wire on each tier.')
