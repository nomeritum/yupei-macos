import re,sys
mm=[(m[1],int(m[2],16),int(m[3],16),m[4]) for m in re.finditer(r'\{"(\w+)",\s*(0x\w+), (0x\w+), (?:\w+),\s*\w+,\s*\w+,\s*(\w+),',open('uefi-yupei/Platforms/Xiaomi/yupeiPkg/Library/MemoryMapLib/MemoryMapLib.c').read())]
bad=0
s=sorted(mm,key=lambda x:x[1])
for a,b in zip(s,s[1:]):
    if a[1]+a[2]>b[1]: print('OVERLAP',a,b);bad+=1
res=[(int(a,16),int(b,16),n) for a,b,n in (l.split() for l in open('tools/reserved.txt'))]
for n,b,z,t in mm:
    if t in('Conv','BsData','RtData') or n=='Kernel':
        for rb,rs,rn in res:
            if b<rb+rs and rb<b+z and n!='DBI_Dump': print('USES RESERVED',n,rn);bad+=1
top=max(b+z for n,b,z,t in mm); print('entries',len(mm),'reservations',len(res),'top',hex(top)); 
if top>0xA00000000: bad+=1;print('ABOVE 8GB')
assert 3200*2136*4<=0x2b00000
print('RESULT','FAIL' if bad else 'PASS');sys.exit(bad)
