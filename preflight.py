"""Validate the numerical building blocks without looking at study outcomes."""
import json
import numpy as np
from model import Model,grad,div,prox_huber,gaussian,fft_kernel
rng=np.random.default_rng(7301);n=24;m=Model(np.zeros((n,n)));x=rng.normal(size=m.shape);y=rng.normal(size=m.shape)
assert abs(np.sum(m.forward(x)*y)-np.sum(x*m.adjoint(y)))<1e-7
p=rng.normal(size=(2,*m.shape));assert abs(np.sum(grad(x)*p)-np.sum(x*div(p)))<1e-7
for h,k in zip(m.h,m.kernels):
 direct=sum(k[i,j]*np.roll(x,(i-8,j-8),axis=(0,1)) for i in range(17) for j in range(17))
 fft=np.fft.ifft2(h*np.fft.fft2(x)).real
 assert np.max(abs(direct-fft))<1e-10
for value in np.linspace(-3,3,101):
 for t in [.001,.1,10.]:
  z=float(prox_huber(value,.001,t));deriv=np.clip(z/.001,-1,1)
  assert abs(z-value+t*deriv)<1e-9
# Dense 6x8 test of the implicit block solve, independent of a blur matrix.
A=rng.normal(size=(8,6));t=2.3;rhs=rng.normal(size=14)
block=np.block([[np.eye(6),t*A.T],[-t*A,np.eye(8)]])
u=np.linalg.solve(np.eye(6)+t*t*A.T@A,rhs[:6]-t*A.T@rhs[6:]);v=rhs[6:]+t*A@u
assert np.max(abs(block@np.r_[u,v]-rhs))<1e-10
assert np.max(abs(m.w.sum(axis=0)-1))<1e-12 and m.w.min()>=0
print(json.dumps({'pass':True,'checks':['blur_adjoint','gradient_adjoint','direct_FFT_convolution','Huber_prox_optimality','dense_block_resolvent','quadrant_partition']},indent=2))
