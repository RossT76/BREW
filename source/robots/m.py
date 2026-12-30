import json,base64,numpy as np
def open_mesh(p='j/t1_028_ma_tank__brew.mesh.json'):
    D=json.load(open(p)); d=D['Data']['RootChunk']; b=d['renderResourceBlob']['Data']; h=b['header']; buf=base64.b64decode(b['renderBuffer']['Bytes'])
    q=h['quantizationScale'];o=h['quantizationOffset']; S=np.array([q[k] for k in 'XYZ']); O=np.array([o[k] for k in 'XYZ']); C=[]
    for c in h['renderChunkInfos']:
        off=c['chunkVertices']['byteOffsets']['Elements']; st=c['chunkVertices']['vertexLayout']['slotStrides']['Elements']; n=c['numVertices']
        s=[np.frombuffer(buf,np.uint8,n*st[k],off[k]).reshape(n,st[k]).copy() for k in range(4)]
        i=np.frombuffer(buf,'<u2',c['numIndices'],h['indexBufferOffset']+c['chunkIndices']['teOffset']).reshape(-1,3).copy()
        P=s[0][:,:8].copy().view('<i2').astype(float)[:,:3]/32767*S+O; U=s[1].view('<f2').astype(float)
        w=s[2].view('<u4')[:,0]; N=np.stack([(w>>(10*k))&1023 for k in range(3)],1)/1023*2-1
        C.append(dict(s=s,i=i,P=P,U=U,N=N,c=c))
    return D,d,h,buf,S,O,C
