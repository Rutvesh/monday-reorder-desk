from pathlib import Path
import psutil,sys
p=psutil.Process(int(sys.argv[1]));s=Path(__file__).resolve().parent;assert any('powerbi\qa' in a.lower() for a in p.cmdline())
e=next(e for e in p.children() if e.name().lower()=='msmdsrv.exe');print(next(x.laddr.port for x in e.net_connections(kind='tcp') if x.status=='LISTEN' and x.laddr.ip=='127.0.0.1'))
