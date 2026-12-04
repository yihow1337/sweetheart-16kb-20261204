from json import*
from textwrap import*
import os,re
F,=os.listdir(D:="/input/")
n,M,h,m=load(open(D+F,"rb")).values()
W=re.compile(r"\w+").findall
K=lambda z:{w.lower()for w in z if w[2:]}
N=lambda z:[w for w in z if w!="I"and w[0].isupper()]
v="yay hug nap safe vent hype alone game".split()["apadirnxngxconor".index(M[1:3])//2]
R=" ".join([n,v,*sorted({y for t in h if t>"u"and K(W(m))&K(x:=W(t)[1:])for y in N(x)})])
while W(R.lower())in[W(t.lower())[1:]for t in h]:R+=" "+v
dump({"reply":R,"remember":wrap(" ".join(N(W(m))),100)},open("/output/"+F[:-2]+"out","w"))