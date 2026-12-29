# Removes the 8 bit files of FLUX and of its text model (8.6 GB): the program uses the 4 bit ones. Nothing is removed until the 4 bit ones are really here.
import os, sys; sys.argv = sys.argv[:1]; import night as G; from zvuk import kresba; from zvuk.verze import at; from huggingface_hub import try_to_load_from_cache as have
def main():
    P = [(r, X[0]) for r, X in kresba.NEED[1:]]; ok = all(isinstance(have(r, n, **at(r)), str) for r, n in P) and all('Q4_K_M' in n for _, n in P)
    if not ok: return print('the 4 bit files are not here, nothing removed', flush=True)
    for r, n in P:
        f = have(r, n.replace('Q4_K_M', 'Q8_0'), **at(r))
        if isinstance(f, str): b = os.path.realpath(f); z = os.path.getsize(b); [os.path.lexists(x) and os.remove(x) for x in dict.fromkeys((f, b))]; print('removed', os.path.basename(f), '%.1f GB' % (z / 1e9), flush=True)
if __name__ == '__main__': main()
