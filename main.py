from json import*
from textwrap import*
from glob import*
import re
F,=glob("/input/*")
n,M,h,m=load(open(F,"rb")).values()
W=re.compile(r"\w+").findall
K=lambda z:{w.lower()for w in z if w[2:]}
N=lambda z:[w for w in z if w!="I"and w[0].isupper()]
v="yay . . safe vent hype . hug nap game . alone".split()[ord(M[0])*len(M)%13]
R=" ".join([n,v,*sorted({y for t in h if t>"u"and K(W(m))&K(x:=W(t)[1:])for y in N(x)})])
while W(R.lower())in[W(t.lower())[1:]for t in h]:R+=" "+v
dump({"reply":R,"remember":wrap(" ".join(N(W(m))),100)},open("/output"+F[6:-2]+"out","w"))