"""Beam model of one spiral diaphragm arm: bending and torsion out of plane, clamped at the rim,
guided (no tilt) at the hub. Returns axial stiffness per arm (N/mm), peak bending strain per mm of travel, and arc length.
Used by calculate_flexure.py. Sizing only: no fillets, print variation, creep or tilt."""
import numpy as np, math
def arm(r0,r1,sweep_deg,w,t,E=2500.,nu=.35,n=120):
    S=math.radians(sweep_deg); ph=np.linspace(0,S,n+1); r=r0+(r1-r0)*ph/S
    P=np.c_[r*np.cos(ph),r*np.sin(ph)]
    G=E/(2*(1+nu)); I=w*t**3/12; a,b=max(w,t),min(w,t)
    J=a*b**3*(1/3-.21*(b/a)*(1-b**4/(12*a**4)))
    N=n+1; K=np.zeros((3*N,3*N))
    for e in range(n):
        d=P[e+1]-P[e]; L=np.hypot(*d); c,s=d/L
        kb=E*I/L**3*np.array([[12,6*L,-12,6*L],[6*L,4*L*L,-6*L,2*L*L],[-12,-6*L,12,-6*L],[6*L,2*L*L,-6*L,4*L*L]])
        kl=np.zeros((6,6)); idx=[0,1,3,4]  # local order per node: w, phi(slope), psi(twist)
        for i in range(4):
            for j in range(4):kl[idx[i],idx[j]]+=kb[i,j]
        kt=G*J/L; kl[2,2]+=kt;kl[5,5]+=kt;kl[2,5]-=kt;kl[5,2]-=kt
        Tn=np.array([[1,0,0],[0,s,-c],[0,c,s]]); T=np.zeros((6,6));T[:3,:3]=Tn;T[3:,3:]=Tn
        kg=T.T@kl@T; g=list(range(3*e,3*e+6)); K[np.ix_(g,g)]+=kg
    # hub = node 0 : w=1, rx=ry=0 ; rim = node N-1 clamped
    fixed={0:1.,1:0.,2:0.,3*N-3:0.,3*N-2:0.,3*N-1:0.}
    free=[i for i in range(3*N) if i not in fixed]; u=np.zeros(3*N)
    for i,v in fixed.items():u[i]=v
    fx=list(fixed); u[free]=np.linalg.solve(K[np.ix_(free,free)],-K[np.ix_(free,fx)]@u[fx])
    F=K@u; k=F[0]
    # bending moment per element from local slopes -> strain = M*(t/2)/(E*I)
    eps=0
    for e in range(n):
        d=P[e+1]-P[e]; L=np.hypot(*d); c,s=d/L
        w1,rx1,ry1,w2,rx2,ry2=u[3*e:3*e+6]
        p1=s*rx1-c*ry1; p2=s*rx2-c*ry2
        for xi in (0,1):
            curv=(-6+12*xi)/L**2*w1+(-4+6*xi)/L*p1+(6-12*xi)/L**2*w2+(-2+6*xi)/L*p2
            eps=max(eps,abs(curv)*t/2)
    L_arc=np.sum(np.hypot(*np.diff(P,axis=0).T))
    return k,eps,L_arc
if __name__=='__main__':
    # Self-test: a zero-sweep (straight) arm must match the fixed-guided beam formula k = 12 E I / L^3.
    E,w,t=2500.,1.0,.8
    k,eps,L=arm(3.6,8.0,1e-6,w,t,E)
    exact=12*E*(w*t**3/12)/(8.0-3.6)**3
    print('straight arm k',round(k,5),'formula',round(exact,5))
    assert abs(k/exact-1)<1e-3
    print('SPIRAL_FE_SELF_TEST_PASSED')
