"""One isolated process per observation. Print values; the caller checks the contract."""
import sys,json,io,importlib.metadata
name,version,kind=sys.argv[1:]
assert importlib.metadata.version(name)==version
if name=='click':
    import click
    from click.testing import CliRunner
    @click.command()
    @click.option('-h','--help',type=click.BOOL,is_flag=True,default=False)
    @click.option('-v','--version',type=click.BOOL,is_flag=True,default=False)
    @click.option('--name',default='John Doe')
    def cli(**opts):click.echo(json.dumps(opts))
    args={'smoke':['--name','Robert'],'switch':['--help','--name','Robert'],'oracle':['-v','-h']}[kind]
    result=CliRunner().invoke(cli,args)
    if result.exception: raise result.exception
    value=json.loads(result.output)
elif name=='rich':
    from rich.console import Console
    console=Console(record=True,file=io.StringIO(),width=80)
    if kind=='smoke':console.print('ExportMe')
    else:
        with console.capture():console.print('ExportMe')
    value='ExportMe' in (console.export_html() if kind=='oracle' else console.export_text())
elif name=='packaging':
    from packaging.requirements import Requirement,InvalidRequirement
    try:
        value=Requirement(dict(smoke='pytz (>=2011.1)',legacy='pytz (>=2011k)',oracle='pytz (>=2014g)')[kind]).name
    except InvalidRequirement:value='InvalidRequirement'
else:raise ValueError(name)
print(json.dumps(value))
