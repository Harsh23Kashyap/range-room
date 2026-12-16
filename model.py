"""Independent equation-based Nagy–O'Leary Huber/TV reconstruction."""
import numpy as np

def gaussian(sigma):
    x=np.arange(-8,9,dtype=float);v=np.exp(-x*x/(2*sigma*sigma));v/=v.sum()
    return np.outer(v,v)

def spatial(x,k):
    p=np.pad(x,((8,8),(8,8)),mode='edge')
    v=k[8,:]/np.sqrt(k[8,8])
    # The normalized separable vector is reconstructed from the kernel.
    v=k.sum(axis=0)
    tmp=np.apply_along_axis(lambda row:np.convolve(row,v,mode='valid'),1,p)
    return np.apply_along_axis(lambda col:np.convolve(col,v,mode='valid'),0,tmp)

def weights(n):
    result=[]
    for row,col in [(0,1),(0,0),(1,0),(1,1)]:
        mask=np.zeros((n,n));mask[row*n//2:(row+1)*n//2,col*n//2:(col+1)*n//2]=1
        result.append(spatial(mask,gaussian(8)))
    result=np.array(result);return result/result.sum(axis=0)

def fft_kernel(k,shape):
    a=np.zeros(shape);a[:17,:17]=k
    return np.fft.fft2(np.roll(a,(-8,-8),axis=(0,1)))

def grad(x):return np.array([np.roll(x,-1,axis=0)-x,np.roll(x,-1,axis=1)-x])
def div(p):return np.roll(p[0],1,axis=0)-p[0]+np.roll(p[1],1,axis=1)-p[1]
def huber(x,mu=.001):return np.where(abs(x)<=mu,x*x/(2*mu),abs(x)-mu/2)
def prox_huber(x,mu,step):return np.where(abs(x)<=mu+step,mu*x/(mu+step),x-step*np.sign(x))
def ball(p,r):return p/np.maximum(1,np.sqrt(np.sum(p*p,axis=0))/r)[None,:,:]

class Model:
    def __init__(self,b):
        self.b=b;self.n=b.shape[0];self.shape=(self.n+16,self.n+16);self.sl=(slice(8,-8),slice(8,-8))
        self.w=weights(self.n);self.kernels=np.array([gaussian(p) for p in [1,2,3,4]])
        self.h=np.array([fft_kernel(k,self.shape) for k in self.kernels])
        self.wp=np.zeros((4,*self.shape));self.wp[:,8:-8,8:-8]=self.w
        self.dx=np.abs(np.exp(2j*np.pi*np.arange(self.shape[0])/self.shape[0])-1)**2
        self.dy=np.abs(np.exp(2j*np.pi*np.arange(self.shape[1])/self.shape[1])-1)**2
    def convs(self,x):return np.fft.ifft2(self.h*np.fft.fft2(x),axes=(-2,-1)).real
    def adj_convs(self,y):return np.fft.ifft2(np.sum(np.conj(self.h)*np.fft.fft2(y,axes=(-2,-1)),axis=0)).real
    def forward(self,x):return np.sum(self.wp*self.convs(x),axis=0)
    def adjoint(self,y):return self.adj_convs(self.wp*y)
    def objective(self,x):
        residual=self.forward(x)[self.sl]-self.b
        return float(huber(residual).sum()+.05*np.sqrt(np.sum(grad(x)**2,axis=0)).sum())
    def solve(self,method,iterations=500):
        x=np.zeros(self.shape);x[self.sl]=self.b
        history=[self.objective(x)];saved={0:x.copy()}
        if method in ['free','box']:
            beta=.05;t=900.;rho=1.9;px=x.copy();q=np.zeros((4,*self.shape));v=np.zeros((2,*self.shape))
            denom=1+(t*beta)**2*(np.sum(abs(self.h)**2,axis=0)+self.dx[:,None]+self.dy[None,:])
            lam=1/np.sum(self.w*self.w,axis=0)
            for i in range(1,iterations+1):
                x=np.clip(px,0,1) if method=='box' else px.copy()
                uy=np.sum(self.w*q[:,8:-8,8:-8]/t,axis=0)
                residual=uy-beta*self.b
                prox=beta*prox_huber(residual/beta,.001,1/(t*lam*beta*beta))
                qprox=np.zeros_like(q);qprox[:,8:-8,8:-8]=-t*self.w*lam*(prox+beta*self.b-uy)
                vprox=ball(v,.05/beta)
                rx=2*x-px;rq=2*qprox-q;rv=2*vprox-v
                rhs=rx-t*beta*(self.adj_convs(rq)+div(rv))
                u=np.fft.ifft2(np.fft.fft2(rhs)/denom).real
                px=px+rho*(u-x)
                q=q+rho*(rq+t*beta*self.convs(u)-qprox)
                v=v+rho*(rv+t*beta*grad(u)-vprox)
                history.append(self.objective(x))
                if i in [1,10,50,100,250,500]:saved[i]=x.copy()
        elif method=='cp':
            tau=.09;sigma=1/(tau*12);rho=1.8;y=self.forward(x);v=grad(x)
            for i in range(1,iterations+1):
                xn=x-tau*(self.adjoint(y)+div(v));extrap=2*xn-x
                yp=y+sigma*self.forward(extrap);yn=np.zeros_like(y)
                yn[self.sl]=np.clip((yp[self.sl]-sigma*self.b)/(1+sigma*.001),-1,1)
                vn=ball(v+sigma*grad(extrap),.05)
                x=rho*xn+(1-rho)*x;y=rho*yn+(1-rho)*y;v=rho*vn+(1-rho)*v
                history.append(self.objective(x))
                if i in [1,10,50,100,250,500]:saved[i]=x.copy()
        else:raise ValueError(method)
        return x,np.array(history),saved
