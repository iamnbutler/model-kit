from build import part

def repair():
    return [part('sewing-needle',.0032,0,.0105,9,state='threaded'),
            part('shell-button',.0254,0,-.0058,-12),
            part('sewing-thimble',.0065,0,-.0101,15),
            part('black-silk',-.0151,0,-.0201,-44)]
def make(add):
    add('button-repair','Replacing a button','Objects',
     'button sewing needle thread silk spool spare thimble mending repair brass needlework hemming',
     'A threaded sharp, a two-hole button, a thimble and a little maple reel of black silk. Four pieces ready to lift away.',
     repair(),(23,42))
