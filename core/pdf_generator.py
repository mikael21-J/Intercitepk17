from django.http import HttpResponse
from django.views.decorators.http import require_http_methods
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from datetime import datetime


@require_http_methods(["GET"])
def download_regulations_pdf(request):
    """Génère et envoie le PDF des règlements"""
    
    # Créer une réponse HTTP avec le type MIME PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="Reglement_Intercite_PK17.pdf"'
    
    # Créer le document PDF
    doc = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=1*cm,
        leftMargin=1*cm,
        topMargin=1.5*cm,
        bottomMargin=1.5*cm,
        title='Règlement Intercité de PK17'
    )
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#13ec13'),
        spaceAfter=10,
        alignment=1  # Center
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#13ec13'),
        spaceAfter=6,
        spaceBefore=6
    )
    
    # Contenu du document
    elements = []
    
    # Titre
    elements.append(Spacer(1, 0.5*cm))
    elements.append(Paragraph("INTERCITÉ DE PK17", title_style))
    elements.append(Paragraph("Règlement Officiel du Tournoi", styles['Heading2']))
    elements.append(Paragraph(f"Édition {datetime.now().year}", styles['Normal']))
    elements.append(Spacer(1, 0.5*cm))
    
    # Section 1: Format
    elements.append(Paragraph("1. FORMAT DE LA COMPÉTITION", heading_style))
    format_text = """
    <b>Nombre d'équipes :</b> 20 équipes<br/>
    <b>Phase de groupes :</b> 4 groupes de 5 équipes chacun<br/>
    <b>Qualification :</b> Les 4 premiers de chaque groupe accèdent aux huitièmes de finale<br/>
    <b>Phase finale :</b> Élimination directe (8èmes, quarts, demi-finales et finale)<br/>
    """
    elements.append(Paragraph(format_text, styles['Normal']))
    elements.append(Spacer(1, 0.3*cm))
    
    # Section 2: Système de points
    elements.append(Paragraph("2. SYSTÈME DE POINTS", heading_style))
    elements.append(Paragraph(
        "<b>Victoire :</b> 3 points<br/><b>Nul :</b> 1 point<br/><b>Défaite :</b> 0 point",
        styles['Normal']
    ))
    elements.append(Spacer(1, 0.3*cm))
    
    # Critères de départage
    elements.append(Paragraph("Critères de Départage :", styles['Heading3']))
    tiebreak_data = [
        ['Rang', 'Critère'],
        ['1', 'Différence de buts générale'],
        ['2', 'Nombre total de buts marqués'],
        ['3', 'Résultat de la confrontation directe'],
        ['4', 'Fair-play (Nombre de cartons reçus)'],
    ]
    tiebreak_table = Table(tiebreak_data, colWidths=[2*cm, 10*cm])
    tiebreak_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#13ec13')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
    ]))
    elements.append(tiebreak_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Section 3: Phase de groupes
    elements.append(Paragraph("3. PHASE DE GROUPES", heading_style))
    elements.append(Paragraph(
        "• Chaque équipe joue contre les 4 autres équipes de son groupe<br/>"
        "• Tous les matchs sont joués à une seule reprise<br/>"
        "• Les matchs de groupes déterminent le seeding pour la phase éliminatoire<br/>"
        "• Les 4 premiers de chaque groupe se qualifient pour les 8èmes de finale",
        styles['Normal']
    ))
    elements.append(Spacer(1, 0.3*cm))
    
    # Section 4: Phase éliminatoire
    elements.append(Paragraph("4. PHASE ÉLIMINATOIRE", heading_style))
    elements.append(Paragraph(
        "<b>8èmes de finale :</b> 1er groupe A vs 2ème groupe B, etc.<br/>"
        "<b>Format :</b> Matchs aller/retour pour les 8èmes<br/>"
        "<b>Quarts de finale et au-delà :</b> Match unique en cas d'élimination directe<br/>"
        "<b>Prolongation et tirs au but :</b> En cas d'égalité à la fin d'un match",
        styles['Normal']
    ))
    elements.append(Spacer(1, 0.3*cm))
    
    # Section 5: Durée des matchs
    elements.append(Paragraph("5. DURÉE DES MATCHS", heading_style))
    elements.append(Paragraph(
        "<b>Phase de groupes :</b> 2 x 45 minutes<br/>"
        "<b>Phase éliminatoire :</b> 2 x 45 minutes (+ prolongation si nécessaire)<br/>"
        "<b>Pause mi-temps :</b> 15 minutes",
        styles['Normal']
    ))
    elements.append(Spacer(1, 0.3*cm))
    
    # Section 6: Disciplinaire
    elements.append(Paragraph("6. RÈGLES DISCIPLINAIRES", heading_style))
    elements.append(Paragraph(
        "<b>Carton jaune :</b> Avertissement (2 cartons jaunes = exclusion)<br/>"
        "<b>Carton rouge :</b> Exclusion immédiate du match<br/>"
        "<b>Suspension :</b> Exclusion du(des) match(s) suivant(s) selon la gravité<br/>"
        "<b>Comportement antisportif :</b> Amende et/ou suspension",
        styles['Normal']
    ))
    elements.append(Spacer(1, 0.3*cm))
    
    # Section 7: Fair-play
    elements.append(Paragraph("7. PRINCIPES DE FAIR-PLAY", heading_style))
    elements.append(Paragraph(
        "• Le respect des règles et de l'adversaire est primordial<br/>"
        "• Toute forme de violence ou de discrimination est interdite<br/>"
        "• Les équipes doivent se saluer avant et après chaque match<br/>"
        "• Les joueurs doivent respecter les décisions arbitrales<br/>"
        "• L'esprit sportif doit prévaloir en toutes circonstances",
        styles['Normal']
    ))
    elements.append(Spacer(1, 0.5*cm))
    
    # Pied de page
    elements.append(PageBreak())
    elements.append(Spacer(1, 1*cm))
    elements.append(Paragraph(
        f"<i>Document généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}</i><br/>"
        "<i>Pour plus d'informations : intercitepk17@gmail.com</i>",
        styles['Normal']
    ))
    
    # Build le document
    doc.build(elements)
    
    return response


@require_http_methods(["GET"])
def download_registration_policy_pdf(request):
    """Genere et envoie le PDF de la procedure d'inscription."""
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="Procedure_Inscription_Intercite_PK17.pdf"'

    doc = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=1 * cm,
        leftMargin=1 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        title="Procedure d'inscription Intercite de PK17"
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'RegistrationTitle',
        parent=styles['Heading1'],
        fontSize=22,
        textColor=colors.HexColor('#13ec13'),
        spaceAfter=10,
        alignment=1
    )
    heading_style = ParagraphStyle(
        'RegistrationHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#13ec13'),
        spaceAfter=6,
        spaceBefore=8
    )

    elements = []
    elements.append(Spacer(1, 0.5 * cm))
    elements.append(Paragraph("INTERCITE DE PK17", title_style))
    elements.append(Paragraph("Procedure d'inscription des equipes", styles['Heading2']))
    elements.append(Paragraph(f"Edition {datetime.now().year}", styles['Normal']))
    elements.append(Spacer(1, 0.5 * cm))

    elements.append(Paragraph("1. CONDITIONS GENERALES", heading_style))
    elements.append(Paragraph(
        "Chaque equipe engagee doit respecter l'esprit du tournoi, les decisions d'organisation et les regles de fair-play appliquees pendant toute la competition.<br/>"
        "Une equipe doit presenter un groupe stable, discipline et disponible pour honorer l'ensemble de ses rencontres aux dates programmees.",
        styles['Normal']
    ))
    elements.append(Spacer(1, 0.3 * cm))

    elements.append(Paragraph("2. EFFECTIF ET EQUIPEMENT", heading_style))
    elements.append(Paragraph(
        "Une equipe peut enregistrer jusqu'a 15 joueurs.<br/>"
        "La liste des joueurs doit etre communiquee avant validation finale de l'inscription.<br/>"
        "Le responsable de l'equipe doit rester joignable pendant toute la competition.<br/>"
        "Les joueurs d'une meme equipe doivent disposer de maillots uniformes.<br/>"
        "Godasse ou training obligatoire pour tout athlete present sur le terrain.",
        styles['Normal']
    ))
    elements.append(Spacer(1, 0.3 * cm))

    elements.append(Paragraph("3. INFORMATIONS A FOURNIR", heading_style))
    elements.append(Paragraph(
        "Nom de l'equipe et quartier ou ville de representation.<br/>"
        "Nom du coach ou du responsable principal.<br/>"
        "Contact telephonique ou WhatsApp actif.<br/>"
        "Logo de l'equipe si disponible.<br/>"
        "Liste des joueurs avec leurs noms complets et numeros.",
        styles['Normal']
    ))
    elements.append(Spacer(1, 0.3 * cm))

    elements.append(Paragraph("4. CONTACTS WHATSAPP", heading_style))
    elements.append(Paragraph(
        "La procedure d'inscription se fait via WhatsApp avec l'un des deux numeros suivants :<br/>"
        "<b>687627884</b><br/>"
        "<b>698324589</b>",
        styles['Normal']
    ))
    elements.append(Spacer(1, 0.3 * cm))

    elements.append(Paragraph("5. PAIEMENT", heading_style))
    elements.append(Paragraph(
        "Les inscriptions se font uniquement en ligne a travers Orange Money et Mobile Money.<br/>"
        "Le paiement en espece pour l'inscription n'est pas accepte afin d'eviter les arnaques.",
        styles['Normal']
    ))
    elements.append(Spacer(1, 0.5 * cm))

    elements.append(Paragraph(
        f"<i>Document genere le {datetime.now().strftime('%d/%m/%Y a %H:%M')}</i>",
        styles['Normal']
    ))

    doc.build(elements)
    return response
