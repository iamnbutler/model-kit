"""An open, thrown teapot with a matching lift-off cover.

The pot's low-poly foot, lid register, hollow spout, grip and top
vent stay in every working version. No opaque cap crosses the mouth.
At dresser and street distance the attached lid becomes one piece.
"""
from branchglaze import BODY,COVER,material,RIM
from build import part
import railbird

STATES=['near','room','small']
def teapot():return material(0,False)
def bonnet():return material(0,True)
def layout(l):
    s=STATES[l] if l else None
    return [part(BODY[3:],state=s),part(COVER[3:],.0,RIM*.001,.0,state=s)]
def make(add):
    add(BODY[3:],'Flowering bough teapot','Kitchen',
        'teapot tea pot china pearlware cobalt gold branch flower ceramic porcelain handle open spout hollow',
        'A bird among flowering boughs. Open from the well to the end of the spout. Origin under the foot. Spout towards −X. Set the matching lid 99.2 mm up the axis.',
        teapot,(-19.,22.),
        summary='An oval outlet drawn from a round belly. The grip joins at the shoulder and base. Dresser and Street include the lid.',
        states=[
            ('room','Room','A slimmer mesh and a smaller glaze map. The full bore remains open.',lambda:material(1,False)),
            ('small','Small','Twelve sides, with an open register and a working spout.',lambda:material(2,False)),
            ('dresser','Dresser','Includes the lid. Closed silhouette with a blue shadow in the tip.',lambda:railbird.model(False)),
            ('street','Street','Includes the lid. One small colour sheet for a far table.',lambda:railbird.model(True))])
    add(COVER[3:],'Flowering bough lid','Kitchen',
        'lid cover dome vent knob finial teapot tea pot china cobalt gold ceramic porcelain',
        'A loose domed lid. Origin at the bearing surface. The flange drops 7.4 mm below the pivot. Fit to the Flowering bough teapot at 99.2 mm.',
        bonnet,(27.,27.),
        summary='A drilled finial above a band of trailing blossom. The hollow underside locates inside the opening.',
        states=[
            ('room','Room','Fewer rings around the thumb grip and sleeve.',lambda:material(1,True)),
            ('small','Small','A short dome, twelve sides and an open air channel.',lambda:material(2,True))])
    intro='Two pieces of pearlware. The lid sits neatly on the rim. Spout towards −X. Lift the lid at least 8 mm before sliding it to one side.'
    add('under-the-bough','Under the bough','Kitchen',
        'teapot tea pot lid porcelain pearlware blue cobalt china floral gold table',
        intro,layout(0),(-21.,21.),
        summary='A complete teapot with an open vent and a continuous passage through the spout. Both parts remain individually selectable.',
        states=[
            ('near','Close view',intro),
            ('room','Room','A lighter pair with the same lid height and open spout.',layout(1)),
            ('small','Small','Twelve-sided pot and lid for a distant table.',layout(2))])
