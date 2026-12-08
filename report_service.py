from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.units import mm
ROOT=Path(__file__).resolve().parents[2]; REPORTS=ROOT/'reports'; REPORTS.mkdir(exist_ok=True)
LABELS={'ph':'pH','Hardness':'Hardness','Solids':'Total dissolved solids','Chloramines':'Chloramines','Sulfate':'Sulfate','Conductivity':'Conductivity','Organic_carbon':'Organic carbon','Trihalomethanes':'Trihalomethanes','Turbidity':'Turbidity'}
DISCLAIMER='This report represents a machine learning prediction based on the supplied measurements and training dataset. It is not a certified laboratory test or regulatory drinking-water safety determination. Actual drinking-water safety requires appropriate laboratory testing against applicable standards, including relevant microbiological and chemical requirements.'
def make_report(sample,explanation):
 path=REPORTS/f'{sample.sample_id}.pdf'; styles=getSampleStyleSheet(); styles.add(ParagraphStyle(name='AquaSmall',parent=styles['BodyText'],fontSize=8,leading=12,textColor=colors.HexColor('#526875')))
 story=[Paragraph('<font color="#087f83">AQUAGUARD AI</font>',styles['Title']),Paragraph('INTELLIGENCE FOR SAFER WATER',styles['Italic']),Spacer(1,7*mm),Paragraph('Water Quality Prediction Assessment',styles['Heading1']),Paragraph(f'<b>Sample ID:</b> {sample.sample_id}<br/><b>Analysis timestamp:</b> {sample.created_at.isoformat()}<br/><b>Model:</b> {sample.model_name} · Version {sample.model_version}',styles['BodyText']),Spacer(1,5*mm)]
 result='POTABLE (dataset model classification)' if sample.prediction==1 else 'NON-POTABLE (dataset model classification)'
 story += [Paragraph(f'<b>Predicted result: {result}</b>',styles['Heading2']),Paragraph(f'Predicted-class model score: {sample.score:.1%}. This is a classifier score and must not be interpreted as the probability that this water is safe to drink.',styles['BodyText']),Spacer(1,5*mm),Paragraph('Measured water parameters',styles['Heading2'])]
 rows=[['Parameter','Measured value','Unit']]
 units={'ph':'pH units','Hardness':'mg/L as CaCO3','Solids':'ppm','Chloramines':'mg/L','Sulfate':'mg/L','Conductivity':'μS/cm','Organic_carbon':'mg/L','Trihalomethanes':'μg/L','Turbidity':'NTU'}
 rows += [[LABELS[k],f'{v:.4f}',units[k]] for k,v in sample.measurements.items()]
 t=Table(rows,colWidths=[72*mm,40*mm,45*mm],repeatRows=1); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#103747')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#d2e1e5')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f1f7f8')]),('PADDING',(0,0),(-1,-1),7)])); story += [t,Spacer(1,6*mm),Paragraph('Model explanation',styles['Heading2']),Paragraph(explanation['method'],styles['AquaSmall'])]
 for item in explanation['top_features']:
  story.append(Paragraph(f"<b>{LABELS.get(item['feature'],item['feature'])}:</b> {item['direction']} (local score change {item['contribution']:+.4f} when replaced with the training median).",styles['BodyText']))
 story += [Spacer(1,5*mm),Paragraph('Interpretation and scientific limitations',styles['Heading2']),Paragraph('The classification reflects patterns learned from the supplied dataset only. Local feature sensitivity is not causal evidence. The dataset may not represent the water source being assessed, and the nine measured parameters do not cover every chemical or microbiological hazard.',styles['BodyText']),Spacer(1,4*mm),Paragraph(f'<b>Important disclaimer:</b> {DISCLAIMER}',styles['AquaSmall'])]
 def footer(canvas,doc):
  canvas.saveState(); canvas.setStrokeColor(colors.HexColor('#d2e1e5')); canvas.line(18*mm,15*mm,192*mm,15*mm); canvas.setFont('Helvetica',8); canvas.setFillColor(colors.HexColor('#627984')); canvas.drawString(18*mm,10*mm,'AquaGuard AI · Preliminary machine-learning assessment'); canvas.drawRightString(192*mm,10*mm,f'Page {doc.page}'); canvas.restoreState()
 SimpleDocTemplate(str(path),pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=17*mm,bottomMargin=22*mm,title=f'AquaGuard {sample.sample_id}',author='AquaGuard AI').build(story,onFirstPage=footer,onLaterPages=footer)
 return path
