import json,os,re
from textwrap import wrap
D="/input/"
F=os.listdir(D)[0]
c=json.load(open(D+F,"rb"))
W=re.compile(r"[^\W_]+").findall
L=lambda z:[w.lower()for w in z]
K=lambda z:{w.lower()for w in z if len(w)>2}
N=lambda z:[w for w in z if w!="I"and w[0].isupper()]
h=c["history"]
g=W(c["message"])
a=K(g)
v="yay hug nap safe vent hype alone game".split()["apadirnxngxconor".index(c["mood"][1:3])//2]
R=c["name"]+", "+" ".join([v,*sorted({n for t in h if t[0]=="u"and a&K(x:=W(t)[1:])for n in N(x)})])
while L(W(R))in[L(W(t)[1:])for t in h]:R+=" "+v
json.dump({"reply":R,"remember":wrap(" ".join(N(g)),100)},open("/output/"+F[:-2]+"out","w"))
