"""Optional re-bake of the cloud density above the grounds.
The ready-to-use data are bundled. Requires NumPy, a C++17 compiler and OpenMP.
Output is a transmittance integral, not photography or pre-rendered footage.
"""
from pathlib import Path
import argparse,subprocess,tempfile,os
import numpy as np
def produce(path,w,threads):
    assert w%4==0
    with tempfile.TemporaryDirectory(dir=path.parent) as d:
        exe=Path(d)/'cloud'
        tmp=Path(d)/'rays'
        subprocess.run(['g++','-O3','-ffast-math','-fopenmp','-std=c++17',str(Path(__file__).with_name('cumulus.cpp')),'-o',str(exe)],check=True)
        subprocess.run([str(exe),str(w),'174',str(tmp),'-16.14','8.655','.052'],env=dict(os.environ,OMP_NUM_THREADS=str(threads)),check=True)
        integral=np.fromfile(tmp,np.float32).reshape(w//4,w,4)
        assert np.all(np.isfinite(integral)) and integral.min()>=0 and integral.max()<=1.001
        np.savez_compressed(path,cloud=integral.astype(np.float16))
        print(path,w,path.stat().st_size)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('path',type=Path);p.add_argument('--width',type=int,default=5120)
    p.add_argument('--threads',type=int,default=10)
    a=p.parse_args()
    produce(a.path,a.width,a.threads)
