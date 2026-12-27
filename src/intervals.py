"""Weather on the way from Miao Garden to the western field.

Azimuth is geographic, measured clockwise from north. Cloud projections
are independent of the camera and wind translates them in world space.
No image overlays or screen-space shadows.
"""
# az,alt, fog/km, forward scatter, ceiling, ambient, key, wet ground, cloudy sky
LIFT={
 'facade':(134.,29.,0.,.47,36.,.629,7.565,.143,.218),
 'lab':(134.,29.,0.,.47,36.,.633,7.483,.112,.184),
 'dome':(103.,26.,.938,.544,48.,.461,8.537,.222,.469),
 'bamboo':(139.,32.,.884,.578,26.,.672,8.398,.215,.331),
 'south':(142.,31.5,0.,.51,35.,.621,8.33,.171,.457),
 'derrick':(142.,31.5,0.,.51,35.,.586,9.025,.171,.475),
 'test':(142.,31.5,0.,.51,35.,.611,8.126,.145,.39),
 'shot':(144.,32.,0.,.51,35.,.663,7.498,.123,.263),
 'arc':(144.,32.,0.,.51,35.,.663,7.498,.123,.263),
 'swish':(144.,32.,0.,.51,35.,.663,7.498,.123,.263),
 'ore':(167.,39.,0.,.51,36.,.633,8.117,.095,.284),
 'pedal':(251.,24.,.365,.563,27.,.673,7.572,.054,.245),
 'poplar':(251.,24.,2.013,.567,38.,.563,9.282,.054,.397),
 'steps':(237.,26.,0.,.51,45.,.611,8.317,.032,.443),
 'library':(237.,26.,0.,.51,45.,.637,8.102,.032,.431),
 'annals':(239.,23.,0.,.55,45.,.62,8.12,.026,.46),
 'source':(239.,23.,.515,.55,32.,.659,8.768,.026,.354),
 'overview':(233.,25.,0.,.51,38.,.643,8.725,.036,.429),
 'coast':(236.,24.,0.,.57,48.,.531,9.762,.061,.647),
 'ginkgo':(206.,29.,1.154,.612,37.,.586,8.619,.121,.516),
 'nineteen':(199.,31.,0.,.599,37.,.592,8.01,.101,.463),
 'lane':(211.,30.,.854,.52,27.,.586,8.911,.092,.389),
 'life':(232.,24.,.971,.536,51.,.507,10.051,.073,.567),
 'summer':(228.,24.,.517,.532,31.,.651,7.096,.058,.366),
}
# Depth and ground offsets for a shadow-only cloud sheet.
# For the last two shots the western sun is the primary light.
GAPS={
 'dome':(.939,(151.,112.)), 'south':(.563,(156.,-96.)),
 'derrick':(.876,(131.,-126.)), 'test':(.729,(146.,-111.)),
 'overview':(.926,(-114.,66.)), 'coast':(.946,(62.,142.)),
 'life':(.961,(-246.,108.)), 'family':(.928,(-348.,-68.)),
 'vault':(.633,(-321.,-22.)), 'gates':(.818,(-74.,79.))
}
WIND={'sky':(38.,-21.),'dome':(53.,-17.),'derrick':(41.,-8.),
      'overview':(61.,-15.),'coast':(59.,-15.),'life':(38.,-11.),
      'family':(42.,-16.),'gates':(115.,-29.)}
# Near/far limit for atmospheric perspective, amount and RGB.
AIR={
 'dome':(72.,1662.,.378,(.503,.611,.924)),
 'south':(76.,2003.,.265,(.486,.61,.941)),
 'derrick':(91.,1917.,.323,(.504,.648,.95)),
 'test':(82.,1819.,.301,(.484,.589,.926)),
 'coast':(87.,1719.,.339,(.645,.657,.954)),
 'life':(79.,1836.,.356,(.673,.629,.904)),
 'family':(58.,1642.,.377,(.809,.517,.59)),
 'vault':(58.,1835.,.329,(.731,.454,.574)),
 'gates':(67.,1786.,.352,(.745,.453,.543)),
}
EXPOSURE={'facade':-.096,'lab':-.428,'dome':-.413,'bamboo':.811,'south':-.138,
 'derrick':-.125,'test':-.126,'annals':.133,'overview':.018,'coast':.105,
 'pedal':.307,'poplar':.275,'ginkgo':.396,'lane':.475,'life':.124,
 'family':.177,'vault':-.082}
def adjust(D):
    k=D['code']
    if k in AIR:_,_,D['strength'],D['tint']=AIR[k]
    if k in ('family','vault','stones','gates'):
        D['west_power']*=1.329
        D['gain']*=.934
        D['flame']=min(1.,D['flame']+(.326 if k=='family' else .163))
