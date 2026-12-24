"""Tie up orders and set out the next batch. All objects remain editable."""
from layout import *
def packing():
    return [part('window-bench'),*placed('three-bloomers',-.431,.828,-.017,-6),
            part('tied-parcel',.165,.828,.117,-11),
            part('bun-bag',.536,.828,.121,6.4),
            part('bun-bag',.638,.828,-.134,14,state='open'),
            part('rim-plate',.151,.828,-.157,2),
            part('rosette-bun',.151,.837,-.157,-47),
            part('bread-crumbs',.421,.828,-.137,47)]
def outlet():
    return [part('bread-hatch'),*placed('twelve-slices',-.409,.893,.212,-7,state='distant'),
        part('bun-bag',.046,.893,.172,7.44),
        part('bun-bag',.314,.893,.214,-14),
        part('bun-bag',.587,.893,.143,1.4,state='open')]
def make(add):
    add('packing-bench','Bakery packing bench','Furniture','bakery work preparation kitchen packing bread loaf orders buns bags parcel',
        'The morning orders, a tray of fresh loaves and a bun set aside. Lift the tray from either end.',
        packing(),(-28,31))
    add('pastry-window','Pastries to take away','Architecture','bakery cake slice market stand counter stall serving hatch takeaway food',
        'Light display pastries at the side hatch and three striped paper bags. The folded and open bags work as separate props.',
        outlet(),(29,18))
