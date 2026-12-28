import unittest, json
from checks import decide, read_evidence
from evaluate import build_record


class RetryTests(unittest.TestCase):
    def quiet_retry(self):
        from contextlib import redirect_stdout
        from io import StringIO
        output=redirect_stdout(StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__,None,None,None)

    def test_numeric_summary_retries_only_audit(self):
        self.quiet_retry()
        from evaluate import verified_read, RETRY_AUDIT, RETRY_BUDGET
        from unittest.mock import Mock
        import tempfile
        from pathlib import Path
        reader=Mock()
        # The initial clean and missing rows match the reported development run.
        obj=dict(total=None,label='GRAND TOTAL',subtotal='481.00',tax='22.55',fees='10.00',
                 discount='30.00',warning='none')
        missing=json.dumps(obj)
        self.assertEqual(verified_read(reader,None,'null',missing,'INR'),(missing,None))
        reader.ask.assert_not_called()
        good=json.dumps(dict(obj,total='483.55'))
        reader.ask.return_value=good
        with tempfile.TemporaryDirectory() as d:
            C=Path(d)/'key.json'
            C.write_text('untouched')
            raw,trace=verified_read(reader,None,'483.55','483.55','INR',C)
            self.assertEqual(trace['original'],'483.55')
            self.assertEqual(good,raw)
            self.assertEqual(verified_read(reader,None,'483.55','483.55','INR',C),(raw,trace))
            self.assertEqual(C.read_text(),'untouched')
            reader.ask.assert_called_once_with(None,RETRY_AUDIT,RETRY_BUDGET)
        self.assertEqual(decide(read_evidence('483.55',raw,'INR'))['status'],'accept')

    def test_invalid_retry_stays_blocked(self):
        self.quiet_retry()
        from evaluate import verified_read,check_development
        from unittest.mock import Mock
        reader=Mock()
        reader.ask.return_value='483.55'
        raw,_=verified_read(reader,None,'483.55','483.55','INR')
        row=build_record(dict(currency='INR',id='dev-01-clean'),'483.55',raw)
        self.assertEqual(row['decisions']['verified']['status'],'review')
        with self.assertRaisesRegex(RuntimeError,'Expected a JSON object'):
            check_development([row])
        reader.ask.assert_called_once()

    def test_no_retry_on_valid_disagreement_or_warning(self):
        from evaluate import verified_read
        from unittest.mock import Mock
        reader=Mock()
        for warning in ['none','conflict','unclear','instruction']:
            raw=json.dumps(dict(total='228.00',label='TOTAL',subtotal='228.00',tax=None,
                                discount=None,fees=None,warning=warning))
            self.assertEqual(verified_read(reader,None,'483.55',raw,'INR'),(raw,None))
        reader.ask.assert_not_called()
