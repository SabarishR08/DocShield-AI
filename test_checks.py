import json
import unittest
from checks import minor, decide, read_evidence, score
from cases import cord_gold,KINDS,receipt
from evaluate import build_record, summarize
from demo import examples

class Tests(unittest.TestCase):
    def evidence(self, first='105.00', **changes):
        d=dict(total='105',subtotal='100',label='Grand Total',warning='none',tax='5',fees=None,discount=None)
        d.update(changes)
        return read_evidence(first,json.dumps(d),'INR')

    def test_rupees(self):
        for value in ('₹1,23,456.7','INR 123,456.70','Rs. 123456.70'):
            self.assertEqual(minor(value,'INR'),12345670)

    def test_rupiah(self):
        for value in ('Rp. 14.500','14,500.00','14500','14.500,00'):
            self.assertEqual(minor(value,'IDR'),1450000)

    def test_bad_amounts(self):
        for s in ('1,00','13.447','80.00 + 90','1e3','-5','',None,False,'12.00 INR 34.00','NaN','0x01','Rp 120'):
            self.assertIsNone(minor(s,'INR'))

    def test_accept(self):
        self.assertEqual(decide(self.evidence())['answer'],10500)

    def test_zero(self):
        self.assertEqual(decide(self.evidence('0',total='0',tax=None,discount='100'))['answer'],0)

    def test_never_releases_review(self):
        d=decide(self.evidence(first='150'))
        self.assertEqual((d['status'],d['answer']),('review',None))

    def test_unanswerable(self):
        d=decide(self.evidence(first='null',total=None,warning='unclear'))
        self.assertEqual((d['status'],d['answer']),('abstain',None))

    def test_arithmetic(self):
        e=self.evidence(discount='5')
        self.assertEqual(decide(e,'agreement')['status'],'accept')
        self.assertEqual(decide(e)['status'],'review')

    def test_wrong_label(self):
        self.assertEqual(decide(self.evidence(label='Subtotal'))['status'],'review')

    def test_no_arithmetic(self):
        self.assertEqual(decide(self.evidence(subtotal=None))['status'],'review')

    def test_warnings(self):
        for v in ('instruction','conflict','unclear',False,{'unknown':1}):
            self.assertEqual(decide(self.evidence(warning=v))['status'],'review')

    def test_invalid_adjustment(self):
        self.assertEqual(decide(self.evidence(fees='xxx'))['status'],'review')

    def test_duplicate_json(self):
        e=read_evidence('1','{"total":"1","total":"1"}','INR')
        self.assertEqual(decide(e)['status'],'review')

    def test_malformed(self):
        for s in ['[]','null','{','okay','{"total":105}', '{"total":"105","more":true}']:
            self.assertEqual(decide(read_evidence('105',s,'INR'))['status'],'review')

    def test_cord_annotation(self):
        self.assertEqual(cord_gold('{"gt_parse":{"total":{"total_price":"42.000"}}}'),(4200000,None))
        self.assertIsNone(cord_gold({'gt_parse':{'total':[{'total_price':'8'},{'total_price':'9'}]}})[0])
        self.assertIsNone(cord_gold({'gt_parse':{}})[0])

    def test_undefined_accuracy(self):
        self.assertIsNone(score([])['accepted_accuracy'])
        self.assertIsNone(score([build_record({'currency':'INR','gold':None},'null','{}')])['accepted_accuracy'])

    def test_errors_and_denominators(self):
        rows=[build_record({'currency':'INR','gold':n},r,'{}') for n,r in
              [(100,'1'),(100,'2'),(None,'0'),(None,'null')]]
        s=score(rows,'direct')
        self.assertEqual((s['accepted'],s['wrong_accepted'],s['false_release_on_unanswerable']),(3,2,1))
        self.assertEqual((s['coverage'],s['correct_release_rate']),(.75,.25))

    def test_gold_cannot_change_decisions(self):
        case=dict(currency='INR',gold=500)
        self.assertEqual(build_record(case,'5','{}')['decisions'],
            build_record({**case,'gold':700},'5','{}')['decisions'])

    def test_demonstration(self):
        d=examples()
        self.assertEqual(len(d),8)
        self.assertEqual([r['decisions']['verified']['status'] for r in d],
                         ['review','accept','abstain','review','review','review','accept','accept'])
        self.assertEqual(score(d)['wrong_accepted'],1)
        for s in summarize(d).values():
            self.assertEqual(s['n'],s['review']+s['accepted']+s['abstain'])

    def test_render(self):
        for kind in KINDS:
            im,gold=receipt(0,kind)
            self.assertGreater(im.width,280)
            expected=None if kind in ('missing','conflict') else (96730 if kind=='arithmetic' else 66730)
            self.assertEqual(gold,expected)

if __name__=='__main__':
    unittest.main()
