import subprocess, pathlib, json, time
root=pathlib.Path(__file__).resolve().parent
def run(args):
 p=subprocess.run(args,cwd=root,capture_output=True,text=True)
 return p.returncode,p.stdout+p.stderr
lines=[]
def check(title,args,expected):
 code,out=run(args)
 lines.append('$ '+' '.join(args)+'\n'+out+'Exit code: '+str(code)+'\n')
 assert expected(code,out),title+' FAILED: '+out
check('Services',['docker','compose','ps'],lambda c,o:c==0)
check('VPN on',['curl','-sS','--max-time','5','-o','/dev/null','-w','HTTP %{http_code}\n','http://127.0.0.1:18700/'],lambda c,o:c==0 and '200' in o)
check('Protected page',['curl','-sS','--max-time','5','-o','/dev/null','-w','HTTP %{http_code}\n','http://127.0.0.1:18700/about'],lambda c,o:c==0 and '302' in o)
check('Direct bypass blocked',['docker','compose','exec','-T','vpn-client','curl','-sS','--max-time','3','http://172.30.77.10:8000/'],lambda c,o:c!=0)
check('WireGuard handshake',['docker','compose','exec','-T','vpn-server','wg','show'],lambda c,o:c==0 and 'latest handshake:' in o)
check('Disable tunnel',['docker','compose','exec','-T','vpn-client','wg-quick','down','/config/client.conf'],lambda c,o:c==0)
try:
 check('VPN off',['curl','-sS','--max-time','4','-o','/dev/null','-w','HTTP %{http_code}\n','http://127.0.0.1:18700/'],lambda c,o:c!=0 and '000' in o)
finally:
 check('Restore VPN',['docker','compose','exec','-T','vpn-client','wg-quick','up','/config/client.conf'],lambda c,o:c==0)
check('VPN restored',['curl','-sS','--max-time','5','-o','/dev/null','-w','HTTP %{http_code}\n','http://127.0.0.1:18700/'],lambda c,o:c==0 and '200' in o)
(root/'evidence/checks.txt').write_text('\n'.join(lines))
print('\n'.join(lines))
