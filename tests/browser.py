"""Exercise the standalone report in Chrome, without serving or fetching anything."""
from pathlib import Path
import tempfile
import subprocess
import sys
import csv
import json

file = Path(sys.argv[1])
doc = file.read_text()
with Path('results/picks.csv').open() as f:
    expected = [int(p['spacing_m']) for p in csv.DictReader(f)]
checks = """
<script>
window.addEventListener('load', () => {
  const el = id=>document.getElementById(id);
  const check = (condition,label)=>{if(!condition)throw Error(label)};
  const change = (id,value)=>{
    el(id).value=value;
    el(id).dispatchEvent(new Event('input'));
  };
  try {
    check(document.querySelectorAll('canvas').length===3,'Missing canvas');
    check(document.querySelectorAll('math').length>=2,'Missing offline equations');
    check(document.querySelectorAll('style').length && getComputedStyle(el('record')).borderTopWidth==='1px','Missing CSS');
    check(!document.querySelector('script[src^="http"],link[rel=stylesheet][href^="http"],img[src^="http"]'),'External asset');
    check(document.body.scrollWidth<=window.innerWidth+1,'Horizontal overflow');
    const expected=EXPECTED;
    for(const [i,spacing] of expected.entries()){
      change('samples',i);
      check(el('picks').textContent.includes('Spacing '+spacing+' m'),'Incorrect spacing at '+i);
      check(document.querySelectorAll('tbody tr')[i].classList.contains('active'),'Table sync');
      check(+el('choice').value===i,'Chart sync');
    }
    change('slice',90);
    check(+el('profileTime').value===90 && el('strip').textContent.includes('45 s'),'Time sync');
    const image = el('recordCanvas').toDataURL();
    change('clip',75);
    check(el('recordCanvas').toDataURL()!==image,'Color clipping');
    change('zoom',4);change('pan',60);
    check(el('panLabel').style.display!=='none','Pan hidden');
    el('reset').click();
    check(+el('slice').value===120 && +el('zoom').value===1,'Reset');
    el('recordCanvas').dispatchEvent(new MouseEvent('click',{clientX:el('recordCanvas').getBoundingClientRect().left+130,clientY:el('recordCanvas').getBoundingClientRect().top+100}));
    check(+el('slice').value!==120,'Record click');
    el('center').click();
    document.querySelectorAll('tbody tr')[1].click();
    check(+el('samples').value===1 && el('picks').textContent.includes('Spacing 120 m'),'Table click');
    document.body.dataset.passed='yes';
  }catch(e){document.body.dataset.failed=e.message;}
});
</script>""".replace('EXPECTED',json.dumps(expected))
with tempfile.TemporaryDirectory() as tmp:
    page = Path(tmp).resolve()/'review.html'
    page.write_text(doc.replace('</body>',checks+'</body>'))
    for width in [1140,390]:
        result = subprocess.run(['google-chrome','--headless','--disable-background-networking',
            '--host-resolver-rules=MAP * ~NOTFOUND', '--user-data-dir='+tmp+'/chrome',
            f'--window-size={width},1050','--dump-dom',page.as_uri()],
            capture_output=True, text=True, timeout=30, check=True)
        body = result.stdout.split('<body',1)[-1].split('>',1)[0]
        assert 'data-passed="yes"' in body, body[:200]
        print('Offline report tests passed', file, width)
