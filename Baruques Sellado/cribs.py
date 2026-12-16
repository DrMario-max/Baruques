"""Ataque con texto conocido: el atacante adivina o conoce k mensajes (p. ej. un saludo típico).
Mide qué porcentaje de las palabras de los DEMÁS mensajes queda revelado automáticamente."""
import random, json, sys
sys.argv=[sys.argv[0]]
import experimento as e
print('mensajes disponibles:', len(e.msgs_all))
res=[]
for k in [1,5,10,50]:
    vals=[]
    for sd in range(5):
        rng=random.Random(sd); m=rng.sample(e.msgs_all,1000)
        conocidas=set(w for x in m[:k] for w in x)
        resto=[w for x in m[k:] for w in x]
        vals.append(sum(w in conocidas for w in resto)/len(resto))
    res.append(dict(k=k, revelado=sum(vals)/len(vals)))
    print(k, round(sum(vals)/len(vals),3))
json.dump(res,open('cribs.json','w'),indent=1)
