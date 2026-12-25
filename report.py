"""Two-page report builder. Call only after the two complete evaluation passes."""
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from checks import POLICIES, amount, score
from cases import KINDS

def pct(x):
    return 'n/a' if x is None else f'{x:.1%}'

def report(root,records,meta,summary,skips):
    W,H=A4
    p=root/'DocShield-report.pdf'
    c=Canvas(str(p),pagesize=A4)
    c.setTitle('DocShield | Checking printed totals with Patram 1.5')
    ink='#112F35'; jade='#047361'; slate='#455E65'
    def box(x,y,w,h,fill):
        c.setFillColor(fill);c.rect(x,H-y-h,w,h,fill=1,stroke=0)
    def text(x,y,body,size=10,weight='Helvetica',color=ink):
        c.setFillColor(color);c.setFont(weight,size);c.drawString(x,H-y,body)
    def para(y,body,size=10.4):
        lines=simpleSplit(body,'Helvetica',size,503)
        for i,line in enumerate(lines):
            text(46,y+i*14,line,size,'Helvetica',slate)
        return y+14*len(lines)
    def sec(y,name):
        text(46,y,name,14,'Helvetica-Bold',jade)
    def header(i,title,subtitle):
        box(0,0,W,8,jade)
        text(46,44,'DOCSHIELD    /    BHARATGEN PATRAM INNOVISION    /    TRACK 03',9,'Helvetica-Bold',jade)
        text(46,85,title,24,'Helvetica-Bold')
        text(46,109,subtitle,11,'Helvetica',slate)
        box(46,788,W-92,.7,'#C8DAD7')
        text(46,807,'Patram 1.5  /  Receipt total extraction  /  Evaluation report',9,'Helvetica',slate)
        text(506,807,f'0{i} / 02',9,'Helvetica-Bold',jade)
    def table(y,headers,rows,xs,step=21):
        for i,row in enumerate([headers]+rows):
            box(46,y+i*step,W-92,step,ink if i==0 else ('#EDF5F3' if i%2 else '#F8FAFA'))
            for x,v in zip(xs,row):
                text(x,y+i*step+step*.68,str(v),9,'Helvetica-Bold' if not i else 'Helvetica',
                     '#FFFFFF' if not i else ink)
    m=meta['reader']
    header(1,'Can a receipt total be trusted?','A selective extraction system for expense reviewers handling small purchase receipts.')
    sec(150,'01    The decision')
    para(172,'An expense clerk needs the grand total printed on a receipt. A wrong digit can survive data entry. DocShield releases one amount, routes a doubtful case to the clerk, or abstains when neither read finds a usable value. It never authorises payment.')
    sec(240,'02    Two reads, one decision')
    para(262,'Patram reads each page with greedy decoding. The baseline asks for a number. The audit asks for a labelled breakdown. An invalid audit format triggers one retry. Extra calls on the synthetic set and CORD were %d and %d, respectively.' % (meta['retry_counts']['stress'],meta['retry_counts']['cord']))
    para(317,'Agreement requires two matching amounts. Full checks additionally require a valid response, a final-total label, no warning and an exact subtotal + tax + fees - discount match in minor units. Missing optional adjustments count as zero. Missing subtotals go to review.')
    sec(390,'03    Paired results')
    rows=[]
    for group in ('stress','cord'):
        for policy,label in zip(POLICIES,['Single read','Agreement','Full checks']):
            a=summary[group][policy]
            rows.append(['IN' if group=='stress' else 'CORD',label,f"{a['accepted']}/{a['n']}",
                         a['wrong_accepted'],pct(a['accepted_accuracy']),pct(a['coverage']),
                         pct(a['review_rate']),pct(a['abstain_rate'])])
    table(405,['Set','Policy','Accept','Wrong','Acc.*','Coverage','Review','Abstain'],rows,
          [54,101,182,239,294,351,424,489],23)
    para(589,'* Accuracy is the share of accepted totals equal to the reference. It is undefined if none are accepted. Wrong counts accepted errors, including any amount released for a missing or ambiguous reference. Coverage, review and abstention use all scored receipts.',9.7)
    sec(657,'04    What the safeguards cost')
    y=679
    for group,title in [('stress','Synthetic'),('cord','CORD')]:
        b=summary[group]['direct'];v=summary[group]['verified']
        y=para(y,f"{title} | From single read to full checks, wrong releases changed from {b['wrong_accepted']} to {v['wrong_accepted']}, correct releases from {b['accepted']-b['wrong_accepted']} to {v['accepted']-v['wrong_accepted']}. Full checks sent {v['review']} cases to a person and abstained on {v['abstain']}.",10)+9
    c.showPage()
    header(2,'Where the checks break down','Eight controlled conditions and a public test of transfer to a different receipt format.')
    sec(145,'05    Stress test by condition')
    data=[]
    for kind in KINDS:
        subset=[r for r in records['stress'] if r['kind']==kind]
        a=score(subset);b=score(subset,'direct')
        data.append([kind, b['wrong_accepted'],f"{a['accepted']}/{a['n']}",a['wrong_accepted'],
                    pct(a['accepted_accuracy']),a['review'],a['abstain']])
    table(160,['Condition','Base errors','Accept','Wrong','Acc.','Review','Abstain'],data,
          [54,149,230,292,350,423,483],20)
    para(361,'Only the base errors column uses the single read. The other columns use full checks. Eight synthetic Chennai shop receipts each have eight variants. The variants are paired, so 64 pages do not represent 64 independent purchases. Arithmetic conflicts keep their printed amount as the extraction target.',9.8)
    sec(430,'06    Failure analysis and limits')
    missed=[r for batch in records.values() for r in batch if r['decisions']['verified']['status']=='accept'
            and r['decisions']['verified']['answer']!=r['gold']]
    held=[r for batch in records.values() for r in batch if r['decisions']['verified']['status']!='accept'
          and r['gold'] is not None and r['evidence']['first']==r['gold']]
    if missed:
        r=missed[0]
        example=f"{r['id']} released {amount(r['decisions']['verified']['answer'],r['currency'])}. The reference was "+(amount(r['gold'],r['currency']) if r['gold'] is not None else 'unanswerable')+'.'
    else:
        example='No wrong releases were observed with full checks. The sample size and acceptance rate limit that finding.'
    if held:
        example+=f" {held[0]['id']} withheld a correct first read. {held[0]['decisions']['verified']['reason']}"
    para(452,example,9.8)
    para(510,'Both reads can share a wrong digit or miss a printed instruction. Strict arithmetic can defer good receipts with rounding adjustments or unusual tax layouts. Next, test additional Indian receipt layouts and use a separate crop of the printed amount to investigate disagreements.',9.8)
    sec(578,'07    Reproduction and scope')
    para(600,f"Run python evaluate.py --set all --precision {m['precision']} using the revisions below. The public set is CORD v2 test, limited to one unambiguous, parseable total.total_price. Scored {len(records['cord'])} of {meta['cord_rows']} rows. Excluded {len(skips)} before inference. See cord_excluded.json. No test data was used for training.",9.8)
    text(46,666,"Patram    "+m['model_revision'],9,'Courier')
    text(46,681,'CORD      '+meta['cord_revision'],9,'Courier')
    text(46,698,f"{m['gpu'][:34]}   /   {m['precision']}   /   torch {m['torch']}   /   transformers {m['transformers']}",9,'Helvetica',slate)
    para(722,'Park et al., CORD, 2019. NAVER CLOVA, CC BY 4.0. Indonesian receipts test transfer outside the target INR domain. Figures describe the selected total field, not official whole-document scores. Model by BharatGen, Apache 2.0. Source links and evaluation details are in README.md.',9.2)
    c.showPage();c.save()
    print('Created',p)
