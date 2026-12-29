"""Isolated SQL Server Developer lab. Running it requires accepting the SQL Server EULA."""
import argparse
import os
import secrets
import subprocess
import time
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--accept-eula', action='store_true', required=True)
parser.add_argument('--wwi', type=Path, help='Use a local WWI full backup instead of the fixture')
args = parser.parse_args()
name = 'atlas-lab-' + secrets.token_hex(6)
image = 'mcr.microsoft.com/mssql/server:2022-latest'
def docker(*args, **kw):
    return subprocess.run(['docker',*args],check=True,**kw)

def sql(script):
    docker('exec','-i',name,'bash','-c',
           'export SQLCMDPASSWORD="$MSSQL_SA_PASSWORD"; exec /opt/mssql-tools18/bin/sqlcmd -S tcp:127.0.0.1,1433 -C -U sa -b -l 4 -W',
           input=(script.rstrip().removesuffix('\nGO')+'\nGO\n').encode())

env = dict(os.environ, MSSQL_SA_PASSWORD='Aa9!'+secrets.token_hex(20))
docker('network','create','--internal',name)
container = None
try:
    result = docker('run','--detach','--name',name,'--network',name,
                    '-e','ACCEPT_EULA=Y','-e','MSSQL_PID=Developer','-e','MSSQL_SA_PASSWORD',
                    image,env=env,stdout=subprocess.PIPE,text=True)
    container = result.stdout.strip()
    deadline = time.monotonic() + 100
    while True:
        try:
            sql('SELECT 1;')
            break
        except subprocess.CalledProcessError:
            if time.monotonic() >= deadline:
                docker('logs','--tail','30',name)
                raise
            state = docker('inspect','--format','{{.State.Status}}',name,capture_output=True,text=True)
            if state.stdout.strip() != 'running':
                docker('logs','--tail','30',name)
                raise
            time.sleep(2)
    if args.wwi:
        docker('cp',str(args.wwi),name+':/tmp/wwi.bak')
        sql(Path('sql/00_restore.sql').read_text().replace('$(Backup)','/tmp/wwi.bak'))
        lines, invoices, total = 228265, 70510, '172261341.20'
    else:
        sql(Path('ops/fixture.sql').read_text())
        lines, invoices, total = 3, 2, '250.00'
    for path in ['ops/warehouse.sql','ops/test.sql']:
        sql(Path(path).read_text())
    sql(f"""USE AtlasOpsDW;
    IF NOT EXISTS(SELECT 1 FROM dbo.Sales HAVING COUNT(*)={lines}
    AND COUNT(DISTINCT InvoiceID)={invoices} AND SUM(NetSales)={total})
    THROW 51030,'Unexpected totals',1;""")
    print('SQL Server Linux lab passed')
finally:
    if container:
        docker('rm','-f','-v',container)
    docker('network','rm',name)
