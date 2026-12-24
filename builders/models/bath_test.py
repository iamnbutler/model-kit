from bathfold import *
from bathprint import cloth_mesh
def loose(lev=0):
    a,f,bad=lay(lev)
    assert not any(len(x) for x in bad)
    checkarea(a,f,True)
    return cloth_mesh(a,f,lev)

def make(add):
    add('bath-drape','Bath sheet over a rolled arm','Textiles','terry cotton towel blue bath flowers chaise daybed cloth pooled drape beach',
        'An indigo bath sheet with a pale double hem and a print of five-petalled sprigs. The entire rectangular cut falls over the near arm of the linen chaise. Both pieces share the floor origin.',
        loose,(31,22),base=('near','Over an arm'),states=[
            ('room','Room','Reduced creases fitted to the same arm.',lambda:loose(1)),
            ('distant','Distant','Just the long folds in a small blue silhouette.',lambda:loose(2))],
        summary='Cloth settled off line on the actual frame and cushions. Single material with a repeating normal map for the loop pile.')
