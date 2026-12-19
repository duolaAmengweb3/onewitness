# Follow-up fixture. --publish only prints the callback argument. No network or writes.
import sys,click,json
from click.testing import CliRunner
@click.command()
@click.option('--publish',is_flag=True,default=False,type=click.BOOL)
def main(publish): click.echo(json.dumps(publish))
pairs=[]
for args in ([],['--publish']):
    res=CliRunner().invoke(main,args)
    if res.exception:raise res.exception
    pairs.append(dict(args=args,observed=json.loads(res.output),expected=bool(args),exit=res.exit_code))
print(json.dumps(pairs))
