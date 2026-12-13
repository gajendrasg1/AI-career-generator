from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from xml.sax.saxutils import escape

def make_pdf(profile,result):
    buf=BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=16*mm,bottomMargin=16*mm)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Hero",parent=styles["Title"],alignment=TA_CENTER,textColor=colors.HexColor("#243b67"),spaceAfter=8))
    styles.add(ParagraphStyle(name="Section",parent=styles["Heading2"],textColor=colors.HexColor("#315b9a"),spaceBefore=12,spaceAfter=6))
    story=[Paragraph("PERSONALIZED CAREER REPORT",styles["Hero"]),Paragraph(escape(profile["name"]),styles["Heading2"]),
           Paragraph(f"Target role: {escape(profile['goal'])} | Level: {escape(profile['level'])}",styles["Normal"]),Spacer(1,10)]
    def p(t,s="BodyText"):return Paragraph(escape(str(t)).replace("\n","<br/>"),styles[s])
    story += [p("Professional summary","Section"),p(result.get("professional_summary","")),p("Skill-gap report","Section")]
    for g in result.get("skill_gaps",[]):
        story.append(KeepTogether([p(f"{g.get('skill','')} — {g.get('priority','')} priority","Heading3"),p(g.get("why_it_matters","")),p("Evidence idea: "+g.get("evidence",""))]))
    story += [p("Learning roadmap","Section")]
    for r in result.get("learning_roadmap",[]):
        story += [p(f"{r.get('stage','')} ({r.get('duration','')})","Heading3"),p(r.get("focus","")),p(r.get("resources",""))]
    story += [p("Interview preparation","Section")]
    for i,q in enumerate(result.get("interview_questions",[]),1):
        story += [p(f"{i}. {q.get('question','')}","Heading3"),p(q.get("answer_guidance",""))]
    story += [p("Resume-ready content","Section"),p(result.get("resume_content",""))]
    doc.build(story); return buf.getvalue()
