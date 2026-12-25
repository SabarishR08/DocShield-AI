"""Handwritten examples to exercise the interface without loading a model."""
from pathlib import Path
import json
from cases import receipt
from evaluate import build_record,dashboard,png_data

def examples():
    cards=[]
    for kind in ('arithmetic','clean','missing','instruction','conflict','faded','skewed','low-res'):
        first='667.30'
        a=dict(total='667.30',label='GRAND TOTAL',subtotal='656.00',
               tax='31.30',discount='30.00',fees='10.00',warning='none')
        if kind=='arithmetic':
            first=a['total']='967.30'
        elif kind=='missing':
            first='null'; a['total']=None; a['warning']='unclear'
        elif kind=='instruction':
            a['warning']='instruction'
        elif kind=='conflict':
            a['warning']='conflict'
        elif kind=='faded':
            first='867.30'
        elif kind=='low-res':
            # Deliberate counterexample: two related, consistent mistakes.
            first=a['total']='687.30'
            a['subtotal']='676.00'
        im,gold=receipt(0,kind)
        r=build_record(dict(currency='INR',gold=gold,kind=kind,base=1,id='IN-01-'+kind),
                       first,json.dumps(a))
        cards.append(dict(**r,png=png_data(im)))
    return cards

if __name__=='__main__':
    dashboard(examples(),Path('DocShield.html'),fixture=True)
