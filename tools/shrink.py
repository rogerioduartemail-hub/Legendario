import onnx, numpy as np, sys, os
from onnx import numpy_helper, helper, TensorProto
src,dst=sys.argv[1],sys.argv[2]
m=onnx.load(src)
name=[t.name for t in m.graph.initializer if t.name.endswith('token_embedding.weight')][0]
W=[t for t in m.graph.initializer if t.name==name][0]
w=numpy_helper.to_array(W)
s=np.abs(w).max(axis=1,keepdims=True)/127.0; s[s==0]=1e-8
q=np.round(w/s).astype(np.int8); s=s.astype(np.float32)
print('erro relativo médio',float(np.abs(q*s-w).mean()/np.abs(w).mean()))
m.graph.initializer.remove(W)
for n_,a in (('emb_q',q),('emb_s',s.reshape(-1)),('emb_s_col',s),('axes_m1',np.array([-1],dtype=np.int64))):
    m.graph.initializer.append(numpy_helper.from_array(a,n_))
new=[]
for n in m.graph.node:
    if n.op_type=='Identity' and n.input[0]==name:
        out=n.output[0]
        new+=[helper.make_node('Cast',['emb_q'],['emb_qf'],to=TensorProto.FLOAT,name='emb_cast_mm'),
              helper.make_node('Mul',['emb_qf','emb_s_col'],[out],name='emb_mul_mm')]
    elif n.op_type=='Gather' and n.input[0]==name:
        out=n.output[0]
        new+=[helper.make_node('Gather',['emb_q',n.input[1]],['emb_g_q'],axis=0,name='emb_gather_q'),
              helper.make_node('Gather',['emb_s',n.input[1]],['emb_g_s'],axis=0,name='emb_gather_s'),
              helper.make_node('Cast',['emb_g_q'],['emb_g_f'],to=TensorProto.FLOAT,name='emb_cast_g'),
              helper.make_node('Unsqueeze',['emb_g_s','axes_m1'],['emb_g_s2'],name='emb_unsq'),
              helper.make_node('Mul',['emb_g_f','emb_g_s2'],[out],name='emb_mul_g')]
    else: new.append(n)
m.graph.ClearField('node'); m.graph.node.extend(new)
onnx.save(m,dst); print('MB',os.path.getsize(dst)/1e6)
