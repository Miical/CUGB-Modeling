"""Bind each continuous performance to its editorial range."""
from itinerary import takes
import ascent
import hoops
def build():
    m={t.code:t for t in takes}
    assert m['swish'].end-m['shot'].start==79
    hoops.build(m['shot'].start,m['swish'].end)
    assert m['cliff'].end-m['reach'].start==143
    ascent.build(m['reach'].start,m['cliff'].end)
