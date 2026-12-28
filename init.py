"""Generate private lab credentials and WireGuard keys locally."""
import json,secrets,subprocess
from pathlib import Path
p=Path(__file__).resolve().parent
if (p/'.env').exists(): raise SystemExit('Already initialized. Keep current secrets.')
subprocess.run(['docker','compose','build','vpn-server'],cwd=p,check=True)
def keypair():
    key=subprocess.check_output(['docker','compose','run','--rm','--no-deps','--entrypoint','wg','vpn-server','genkey'],cwd=p,text=True).strip()
    pub=subprocess.check_output(['docker','compose','run','--rm','--no-deps','-T','--entrypoint','wg','vpn-server','pubkey'],cwd=p,input=key,text=True).strip()
    return key,pub
sk,sp=keypair(); ck,cp=keypair()
(p/'config').mkdir(exist_ok=True)
(p/'config/server.conf').write_text(f'[Interface]\nAddress = 10.77.0.1/24\nListenPort = 51820\nPrivateKey = {sk}\n\n[Peer]\nPublicKey = {cp}\nAllowedIPs = 10.77.0.2/32\n')
(p/'config/client.conf').write_text(f'[Interface]\nAddress = 10.77.0.2/24\nPrivateKey = {ck}\n\n[Peer]\nPublicKey = {sp}\nEndpoint = 172.30.77.10:51820\nAllowedIPs = 10.77.0.1/32\nPersistentKeepalive = 25\n')
secret=secrets.token_urlsafe(32); password=secrets.token_urlsafe(12)
(p/'.env').write_text('SESSION_SECRET='+secrets.token_urlsafe(32)+'\nCLIENT_SECRET='+secret+'\n')
realm={'realm':'lab','enabled':True,'sslRequired':'none','registrationAllowed':False,'clients':[{'clientId':'lab-web','secret':secret,'publicClient':False,'standardFlowEnabled':True,'directAccessGrantsEnabled':False,'redirectUris':['http://127.0.0.1:18700/callback'],'webOrigins':['http://127.0.0.1:18700'],'attributes':{'pkce.code.challenge.method':'S256'}}], 'users':[{'username':'student','enabled':True,'emailVerified':True,'firstName':'Student','lastName':'Lab','email':'student@example.test','credentials':[{'type':'password','value':password,'temporary':False}]}]}
(p/'keycloak/realm.json').write_text(json.dumps(realm,indent=2))
(p/'LOGIN.txt').write_text('Username: student\nPassword: '+password+'\n')
for f in [p/'.env',p/'LOGIN.txt',p/'keycloak/realm.json',*list((p/'config').glob('*'))]: f.chmod(0o600)
print('Initialized. Credentials: LOGIN.txt')
