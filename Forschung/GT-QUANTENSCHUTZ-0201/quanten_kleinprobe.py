"""Exakte klassische Rechnung für ausgewählte quantenmechanische Identitäten.
Kein Quantencomputer, keine Hardware- oder Fehlerkorrekturfreigabe."""
from fractions import Fraction as Q
import json
checks=[]
def check(name, condition):
    assert condition,name
    checks.append(name);print('PASS | '+name)
# Basis |00>, |01>, |10>, |11>. Bell-Zustand (|00>+|11>)/sqrt(2).
rho=tuple(tuple(Q(1,2) if i in (0,3) and j in (0,3) else Q(0) for j in range(4)) for i in range(4))
def mul(a,b):return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(len(b))) for j in range(len(b[0]))) for i in range(len(a)))
def trace(a):return sum(a[i][i] for i in range(len(a)))
check('Bell-Gesamtzustand ist normiert und rein',trace(rho)==1 and mul(rho,rho)==rho)
a=tuple(tuple(sum(rho[2*i+k][2*j+k] for k in range(2)) for j in range(2)) for i in range(2))
b=tuple(tuple(sum(rho[2*k+i][2*k+j] for k in range(2)) for j in range(2)) for i in range(2))
mixed=((Q(1,2),Q(0)),(Q(0),Q(1,2)))
check('Beide Teilsysteme besitzen wohldefinierte gemischte Zustände',a==b==mixed and trace(mul(a,a))==Q(1,2))
# No-cloning Widerspruch: unitäre Transformation erhält Überlappungsquadrat.
# |<0|+>|^2=1/2, bei zwei Kopien quadriert sich das Quadrat.
overlap=Q(1,2)
check('Universelles Klonen nichtorthogonaler Eingaben verletzt Überlappungserhaltung',overlap!=overlap**2)
# Dekomposition nach Z-Parität. Bell liegt ganz im geraden Sektor.
even=tuple(tuple(Q(int(i==j and i in (0,3))) for j in range(4)) for i in range(4))
check('Eine ideale Paritätsmessung kann einen Eigenzustand unverändert lassen',mul(mul(even,rho),even)==rho)
# Z-Messung am ersten Qubit ohne Kenntnis des Ergebnisses: Kohärenz zwischen
# verschiedenen Messsektoren verschwindet, nicht jede Information.
p0=tuple(tuple(Q(int(i==j and i in (0,1))) for j in range(4)) for i in range(4))
p1=tuple(tuple(Q(int(i==j and i in (2,3))) for j in range(4)) for i in range(4))
r0=mul(mul(p0,rho),p0);r1=mul(mul(p1,rho),p1)
after=tuple(tuple(r0[i][j]+r1[i][j] for j in range(4)) for i in range(4))
check('Nichtselektive Z-Messung entfernt diese Kohärenz, erhält Normierung',after[0][3]==0 and rho[0][3]==Q(1,2) and trace(after)==1)
print(json.dumps({'pass':len(checks),'checks':checks,'scope':'exakte rationale Matrizen und Überlappungsquadrate; Standardbeispiele, keine eigene physikalische Theorie'},ensure_ascii=False))
