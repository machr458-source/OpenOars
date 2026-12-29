# The big test goes on where it was put aside: takes the marks "odlozeno" away and starts it again.
import os, json, runpy
H = os.path.dirname(os.path.abspath(__file__)); f = os.path.join(H, 'velky_test.json'); d = json.load(open(f, encoding='utf-8')); json.dump({k: x for k, x in d.items() if not x.get('odlozeno') and 'stopped by the owner' not in str(x.get('chyba'))}, open(f + '.x', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(f + '.x', f)
runpy.run_path(os.path.join(H, 'velky_test.py'), run_name='__main__')
