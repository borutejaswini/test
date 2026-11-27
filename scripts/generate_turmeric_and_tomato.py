import sys
import shutil
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

ROOT = Path(r"C:\Users\Harsha\OneDrive\Desktop\sdcproject\telugubridge")
KB_DIR = ROOT / "knowledge_base"
DESKTOP_DIR = Path(r"C:\Users\Harsha\OneDrive\Desktop")
ARTIFACT_DIR = Path(r"C:\Users\Harsha\.gemini\antigravity\brain\b88cbe32-5e06-46b3-b3b5-4d3de0741b89")

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, total_pages):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor('#6b7280'))
        
        # Header (pages after first)
        if self._pageNumber > 1:
            self.drawString(40, 755, "Agricultural Extension Advisory Compendium -- Verified University Standard")
            self.setStrokeColor(colors.HexColor('#d1d5db'))
            self.setLineWidth(0.5)
            self.line(40, 750, 572, 750)
            
        # Footer
        self.setStrokeColor(colors.HexColor('#d1d5db'))
        self.setLineWidth(0.5)
        self.line(40, 45, 572, 45)
        self.drawString(40, 32, "Department of Agronomy & Crop Protection -- Authoritative Decision Support")
        page_str = f"Page {self._pageNumber} of {total_pages}"
        self.drawRightString(572, 32, page_str)
        self.restoreState()

def build_pdf(filename: str, doc_title: str, subtitle: str, pages_content: list[list]):
    pdf_path = KB_DIR / filename
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        rightMargin=40, leftMargin=40,
        topMargin=54, bottomMargin=54
    )
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#1b4332'),
        spaceAfter=4,
        fontName='Helvetica-Bold'
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontSize=10,
        leading=13,
        textColor=colors.HexColor('#2d6a4f'),
        fontName='Helvetica-Oblique',
        spaceAfter=10
    )
    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Heading2'],
        fontSize=12,
        leading=15,
        textColor=colors.HexColor('#1b4332'),
        fontName='Helvetica-Bold',
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    )
    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['BodyText'],
        fontSize=9.0,
        leading=13.0,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=5
    )
    bullet_style = ParagraphStyle(
        'BulletText',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=12.5,
        textColor=colors.HexColor('#1f2937'),
        leftIndent=14,
        spaceAfter=4
    )

    story = []
    
    for page_idx, page_items in enumerate(pages_content):
        if page_idx > 0:
            story.append(PageBreak())
        else:
            story.append(Paragraph(doc_title, title_style))
            story.append(Paragraph(subtitle, subtitle_style))
            story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#2d6a4f'), spaceAfter=10))

        for item in page_items:
            if isinstance(item, tuple):
                kind, val = item
                if kind == "h1":
                    story.append(Paragraph(val, h1_style))
                elif kind == "p":
                    story.append(Paragraph(val, body_style))
                elif kind == "bullet":
                    story.append(Paragraph(f"&bull; {val}", bullet_style))
                elif kind == "spacer":
                    story.append(Spacer(1, val))
            elif isinstance(item, list):
                # Table
                formatted_table_data = []
                for row_idx, row in enumerate(item):
                    formatted_row = []
                    for cell in row:
                        if row_idx == 0:
                            p = Paragraph(f"<b>{cell}</b>", ParagraphStyle('TH', parent=styles['Normal'], fontSize=8.0, leading=10, textColor=colors.HexColor('#1b4332')))
                        else:
                            p = Paragraph(str(cell), ParagraphStyle('TD', parent=styles['Normal'], fontSize=7.5, leading=10, textColor=colors.HexColor('#1f2937')))
                        formatted_row.append(p)
                    formatted_table_data.append(formatted_row)

                col_widths = [140, 392] if len(item[0]) == 2 else [110, 150, 272]
                t = Table(formatted_table_data, colWidths=col_widths)
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#e8f5e9')),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 3),
                    ('TOPPADDING', (0,0), (-1,-1), 3),
                    ('LEFTPADDING', (0,0), (-1,-1), 5),
                    ('RIGHTPADDING', (0,0), (-1,-1), 5),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#c8e6c9')),
                    ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ]))
                story.append(Spacer(1, 3))
                story.append(t)
                story.append(Spacer(1, 4))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Generated {filename} successfully ({len(pages_content)} pages planned).")

    # Copy to Desktop and Artifact dir
    for dest in [DESKTOP_DIR / filename, ARTIFACT_DIR / filename]:
        try:
            shutil.copy2(pdf_path, dest)
            print(f"  Copied to {dest}")
        except Exception as e:
            print(f"  Could not copy to {dest}: {e}")

# ==============================================================================
# TURMERIC (10 PAGES)
# ==============================================================================
turmeric_pages = [
    # Page 1
    [
        ("h1", "1. Turmeric Crop Context & Propagation Overview"),
        ("p", "Turmeric (Curcuma longa) is an essential rhizomatous spice and cash crop cultivated extensively across Telangana (Nizamabad, Jagtial, Nirmal, and Warangal districts) and southern India. Propagated mainly from mother and finger rhizomes, healthy vegetative seed selection forms the bedrock of productive yield. Disease management directly affects not only plant vigor and photosynthetic leaf area during vegetative growth, but fundamentally governs rhizome yield, seed-rhizome quality, post-harvest curing efficiency, curcumin content, and dry-storage storability."),
        ("p", "Distinct categorization between soil-borne rhizome infections and foliar blotch/spot complexes is vital because symptoms frequently overlap yet require diametrically opposite interventions."),
        ("bullet", "Propagation: Healthy mother rhizomes (50-60 g) or primary finger rhizomes (30-40 g) free from cuts, scales, and discolouration."),
        ("bullet", "Soil Requirements: Well-drained friable sandy loam, red loamy, or clay loam soils with high organic matter (pH 6.5-7.5). Susceptible to waterlogging."),
        ("bullet", "Seed Rate: 2,000 to 2,500 kg of fresh rhizomes per hectare (800 to 1,000 kg/acre)."),
        ("spacer", 8),
        [
            ["Parameter", "Prescribed Extension Standard"],
            ["Planting Season", "Kharif: May to June with the onset of pre-monsoon showers."],
            ["Land Preparation", "Plough 4-5 times to fine tilth; prepare raised beds of 1.2 m width, 30 cm height."],
            ["Basal Manuring", "Well-decomposed Farmyard Manure (FYM) @ 25 t/ha or vermicompost @ 5 t/ha."],
            ["Critical Vulnerability", "Water stagnation triggers rapid Pythium / Rhizoctonia rhizome rot outbreaks."]
        ]
    ],
    # Page 2
    [
        ("h1", "2. Rhizome Rot: Symptoms, Field Recognition & Diagnostics"),
        ("p", "Rhizome rot (also termed soft rot) caused by a fungal-bacterial complex involving Pythium aphanidermatum, Pythium graminicolum, Rhizoctonia solani, and secondary Ralstonia/Fusarium species is the most catastrophic disease in turmeric cultivation. ICAR-Indian Institute of Spices Research (IISR) and PJTSAU extension guidelines stress that symptom-only visual inspection can be deceiving because above-ground foliar drying mimics severe drought stress or nutrient exhaustion."),
        ("h1", "Field Inspection & Symptom Recognition"),
        ("bullet", "Early Foliar Warning: Progressive yellowing starting from lower leaves, advancing upwards along leaf margins and central veins."),
        ("bullet", "Pseudostem Collar Collapse: Water-soaked, brown-black lesions at the collar region (base of pseudostem); infected shoots pull out easily from the underground root clump with minimal force, emitting a foul decaying odour."),
        ("bullet", "Rhizome Decay: Internal tissues of mother and finger rhizomes turn soft, water-soaked, spongy, and necrotic, eventually disintegrating into a putrid decaying mass leaving only fibrous remnants."),
        ("bullet", "Spatial Spread: Infection begins characteristically in low-lying, poorly drained patches and follows field irrigation flow direction rapidly across furrows."),
        ("spacer", 6),
        [
            ["Diagnostic Step", "Standard Operational Procedure"],
            ["Field Inspection", "Examine foliage, root collar, and dig out sample rhizomes from patch margins."],
            ["Outbreak Record", "Document date first observed, previous 7-day rainfall, drainage slope, seed source."],
            ["Escalation Trigger", "Expanding wilting patches or soft rot > 5% requires immediate extension escalation."],
            ["Sanitation Rule", "Strictly isolate affected patches; do not move soil, tools, or run-off water into healthy beds."]
        ]
    ],
    # Page 3
    [
        ("h1", "3. Rhizome Rot: Published Chemical and Biological Findings"),
        ("p", "The ICAR-Indian Institute of Spices Research (IISR) compendium and extensive multi-season field evaluations across state agricultural universities provide rigorous chemical and biological control protocols for pre-planting seed treatment and bed drenching."),
        ("h1", "ICAR-IISR Pre-Planting Rhizome Treatment"),
        ("p", "Pre-planting rhizome immersion provides an indispensable barrier against primary seed-borne inoculum. Treat selected seed rhizomes for exactly 30 minutes in an aqueous fungicidal solution before planting:"),
        ("bullet", "Mancozeb 75% WP @ 0.3% (3 g per litre of water) for 30 minutes, OR"),
        ("bullet", "Copper Oxychloride 50% WP @ 0.25% (2.5 g per litre of water) for 30 minutes, OR"),
        ("bullet", "Metalaxyl 8% + Mancozeb 64% WP @ 0.125% (1.25 g per litre of water) for 30 minutes."),
        ("p", "Shade-dry the treated rhizomes for 12 to 24 hours prior to sowing on raised beds."),
        ("h1", "Curative Standing Crop Bed Drenching"),
        ("p", "At the very first manifestation of leaf yellowing or basal softening, drench the soil around the pseudostem clumps thoroughly:"),
        ("bullet", "Metalaxyl 8% + Mancozeb 64% WP @ 1.25 g per litre of water (0.125% concentration)."),
        ("bullet", "Copper Oxychloride 50% WP @ 2.5 g per litre of water (0.25% concentration)."),
        ("bullet", "Apply 3 to 5 litres of spray solution per square metre (or 200-300 ml per plant clump) ensuring saturated penetration into the rhizome root zone."),
        ("spacer", 6),
        [
            ["Intervention Stage", "Formulation & Active Ingredient", "Exact Dose & Treatment Mode"],
            ["Seed Rhizome Dip", "Mancozeb 75% WP", "3.0 g/L (0.3%) soak rhizomes for 30 min"],
            ["Seed Rhizome Dip", "Metalaxyl 8% + Mancozeb 64% WP", "1.25 g/L (0.125%) soak rhizomes for 30 min"],
            ["Standing Crop Drench", "Metalaxyl 8% + Mancozeb 64% WP", "1.25 g/L (0.125%) drench root zone @ 3-5 L/m2"],
            ["Standing Crop Drench", "Copper Oxychloride 50% WP", "2.5 g/L (0.25%) drench bed root zone thoroughly"]
        ]
    ],
    # Page 4
    [
        ("h1", "4. Integrated Biological Disease Management (IDM) for Rhizome Rot"),
        ("p", "Published field research demonstrates that chemical drenching alone cannot overcome persistent soil-borne rhizome rot without bioagents and organic amendments."),
        ("h1", "ANGRAU / PJTSAU Integrated Research (Bharathi & Sudhakar, 2011)"),
        ("p", "In experimental trials conducted in Andhra Pradesh / Telangana regions, integrated disease management utilizing beneficial bioagents achieved significant suppression of rhizome rot, lowering disease index from 48% (untreated control) down to 25%:"),
        ("bullet", "Soil application of Farmyard Manure (FYM) @ 2.5 tonnes/ha enriched with Trichoderma viride @ 5 kg/ha plus Neem Cake @ 200 kg/ha (0.2 t/ha)."),
        ("bullet", "A supplementary Metalaxyl 1.5% + Neem Cake combination also documented robust pathogen suppression."),
        ("h1", "Odisha Multi-Season Bioagent Evaluations (Behera et al., 2018-2021)"),
        ("p", "A multi-year investigation evaluated liquid biological formulations across three consecutive seasons, establishing rhizome treatment for 30 minutes combined with two basal soil drenches at 45 and 90 days after sowing:"),
        ("bullet", "Liquid Trichoderma viride formulation @ 5 ml per litre of water achieved the lowest disease intensity (8.94% vs 42.1% in control)."),
        ("bullet", "Recorded fresh rhizome yield of 21.06 t/ha and a high benefit-cost ratio of 1.72:1."),
        ("spacer", 6),
        [
            ["Bioagent / Organic Amendment", "Application Timing & Technique", "Target Dosage per Hectare / Acre"],
            ["Trichoderma viride 1% WP (Powder)", "Basal soil application mixed with FYM", "5 kg/ha (2 kg/acre) incubated in 500 kg FYM"],
            ["Trichoderma viride Liquid Formulation", "Rhizome dip (30 min) + drench at 45 & 90 DAS", "5 ml/L water (soak seed & drench standing crop)"],
            ["Neem Cake (De-oiled cake)", "Basal broadcast during last ploughing", "200 to 250 kg/ha (100 kg/acre) incorporated in beds"],
            ["Pseudomonas fluorescens 1% WP", "Foliar & soil application for root protection", "5 g/L water or 2.5 kg/ha in 250 kg moist compost"]
        ]
    ],
    # Page 5
    [
        ("h1", "5. Foliar Diseases: Leaf Spot vs. Leaf Blotch Identification"),
        ("p", "Foliar diseases destroy the photosynthesizing canopy, prematurely halting rhizome bulking and reducing fresh yield by 20 to 50%. In southern India, two primary fungal pathogens predominate and must be accurately distinguished:"),
        ("h1", "Leaf Spot (Colletotrichum capsici / Colletotrichum curcumae)"),
        ("bullet", "Symptom Morphology: Elliptical to oblong necrotic spots on both leaf surfaces, typically with greyish-white centres and dark brown to reddish-purple margins."),
        ("bullet", "Characteristic Sign: Numerous tiny black concentric dots (fungal acervuli) develop in the centre of mature spots like miniature targets."),
        ("bullet", "Impact: Lesions coalesce rapidly, causing large blighted zones, leaf tearing, premature desiccation, and complete canopy collapse."),
        ("h1", "Leaf Blotch (Taphrina maculans)"),
        ("bullet", "Symptom Morphology: Characterized by numerous small, reddish-brown to dark golden-yellow spots that appear initially on the upper leaf surface."),
        ("bullet", "Progressive Fusion: Spots measure 1 to 2 mm initially but multiply profusely by hundreds, turning the entire leaf dirty brownish-yellow."),
        ("bullet", "Leaves curl at the edges, dry out leathery, and exhibit a burnt or scorched appearance under humid cloudy conditions."),
        ("spacer", 6),
        [
            ["Diagnostic Feature", "Colletotrichum Leaf Spot", "Taphrina Leaf Blotch"],
            ["Lesion Shape & Colour", "Large elliptical spots, grey centre with dark brown margin", "Small (1-2 mm) golden-yellow to dark brown spots"],
            ["Fungal Structures", "Black concentric dots (acervuli) visible in spot centres", "Dense crust-like brownish blotches without acervuli rings"],
            ["Weather Preference", "High temperature (28-32 C) with warm rains and humidity", "Moderate temperature (22-26 C) with prolonged dampness"],
            ["Canopy Position", "Spreads from mid-canopy leaves upwards", "Begins on mature lower foliage and covers whole lamina"]
        ]
    ],
    # Page 6
    [
        ("h1", "6. Published Fungicide Efficacy Trials for Foliar Diseases"),
        ("p", "Extensive peer-reviewed agronomic trials document the comparative efficacy of triazoles, strobilurins, and ready-mix formulations for turmeric foliar diseases."),
        ("h1", "Adipathi et al. Efficacy Trials (Indian Journal of Plant Protection)"),
        ("p", "Laboratory and field evaluations investigated systemic and translaminar fungicides against Colletotrichum leaf spot:"),
        ("bullet", "Propiconazole 25% EC / SC and Tebuconazole 50% + Trifloxystrobin 25% WG demonstrated complete in vitro mycelial inhibition at 10 micrograms/ml."),
        ("bullet", "Field trials: Two sprays of Propiconazole 25% EC @ 1.0 ml/L at 15-day intervals recorded the lowest disease index of 13.5% (vs 57.5% in control)."),
        ("bullet", "Tebuconazole 50% + Trifloxystrobin 25% WG @ 1.0 g/L recorded disease index of 14.3% (vs 53.5% in control)."),
        ("bullet", "Fresh rhizome yields reached 28.8 t/ha (propiconazole) and 25.4 t/ha (tebuconazole+trifloxystrobin) compared with 17.5-19.8 t/ha in untreated plots."),
        ("h1", "Gohel, Mistry, Rathava & Dhaduk (Indian Phytopathology, 2021)"),
        ("p", "Multi-year trials at Anand Agricultural University evaluated combination ready-mix fungicides against concurrent leaf blotch and leaf spot outbreaks:"),
        ("bullet", "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L (0.030% spray concentration) with non-ionic sticker @ 0.1% (1.0 ml/L) was most effective."),
        ("bullet", "First spray applied at disease onset (~90 DAS), followed by two sprays at 15-day intervals."),
        ("bullet", "Recorded lowest pooled leaf blotch (22.78%), leaf spot (12.78%), and peak rhizome yield of 46.69 t/ha (vs 30.93 t/ha in control)."),
        ("spacer", 6),
        [
            ["Fungicide Formulation", "Application Rate", "Target Foliar Disease", "Spray Timing & Interval"],
            ["Azoxystrobin 18.2% + Difenoconazole 11.4% SC", "1.0 ml/L + 1 ml sticker", "Leaf Spot & Leaf Blotch", "At first symptom, 2 sprays @ 15 days"],
            ["Tebuconazole 50% + Trifloxystrobin 25% WG", "1.0 g/L", "Colletotrichum Leaf Spot", "At onset, 2 sprays @ 14-15 day interval"],
            ["Propiconazole 25% EC", "1.0 ml/L", "Leaf Spot & Blotch", "Initiate at disease appearance; max 2 sprays"],
            ["Carbendazim 12% + Mancozeb 63% WP", "2.0 g/L", "Broad-Spectrum Foliar Spot", "Prophylactic or early curative @ 12-14 days"]
        ]
    ],
    # Page 7
    [
        ("h1", "7. Telangana-Region Station Research & Historical Protocols"),
        ("p", "Field trials conducted specifically at Telangana horticultural research stations provide regionally calibrated disease management data."),
        ("h1", "HRS Jagtial & TRS Kammarpally Research (Rao & Kumar)"),
        ("p", "Field experiments at the Horticultural Research Station (HRS), Jagtial, and Turmeric Research Station (TRS), Kammarpally (Northern Telangana Zone) systematically tested chemical regimens against Taphrina maculans leaf blotch:"),
        ("bullet", "Tested propiconazole 0.1%, hexaconazole 0.1%, tricyclazole 0.1%, and carbendazim 12% + mancozeb 63% WP @ 0.1% (1 g/L) for rhizome dipping and foliar sprays at 45 and 90 DAS."),
        ("bullet", "Rhizome treatment coupled with two foliar applications of Carbendazim + Mancozeb @ 0.1% (1.0 g/L) reduced leaf blotch incidence to 16.13% and increased fresh rhizome yield to 18.30 t/ha."),
        ("bullet", "Propiconazole 25% EC @ 1.0 ml/L served as the top-performing triazole alternative."),
        ("h1", "Regional Extension Guidelines (PJTSAU / SKLTSHU)"),
        ("p", "The regional university package of practices emphasizes scheduled protection during the humid monsoon months (August to October):"),
        ("bullet", "First spray: 60-70 days after planting with Mancozeb 75% WP @ 2.5 g/L or Copper Oxychloride @ 2.5 g/L."),
        ("bullet", "Second spray: 15-20 days later with Propiconazole 25% EC @ 1.0 ml/L or Azoxystrobin + Difenoconazole @ 1.0 ml/L."),
        ("bullet", "Always mix agricultural-grade wetting agent/sticker (e.g., Sandovit, Apsa-80) @ 0.5-1.0 ml/L to overcome waxy turmeric leaf cuticle."),
        ("spacer", 6),
        [
            ["Station / Source", "Key Finding / Validated Package", "Regional Recommendation (Telangana)"],
            ["HRS Jagtial / TRS Kammarpally", "Rhizome dip + sprays at 45 & 90 DAS with Carbendazim+Mancozeb", "Essential for North Telangana black & red soils"],
            ["Bandyopadhyay & Khalko (2014)", "Carbendazim + Mancozeb (0.1%) gave lowest blotch index (18.0)", "Reliable baseline protective broad-spectrum fungicide"],
            ["Adipathi et al. (TNAU/ICAR)", "Propiconazole 1 ml/L & Tebuconazole+Trifloxystrobin 1 g/L", "High-potency systemic cure when spot index > 15%"]
        ]
    ],
    # Page 8
    [
        ("h1", "8. Nematodes & Rhizome Damage Interactions"),
        ("p", "Plant parasitic nematodes severely exacerbate rhizome rot incidence by inflicting root lesions that facilitate entry of Pythium and Ralstonia pathogens. The ICAR turmeric compendium categorizes three primary nematode genera in turmeric:"),
        ("bullet", "Root-Knot Nematode (Meloidogyne incognita / Meloidogyne javanica): Produces visible galls/knots on roots, root stunting, foliage chlorosis, and marginal leaf scorching."),
        ("bullet", "Burrowing Nematode (Radopholus similis): Creates dark reddish-brown lesions throughout cortical tissues of roots and underground rhizomes."),
        ("bullet", "Root-Lesion Nematode (Pratylenchus coffeae): Causes extensive root necrosis, tillering failure, and water-soaked brown patches across rhizome surface."),
        ("h1", "Integrated Nematode Management Recommendations"),
        ("bullet", "Crop Rotation: Never rotate turmeric after banana, ginger, tomato, brinjal, or chilli. Rotate with maize, marigold, or green manure (sunn hemp)."),
        ("bullet", "Trap Cropping: Plant French Marigold (Tagetes patula) as an intercrop (1 row after every 4-5 rows of turmeric) or border crop; root exudates exhibit high nematicidal toxicity."),
        ("bullet", "Neem Cake Application: Incorporate enriched neem cake @ 150 to 200 kg per hectare in planting furrows."),
        ("bullet", "Biocontrol Bio-nematicide: Apply Pochonia chlamydosporia (nematode egg parasite) @ 20 g per bed (or 2.5 kg/ha mixed in FYM) at sowing."),
        ("spacer", 6),
        [
            ["Nematode Pest", "Diagnostic Damage Symptoms", "Integrated Management Measures"],
            ["Meloidogyne incognita (Root-knot)", "Root galling, foliar stunting, yellowing, poor tillering", "Neem cake 200 kg/ha + Pochonia chlamydosporia 2.5 kg/ha"],
            ["Radopholus similis (Burrowing)", "Extensive root cortex rot, premature plant collapse", "Marigold border intercrop + avoidance of banana rotation"],
            ["Pratylenchus coffeae (Lesion)", "Root necrosis, lesions facilitating Pythium rhizome rot", "Pre-plant hot water treatment (45-50 C for 10 min) + bioagents"]
        ]
    ],
    # Page 9
    [
        ("h1", "9. Insect Pests: Rhizome Scale, Thrips & Concentration Rules"),
        ("p", "In addition to pathogens, specialized insect pests compromise seed viability, vegetative canopy growth, and storability:"),
        ("h1", "Rhizome Scale (Aspidiella hartii)"),
        ("bullet", "Damage: Infests rhizomes in field and storage. Minute brownish-white encrustations suck sap from buds; rhizomes shrivel, turn light weight, bud eyes dry up, and germination fails entirely."),
        ("bullet", "Management: Inspect seed rhizomes rigorously before storage and planting. Dip infested rhizomes in Quinalphos 25% EC @ 1.5 ml/L or Chlorpyrifos 20% EC @ 2.0 ml/L for 15 minutes; dry in shade before storing in sand-layered pits."),
        ("h1", "Turmeric Thrips (Panchaetothrips indicus)"),
        ("bullet", "Damage: Nymphs and adults lacerate tender foliage and suck sap, resulting in leaves rolling inwards along margins, white streaks, silvery sheen, and drying of leaf tips."),
        ("bullet", "Management: Spray Dimethoate 30% EC @ 1.7 ml/L or Acephate 75% SP @ 1.0 g/L or Spinosad 45% SC @ 0.3 ml/L upon observing leaf curling."),
        ("h1", "Understanding Chemical Concentrations & Safety Guidelines"),
        ("bullet", "Formulation Strength vs Spray Concentration: 25% SC indicates 250 g active ingredient per kg/litre. A 0.1% spray concentration represents 1 ml or 1 g product per 1 litre water."),
        ("bullet", "Strict Label Observance: Always verify Central Insecticides Board & Registration Committee (CIB&RC) registration for turmeric before commercial application."),
        ("spacer", 6),
        [
            ["Target Pest / Disease", "Recommended Chemical", "Commercial Rate", "Pre-Harvest Interval (PHI)"],
            ["Rhizome Scale", "Quinalphos 25% EC", "1.5 ml/L (seed dip)", "Not applicable (seed dip)"],
            ["Turmeric Thrips", "Dimethoate 30% EC", "1.7 ml/L foliar spray", "21 days"],
            ["Leaf Spot & Blotch", "Azoxystrobin + Difenoconazole", "1.0 ml/L foliar spray", "28 days"],
            ["Rhizome Rot Drench", "Metalaxyl 8% + Mancozeb 64%", "1.25 g/L bed drench", "30 days"]
        ]
    ],
    # Page 10
    [
        ("h1", "10. Harvest, Curing, Post-Harvest Hygiene & Seed Storage"),
        ("p", "Post-harvest hygiene represents an integral extension of field disease control. Damaged, wounded, or diseased rhizomes rapidly deteriorate during curing, boiling, drying, and pit storage, destroying market value and spreading inoculum."),
        ("h1", "Harvest Maturity & Lifting Technique"),
        ("bullet", "Maturity Indicators: Crop reaches maturity in 7 to 9 months depending on variety (Short duration: Duggirala, Sugandham 7-8 mo; Medium: PTS-10, BSR-1 8-9 mo; Long: Roma, Suranjana 9 mo). Leaves turn distinctly yellow, dry, and lodge completely to the ground."),
        ("bullet", "Lifting Care: Dig rhizome clumps carefully with a spade or tractor-drawn lifter without cutting, nicking, or bruising mother and finger rhizomes. Wounds serve as entry ports for storage rot (Fusarium / Aspergillus)."),
        ("h1", "Sorting, Sanitation & Seed Rhizome Storage"),
        ("bullet", "Immediate Cleaning: Shake off adhering soil clumps; separate mother rhizomes from finger rhizomes; cull out diseased, soft, or pest-damaged fingers immediately."),
        ("bullet", "Seed Rhizome Treatment & Storage: For preserving seed rhizomes for the next season, dip healthy fingers in Mancozeb 75% WP @ 3.0 g/L + Chlorpyrifos 20% EC @ 2.0 ml/L for 15 minutes; dry thoroughly under shade."),
        ("bullet", "Storage Pit Standards: Store treated seed rhizomes in well-ventilated, elevated pits dug under cool shade. Layer pits with dry sand, sawdust, or paddy straw; cover loosely with wooden planks allowing air exchange. Periodically inspect monthly for signs of softening or scale infestation."),
        ("spacer", 6),
        [
            ["Post-Harvest Stage", "Hygiene & Storage Protocol", "Primary Hazard Prevented"],
            ["At Harvest", "Careful digging; cull cut/bruised rhizomes", "Wound pathogen invasion (Fusarium / Rhizopus)"],
            ["Pre-Storage Dipping", "Mancozeb 3 g/L + Chlorpyrifos 2 ml/L (15 min)", "Elimination of scale insects and fungal rot spores"],
            ["Pit Storage", "Shaded ventilated pit with sand/straw layering", "Rhizome shrivelling, anaerobic rot, bud eye drying"],
            ["Curing & Boiling", "Boil in clean water for 45-60 min until soft", "Uniform curcumin distribution and microbial decontamination"]
        ]
    ]
]

# ==============================================================================
# TOMATO (14 PAGES)
# ==============================================================================
tomato_pages = [
    # Page 1
    [
        ("h1", "1. Tomato Crop Overview, Varieties & Agro-Climatic Requirements"),
        ("p", "Tomato (Solanum lycopersicum) is one of the most remunerative and versatile commercial solanaceous vegetable crops grown extensively throughout Telangana (Ranga Reddy, Medak, Mahabubnagar, Adilabad, and Khammam) and across India. Highly responsive to scientific management, tomato requires structured integrated pest and disease management, disciplined fertigation, and systematic canopy training to achieve optimal yields exceeding 50 to 80 tonnes per hectare."),
        ("h1", "Agro-Climatic Requirements"),
        ("bullet", "Climate: Warm-season crop; optimal vegetative growth occurs at 21-26 C day and 15-20 C night temperatures. Temperatures above 35 C induce blossom drop and poor fruit set."),
        ("bullet", "Soil: Deep, well-drained fertile sandy loam or medium-black loam rich in organic matter with soil pH between 6.0 and 7.2. Sensitive to water stagnation and saline water."),
        ("bullet", "Cropping Seasons in Telangana: Kharif (transplanted June-July), Rabi (transplanted October-November), and Summer (transplanted January-February with assured irrigation)."),
        ("spacer", 6),
        [
            ["Variety / Hybrid Class", "Prominent Varieties / Hybrids", "Key Horticultural Attributes"],
            ["Triple Disease Resistant Hybrids", "Arka Rakshak, Arka Samrat", "Resistant to ToLCV, Bacterial Wilt & Early Blight; 75-85 t/ha yield"],
            ["High-Yielding Commercial Hybrids", "US 440, Shivam, Abhinav, Saaho", "Firm fruit, high transportability, uniform red colour"],
            ["University Open-Pollinated", "Marutham, PKM-1, Arka Vikas", "Suitable for local consumption, processing, and home gardens"],
            ["Processing Types", "Pusa Ruby, Roma, Arka Saurabh", "High TSS (>4.5 Brix), thick pericarp, deep lycopene pigmentation"]
        ]
    ],
    # Page 2
    [
        ("h1", "2. Nursery Management, Pro-tray Technology & Seed Treatment"),
        ("p", "Raising vigorous, disease-free nursery seedlings under 40-50 mesh insect-proof net structures is crucial for preventing early infection by Tomato Leaf Curl Virus (ToLCV) transmitted by whiteflies."),
        ("h1", "Pro-tray Seedling Raising (Recommended Method)"),
        ("bullet", "Use 98-celled sterilized protrays filled with sterilized coco-peat, vermicompost, and perlite medium (ratio 3:1:1) enriched with Trichoderma harzianum @ 10 g/kg medium."),
        ("bullet", "Seed Rate: Hybrids @ 100 to 125 g per hectare (40-50 g/acre); Open-pollinated varieties @ 350 to 400 g/ha."),
        ("bullet", "Nursery Duration: Seedlings reach transplantable maturity (4-5 true leaves, 12-15 cm height, sturdy stem) in 25 to 30 days after sowing."),
        ("h1", "Chemical & Biological Seed Treatment Protocol"),
        ("bullet", "Fungicidal Treatment: Treat seeds with Thiram 75% WP @ 2.5 g/kg seed or Carbendazim 50% WP @ 2.0 g/kg seed against damping-off pathogens (Pythium / Rhizoctonia)."),
        ("bullet", "Insecticidal Protection: Seed dressing with Imidacloprid 70% WS @ 5 g/kg seed provides systemic protection against sucking pests (whiteflies, thrips, aphids) for the initial 20 days."),
        ("spacer", 6),
        [
            ["Nursery Protection Step", "Technical Formulation", "Dosage & Application Standard"],
            ["Bio-fungicide Seed Coat", "Trichoderma viride 1% WP", "10 g/kg seed mixed with 10 ml rice gruel starch"],
            ["Chemical Seed Dressing", "Imidacloprid 70% WS", "5 g/kg dry seed before sowing"],
            ["Damping-off Drench", "Copper Oxychloride 50% WP", "2.5 g/L drenching protray cells at 12 DAS"],
            ["Pre-Transplant Dip", "Imidacloprid 17.8% SL + Carbendazim", "0.5 ml + 1 g/L seedling root dip for 15 minutes"]
        ]
    ],
    # Page 3
    [
        ("h1", "3. Soil Preparation, Spacing, Mulching & Staking Systems"),
        ("p", "Proper land architecture, silver-black polyethylene mulching, and vertical staking systems prevent soil-borne fruit rotting and dramatically improve spray penetration."),
        ("h1", "Raised Bed & Mulching Standards"),
        ("bullet", "Bed Dimensions: Form raised beds 90 cm top width, 30 cm height, with 45-50 cm furrows between beds (centre-to-centre bed spacing 135-140 cm)."),
        ("bullet", "Mulching Film: 25-30 micron UV-stabilized Silver-Black polyethylene mulch film. The silver surface reflects sunlight repelling whiteflies and aphids, while black underside suppresses weed growth and conserves 40% soil moisture."),
        ("bullet", "Plant Spacing: Paired-row planting on raised beds with spacing of 60 cm between rows and 45-50 cm between plants (plant population: 15,000 - 18,000 plants/ha)."),
        ("h1", "Trellising and Staking"),
        ("bullet", "Indeterminate and semi-determinate hybrids must be staked 20-25 days after transplanting using 2 m eucalyptus/bamboo poles fixed every 3 m along the bed."),
        ("bullet", "Run high-tensile GI wire (12-14 gauge) along top and bottom; tie plants using soft UV-resistant twine or plastic clips. Staking eliminates soil contact, preventing ground rot and buckeye rot."),
        ("spacer", 6),
        [
            ["Field Architecture Component", "Dimension / Technical Specification", "Agronomic Objective"],
            ["Raised Bed Width", "90 cm top, 120 cm bottom, 30 cm elevation", "Root zone aeration, rapid drainage during storms"],
            ["Drip Lateral Installation", "16 mm inline drip lateral, 30-40 cm emitter spacing", "2.0 - 4.0 L/hr discharge directly at root zone"],
            ["Plastic Mulch Film", "25-30 micron Silver-Black polyethylene", "Reflective whitefly repellence, weed suppression"],
            ["Staking & Pruning", "Bamboo poles + GI wire vertical trellis", "Keeps fruit clean, enhances pesticide coverage"]
        ]
    ],
    # Page 4
    [
        ("h1", "4. Fertilizer Management & Drip Fertigation Schedule"),
        ("p", "Tomato is an exhaustive feeder requiring balanced nitrogen, phosphorus, potassium, calcium, magnesium, and boron for continuous indeterminate flowering, fruit set, and firm pericarp development."),
        ("h1", "Total Fertilizer Requirement (per Hectare)"),
        ("bullet", "Recommended Dose of Fertilizer (RDF): 180 kg Nitrogen (N), 120 kg Phosphorus (P2O5), and 150 kg Potassium (K2O) per hectare."),
        ("bullet", "Basal Application: Apply 25 t/ha well-rotted FYM, 100% of Phosphorus (Single Super Phosphate @ 750 kg/ha), 20% of Nitrogen, and 20% of Potassium during final bed formation."),
        ("bullet", "Secondary & Micronutrients: Apply Zinc Sulphate @ 25 kg/ha, Borax @ 10 kg/ha, and Magnesium Sulphate @ 25 kg/ha basally in deficient soils."),
        ("h1", "Stage-Wise Fertigation Schedule (100-Day Cycle via Drip)"),
        ("spacer", 4),
        [
            ["Crop Growth Stage", "Fertilizer Grade", "Rate per Week (kg/ha)", "Agronomic Role"],
            ["Establishment (1-20 DAT)", "19:19:19 (Water Soluble)", "15 kg/ha (2 splits/wk)", "Rapid root proliferation and vegetative frame"],
            ["Vegetative to Early Bloom (21-45 DAT)", "12:61:0 (MAP) + Urea", "20 kg/ha + 15 kg Urea", "Branching, flower bud initiation, root strength"],
            ["Fruit Set to Early Harvest (46-75 DAT)", "13:0:45 (Potassium Nitrate)", "25 kg/ha (2 splits/wk)", "High potassium for fruit expansion and solid set"],
            ["Peak Harvest & Flushes (76-110 DAT)", "0:0:50 (SOP) + Calcium Nitrate", "20 kg SOP + 10 kg CaNO3", "Fruit firmness, intense red colour, shelf life"]
        ]
    ],
    # Page 5
    [
        ("h1", "5. Tomato Early Blight (Alternaria solani) - Biology & Management"),
        ("p", "Early blight caused by Alternaria solani is a ubiquitous destructive foliar disease prevalent during warm, humid periods with intermittent rains or dew formation."),
        ("h1", "Symptoms & Disease Diagnostics"),
        ("bullet", "Leaf Symptoms: Small, dark brown to black circular lesions appear initially on older, lower foliage."),
        ("bullet", "Target Board Rings: Lesions enlarge to 1-2 cm showing distinct concentric rings with a surrounding chlorotic yellow halo ('bullseye' or target-board pattern)."),
        ("bullet", "Stem Cankers: Dark, slightly sunken elongated cankers at the soil collar ('collar rot') on seedlings or along main stem junctions."),
        ("bullet", "Fruit Rot: Concentric, sunken, dark brown leathery lesions at the calyx / stem attachment point, causing premature fruit drop."),
        ("h1", "Chemical & Integrated Management Protocol"),
        ("bullet", "Economic Threshold Level (ETL): Initiate protective spraying when 2-3 spots appear on lower leaves."),
        ("bullet", "Prophylactic Spraying: Mancozeb 75% WP @ 2.5 g/L or Chlorothalonil 75% WP @ 2.0 g/L or Propineb 70% WP @ 2.0 g/L at 10-12 day intervals."),
        ("bullet", "Curative Interventions: Upon disease progression, rotate with Azoxystrobin 23% SC @ 1.0 ml/L, or Tebuconazole 25.9% EC @ 1.0 ml/L, or Difenoconazole 25% EC @ 0.5 ml/L."),
        ("spacer", 6),
        [
            ["Chemical Formulation", "Concentration & Dosage", "Mode of Action", "PHI (Days)"],
            ["Mancozeb 75% WP", "2.5 g/L water (600-800 g/acre)", "Multi-site contact protective", "7 days"],
            ["Chlorothalonil 75% WP", "2.0 g/L water (500 g/acre)", "Broad-spectrum contact protective", "5 days"],
            ["Azoxystrobin 23% SC", "1.0 ml/L water (200 ml/acre)", "QoI systemic, preventative & curative", "3 days"],
            ["Difenoconazole 25% EC", "0.5 ml/L water (100 ml/acre)", "DMI triazole curative & translaminar", "7 days"]
        ]
    ],
    # Page 6
    [
        ("h1", "6. Tomato Late Blight (Phytophthora infestans) - Epidemic Management"),
        ("p", "Late blight caused by Phytophthora infestans is an explosive oomycete disease capable of decimating an entire tomato field within 72 to 96 hours during cool (15-22 C), foggy, overcast weather with relative humidity exceeding 90%."),
        ("h1", "Symptoms & Immediate Diagnosis"),
        ("bullet", "Water-Soaked Lesions: Irregular, greasy, water-soaked dark green-black lesions appear rapidly on leaf margins and tips."),
        ("bullet", "Foliar Downy Growth: Under humid mornings, a delicate white downy fungal mildew growth develops prominently on the lower leaf surface corresponding to the dark lesion."),
        ("bullet", "Rapid Foliar Blight: Leaves turn dark brown to black, wither, and rot rapidly, emitting a characteristic foul decaying vegetation stench."),
        ("bullet", "Fruit Damage: Large, irregular, firm, olive-green to greasy dark-brown patches expand across green and ripening fruits; surface remains leathery and rough."),
        ("h1", "Aggressive Chemical Intervention Schedule"),
        ("bullet", "Preventive Alert Spray (Cool Cloudy Weather): Mancozeb 75% WP @ 2.5 g/L or Copper Oxychloride 50% WP @ 2.5 g/L thoroughly drenching both leaf sides."),
        ("bullet", "Curative Spray (Immediately at First Blight Lesion): Metalaxyl 8% + Mancozeb 64% WP @ 2.5 g/L or Dimethomorph 50% WP @ 1.0 g/L + Mancozeb @ 2.0 g/L."),
        ("bullet", "Emergency Antisporulant Spray: Cymoxanil 8% + Mancozeb 64% WP @ 2.0 g/L or Famoxadone 16.6% + Cymoxanil 22.1% SC @ 1.0 ml/L."),
        ("spacer", 6),
        [
            ["Fungicide Formulation", "Application Dose", "Application Strategy", "PHI (Days)"],
            ["Metalaxyl 8% + Mancozeb 64% WP", "2.5 g/L (500-600 g/acre)", "Systemic curative at first blighted leaf", "7 days"],
            ["Dimethomorph 50% WP", "1.0 g/L + Mancozeb 2 g/L", "Translaminar oomyceticide, anti-sporulant", "5 days"],
            ["Cymoxanil 8% + Mancozeb 64% WP", "2.0 g/L (400-500 g/acre)", "Penetrating curative with rapid knock-down", "7 days"],
            ["Mandipropamid 23.4% SC", "0.8 ml/L (160 ml/acre)", "Advanced carboxylic acid amide (CAA) specialist", "3 days"]
        ]
    ],
    # Page 7
    [
        ("h1", "7. Tomato Leaf Curl Virus (ToLCV) & Whitefly Vector Control"),
        ("p", "Tomato Leaf Curl Virus (ToLCV, a begomovirus transmitted exclusively by the whitefly Bemisia tabaci) is the most economically devastating viral constraint in southern India, causing complete stunting and 100% crop loss when plants are infected before flowering."),
        ("h1", "Symptoms & Disease Manifestation"),
        ("bullet", "Severe Leaf Curling: Upward and inward curling, puckering, crinkling, and distortion of young apical leaflets."),
        ("bullet", "Vein Clearing & Stunting: Pronounced vein clearing, yellowing of interveinal lamina, thickening of leaf veins, and extreme internodal shortening producing a bushy, stunted appearance."),
        ("bullet", "Flower & Fruit Abortion: Complete cessation of fruit set; existing young fruits remain small, deformed, hard, and unmarketable."),
        ("h1", "Integrated Vector Management Strategy"),
        ("bullet", "Resistant Hybrids: Cultivate validated triple-disease resistant hybrids possessing Ty-resistance genes (e.g., Arka Rakshak, Arka Samrat)."),
        ("bullet", "Nursery Netting: Raise seedlings in 40-50 mesh nylon net tunnels; prevents viruliferous whiteflies from inoculating young seedlings."),
        ("bullet", "Border Cropping: Plant 2-3 dense rows of maize, sorghum, or pearl millet around the tomato plot 15 days before transplanting as a physical barrier against flying whiteflies."),
        ("bullet", "Yellow Sticky Traps: Install yellow sticky traps @ 15 to 20 traps per acre at crop canopy height to monitor and mass-trap adult whiteflies."),
        ("bullet", "Chemical Insecticide Rotation: Spray Imidacloprid 17.8% SL @ 0.3 ml/L, or Acetamiprid 20% SP @ 0.4 g/L, or Diafenthiuron 50% WP @ 1.25 g/L, or Spiromesifen 22.9% SC @ 1.0 ml/L."),
        ("spacer", 6),
        [
            ["Whitefly Control Formulation", "Application Rate", "Target Stage", "Action Mechanism"],
            ["Imidacloprid 17.8% SL", "0.3 ml/L (60 ml/acre)", "Early vegetative (15-30 DAT)", "Neonicotinoid systemic nerve blocker"],
            ["Acetamiprid 20% SP", "0.4 g/L (80 g/acre)", "Vegetative flush stage", "Systemic sucking pest specialist"],
            ["Diafenthiuron 50% WP", "1.25 g/L (250 g/acre)", "Peak whitefly adult/nymph infestation", "Mitochondrial ATP synthase inhibitor"],
            ["Spiromesifen 22.9% SC", "1.0 ml/L (200 ml/acre)", "Nymphs & egg stages on undersides", "Lipid biosynthesis inhibitor (LBI)"]
        ]
    ],
    # Page 8
    [
        ("h1", "8. Bacterial Wilt (Ralstonia solanacearum) & Bacterial Canker"),
        ("p", "Bacterial wilt caused by the vascular bacterium Ralstonia solanacearum is a catastrophic soil-borne disease prevalent in acidic, neutral, and warm wet soils, causing sudden plant collapse without initial foliar yellowing."),
        ("h1", "Symptoms & Bacterial Streaming Test"),
        ("bullet", "Sudden Daytime Wilting: Plants wilt rapidly during warm sunny hours, recover slightly at night, but permanently collapse and die within 2 to 3 days while remaining entirely green."),
        ("bullet", "Vascular Browning: Splitting the lower stem reveals dark brown to black discolouration of the vascular ring tissues."),
        ("bullet", "Bacterial Ooze Streaming Test: Cut a 2-3 cm stem section from the collar of a suspected wilting plant; suspend it in a clean glass of clear water. Within 1-2 minutes, distinct white milky threads (bacterial streaming of millions of Ralstonia cells) stream steadily downwards from the cut vascular ends. Fungal wilts (Fusarium) do not stream milky ooze."),
        ("h1", "Integrated Bacterial Wilt Management"),
        ("bullet", "Resistant Varieties: Cultivate resistant hybrids (Arka Rakshak, Arka Samrat)."),
        ("bullet", "Soil Amendments: Apply bleaching powder (calcium hypochlorite) @ 10-15 kg/ha incorporated during field preparation or drenched in furrows."),
        ("bullet", "Bio-Control Root Inoculation: Drench Pseudomonas fluorescens @ 5 g/L or Bacillus subtilis @ 5 g/L into root zones at transplanting."),
        ("bullet", "Curative Drenching: Drench collar region with Streptomycin Sulphate 90% + Tetracycline Hydrochloride 10% (Streptocycline) @ 0.1 g/L (1 g in 10 L) mixed with Copper Oxychloride 50% WP @ 2.5 g/L."),
        ("spacer", 6),
        [
            ["Management Step", "Formulation & Product", "Dosage & Application Method"],
            ["Field Soil Sanitation", "Bleaching Powder (Stable Bleach)", "12-15 kg/ha spread in furrows before planting"],
            ["Root Dip & Inoculation", "Pseudomonas fluorescens 1% WP", "10 g/L root dip for 20 minutes prior to planting"],
            ["Bactericidal Collar Drench", "Streptocycline + Copper Oxychloride", "0.1 g/L + 2.5 g/L (drench 150 ml per plant clump)"],
            ["Grafting Technology", "Commercial scion onto resistant rootstock", "Grafting on Solanum torvum or Solanum sisymbriifolium"]
        ]
    ],
    # Page 9
    [
        ("h1", "9. Tomato Fruit Borer (Helicoverpa armigera) - IPM Protocol"),
        ("p", "Tomato fruit borer (Helicoverpa armigera) is the key direct pest of tomato, causing extensive direct bore-holes and fungal rotting in 30 to 60% of harvested fruit if uncontrolled."),
        ("h1", "Pest Biology & Field Identification"),
        ("bullet", "Egg Stage: Spherical, yellowish-white, sculpted eggs laid singly on leaves, flower buds, and calyx."),
        ("bullet", "Larval Stage: Caterpillars vary from green to brown with longitudinal stripes; larvae feed initially on tender leaves and flowers before boring circular holes into developing green and ripe fruits."),
        ("bullet", "Habit: Larva feeds with its anterior body inserted inside the fruit while rear half remains outside. Secondary rot organisms enter the bore hole, rendering fruit foul and unmarketable."),
        ("h1", "Integrated Pest Management (IPM) Schedule"),
        ("bullet", "Marigold Trap Crop: Plant African Marigold (Tagetes erecta) @ 1 row for every 16 rows of tomato; Helicoverpa moths prefer ovipositing on yellow marigold flowers, concentrating eggs for targeted elimination."),
        ("bullet", "Pheromone Trapping: Install Helilure pheromone traps @ 5 traps/acre for monitoring ETL (1 moth/trap/day) and 15 traps/acre for mass male trapping."),
        ("bullet", "Bird Perches: Install T-shaped wooden bird perches @ 20/acre to encourage insectivorous predatory birds (black drongo, myna)."),
        ("bullet", "Biological Control: Spray HaNPV (Helicoverpa armigera Nucleopolyhedrovirus) @ 250 LE/ha (1.5 ml/L) + 0.1% jaggery in evening hours; or Bacillus thuringiensis (Bt) kurstaki @ 1.5 g/L."),
        ("bullet", "Chemical Intervention at ETL: Spray Chlorantraniliprole 18.5% SC @ 0.3 ml/L, or Flubendiamide 39.35% SC @ 0.25 ml/L, or Spinosad 45% SC @ 0.3 ml/L, or Novaluron 10% EC @ 1.0 ml/L."),
        ("spacer", 6),
        [
            ["Insecticide Formulation", "Dosage per Litre Water", "Dosage per Acre", "PHI (Days)"],
            ["Chlorantraniliprole 18.5% SC (Coragen)", "0.3 ml/L", "60 ml in 200 L water", "3 days"],
            ["Flubendiamide 39.35% SC (Fame)", "0.25 ml/L", "50 ml in 200 L water", "3 days"],
            ["Spinosad 45% SC (Tracer)", "0.3 ml/L", "60 ml in 200 L water", "3 days"],
            ["Emamectin Benzoate 5% SG (Proclaim)", "0.4 g/L", "80 g in 200 L water", "3 days"]
        ]
    ],
    # Page 10
    [
        ("h1", "10. Tomato Pinworm (Tuta absoluta) - Invasive Pest Management"),
        ("p", "The South American tomato pinworm (Tuta absoluta) is an invasive gelechiid micro-lepidopteran pest that attacks all aerial parts of tomato plants from seedling to post-harvest storage."),
        ("h1", "Symptoms & Field Recognition"),
        ("bullet", "Foliar Blotch Mines: Young larvae mine inside leaves creating broad, transparent, irregular blotch mines ('digested leaf windows') between epidermal layers with visible black frass inside."),
        ("bullet", "Stem Tunnelling: Larvae bore into growing apical buds, petioles, and green stems, stunting plant growth and causing stem breakage."),
        ("bullet", "Fruit Pinholes: Caterpillars penetrate beneath the calyx or through the pericarp, creating minute pin-sized holes. Larval galleries inside fruit invite secondary rotting and render fruit unmarketable."),
        ("h1", "Comprehensive Tuta absoluta Management Strategy"),
        ("bullet", "Sex Pheromone Trapping: Install specialized Tuta absoluta pheromone traps (Delta or water pan traps baited with Tutalure) @ 16-20 traps/acre for mass annihilation."),
        ("bullet", "Infested Foliar Sanitation: Systematically pinch off and destroy mined leaves containing live larvae; place in plastic bags and solarize or bury deeply."),
        ("bullet", "Chemical Bio-rational Rotation: Spray Spinetoram 11.7% SC @ 0.9 ml/L, or Chlorantraniliprole 18.5% SC @ 0.35 ml/L, or Cyantraniliprole 10.26% OD @ 1.8 ml/L, or Indoxacarb 14.5% SC @ 0.8 ml/L."),
        ("spacer", 6),
        [
            ["Control Measure", "Active Ingredient / Technology", "Specific Recommendation"],
            ["Mass Pheromone Trapping", "Tutalure (Water Pan Traps)", "16-20 traps/acre baited with vegetable oil film"],
            ["Foliar Mine Specialist", "Spinetoram 11.7% SC (Delegate)", "0.9 ml/L water (180 ml/acre) translaminar activity"],
            ["Systemic Anthranilic Diamide", "Cyantraniliprole 10.26% OD (Benevia)", "1.8 ml/L water (360 ml/acre) controls Tuta + sucking pests"],
            ["Biological Larvicide", "Bacillus thuringiensis (Bt) kurstaki", "2.0 g/L applied in early morning or late evening"]
        ]
    ],
    # Page 11
    [
        ("h1", "11. Sucking Pests: Thrips, Aphids, Mites & Vector Management"),
        ("p", "Sucking insect pests inflict direct feeding injury through leaf curling and serve as obligatory vectors for viral pathogens including Tomato Spotted Wilt Virus (TSWV / GBNV) and Leaf Curl (ToLCV)."),
        ("h1", "Thrips (Thrips tabaci / Frankliniella occidentalis)"),
        ("bullet", "Damage: Scrape epidermal tissues of leaves, buds, and fruits; foliage shows silvery patches, brown distortion, and curling. Transmits Groundnut Bud Necrosis Virus (GBNV) causing necrotic rings on leaves and fruit."),
        ("bullet", "Control: Install blue sticky traps @ 15/acre; spray Fipronil 5% SC @ 1.5 ml/L or Spinetoram 11.7% SC @ 0.9 ml/L."),
        ("h1", "Aphids (Aphis gossypii / Myzus persicae)"),
        ("bullet", "Damage: Suckle sap from young shoots; excrete sticky honeydew fostering black sooty mould; transmit cucumber mosaic virus."),
        ("bullet", "Control: Install yellow sticky traps; spray Thiamethoxam 25% WG @ 0.3 g/L or Flonicamid 50% WG @ 0.3 g/L."),
        ("h1", "Red Spider Mite (Tetranychus urticae)"),
        ("bullet", "Damage: Minute red mites feed on leaf undersides spinning fine webbing; foliage turns bronzed, dry, and paper-like under dry sunny weather."),
        ("bullet", "Control: Spray Spiromesifen 22.9% SC @ 1.0 ml/L or Fenpyroximate 5% EC @ 1.0 ml/L or Wettable Sulphur 80% WP @ 3.0 g/L."),
        ("spacer", 6),
        [
            ["Target Sucking Pest", "Formulation & Active Ingredient", "Spray Dose per Litre", "PHI (Days)"],
            ["Thrips (Vector of GBNV)", "Fipronil 5% SC", "1.5 ml/L (300 ml/acre)", "7 days"],
            ["Aphids & Whiteflies", "Thiamethoxam 25% WG", "0.3 g/L (60 g/acre)", "5 days"],
            ["Red Spider Mites", "Spiromesifen 22.9% SC", "1.0 ml/L (200 ml/acre)", "3 days"],
            ["Mites (Broad Spectrum)", "Wettable Sulphur 80% WP", "3.0 g/L (600 g/acre)", "3 days"]
        ]
    ],
    # Page 12
    [
        ("h1", "12. Physiological Disorders: Blossom End Rot, Fruit Cracking & Sunscald"),
        ("p", "Non-pathogenic physiological disorders cause substantial aesthetic and commercial downgrade in tomato if soil moisture, calcium nutrition, and solar radiation are unmanaged."),
        ("h1", "Blossom End Rot (BER)"),
        ("bullet", "Causal Mechanism: Localized calcium deficiency in distal fruit tissues exacerbated by irregular irrigation and high nitrogen."),
        ("bullet", "Symptoms: Water-soaked spot at the blossom end (base) of green fruit; enlarges into a sunken, dark brown to black leathery lesion."),
        ("bullet", "Management: Maintain uniform soil moisture; avoid water stress during fruit expansion. Foliar spray of Calcium Chloride @ 5.0 g/L or Calcium Nitrate @ 5.0 g/L twice at 10-day intervals during early fruit development."),
        ("h1", "Fruit Cracking (Radial and Concentric)"),
        ("bullet", "Causal Mechanism: Sudden heavy rainfall or irrigation following a drought period; rapid water uptake stretches pericarp faster than skin elasticity allows. Also associated with boron deficiency."),
        ("bullet", "Management: Irrigate regularly at consistent intervals; maintain plastic mulch; foliar spray Solubor (Boron 20%) @ 1.0 to 1.5 g/L during fruit set."),
        ("h1", "Sunscald"),
        ("bullet", "Causal Mechanism: Direct exposure of fruit to intense summer solar radiation (temperatures > 38 C) following excessive defoliation."),
        ("bullet", "Symptoms: White, shiny, blistered necrotic patch on the sun-exposed fruit shoulder; tissue becomes leathery and sunken."),
        ("bullet", "Management: Maintain healthy foliar canopy through blight control; avoid over-pruning; use 35-50% shade nets during peak summer."),
        ("spacer", 6),
        [
            ["Physiological Disorder", "Primary Contributing Cause", "Correction & Extension Remedy"],
            ["Blossom End Rot (BER)", "Transient calcium shortage + erratic moisture", "Foliar Calcium Nitrate @ 5 g/L + uniform drip irrigation"],
            ["Fruit Cracking", "Moisture fluctuations + Boron deficiency", "Foliar Solubor @ 1.5 g/L + consistent moisture schedule"],
            ["Sunscald", "Direct solar radiation on defoliated fruit", "Maintain healthy canopy foliage + 35% agro-shade net"],
            ["Puffiness (Hollow Fruit)", "Impaired pollination from extreme temperatures", "Foliar NAA (Planofix) @ 0.25 ml/L during bloom"]
        ]
    ],
    # Page 13
    [
        ("h1", "13. Weed Management & Integrated Crop Protection Schedule"),
        ("p", "Weed competition during the critical initial 45 days after transplanting can depress tomato fruit yield by 35 to 70% and harbour virus-carrying insect vectors."),
        ("h1", "Integrated Weed Control Protocol"),
        ("bullet", "Pre-Planting / Pre-Emergence Herbicide: Apply Pendimethalin 30% EC @ 1.0 kg a.i./ha (3.3 L/ha or 1.3 L/acre) on moist soil 2-3 days before transplanting or immediately after bed preparation before laying plastic mulch."),
        ("bullet", "Post-Emergence Selective Herbicide: Where mulching is absent and grassy weeds dominate, apply Metribuzin 70% WP @ 350-500 g/ha (150-200 g/acre) as a directed spray at 25-30 DAT, or Propaquizafop 10% EC @ 1.0 ml/L against annual grasses."),
        ("h1", "Comprehensive Stage-Wise Plant Protection Schedule"),
        ("spacer", 4),
        [
            ["Crop Growth Stage", "Target Pest / Pathogen Challenge", "Prescribed Integrated Treatment"],
            ["Nursery (10-15 DAS)", "Damping-off & Sucking Pests", "Copper Oxychloride @ 2.5 g/L drench + Imidacloprid @ 0.3 ml/L"],
            ["Vegetative (15-25 DAT)", "Early Blight & Whitefly (ToLCV)", "Mancozeb @ 2.5 g/L + Acetamiprid @ 0.4 g/L + Yellow sticky traps"],
            ["Flowering & Early Set (30-45 DAT)", "Fruit Borer & Early/Late Blight", "Chlorantraniliprole @ 0.3 ml/L + Azoxystrobin @ 1 ml/L + Boron 1.5 g/L"],
            ["Fruit Development (50-70 DAT)", "Pinworm (Tuta), Thrips & Late Blight", "Spinetoram @ 0.9 ml/L + Metalaxyl-Mancozeb @ 2.5 g/L + CaNO3 5 g/L"],
            ["Harvesting Flushes (75-100 DAT)", "Fruit Borer Flushes & Alternaria Rot", "Emamectin Benzoate @ 0.4 g/L (3-day PHI) + Difenoconazole @ 0.5 ml/L"]
        ]
    ],
    # Page 14
    [
        ("h1", "14. Harvesting, Grading, Post-Harvest Packaging & Storage"),
        ("p", "Optimal harvest maturity selection, hygienic field handling, and temperature-controlled storage preserve fruit firmness, prevent post-harvest soft rot, and ensure premium market realization."),
        ("h1", "Harvest Maturity Stages"),
        ("bullet", "Immature Green: Pale green, seeds not fully developed; strictly unsuitable for harvest."),
        ("bullet", "Mature Green Stage: Fruit fully expanded; glossy cream-green shoulder with a brownish ring at stem scar. Best stage for long-distance transport (3-5 days transit)."),
        ("bullet", "Breaker / Turning Stage: First pinkish-orange tinge appears at blossom end (10-30% surface). Preferred stage for medium-distance transit with natural ripening."),
        ("bullet", "Pink to Light Red: 60-90% of fruit skin surface shows pink-red pigmentation. Harvested for local urban retail markets."),
        ("bullet", "Table Ripe: Deep red, firm fruit ready for immediate fresh consumption, culinary use, or pulp extraction."),
        ("h1", "Post-Harvest Sanitation & Storage Standards"),
        ("bullet", "Harvesting Care: Harvest fruits during cool morning hours with calyx attached by gentle twisting. Avoid dropping fruits into harsh metal baskets; use plastic crates lined with foam."),
        ("bullet", "Post-Harvest Disinfection: Wash fruits in potable water containing 100-150 ppm active sodium hypochlorite (chlorine wash) to decontaminate surface pathogens (Geotrichum, Rhizopus, Erwinia); air-dry under shade."),
        ("bullet", "Cold Storage Standards: Store mature green tomatoes at 12-15 C with 85-90% Relative Humidity (shelf life 3-4 weeks). Store ripe tomatoes at 8-10 C (shelf life 7-10 days). Never store below 8 C to avoid irreversible chilling injury (pitting, uneven colour, water-soaking)."),
        ("spacer", 6),
        [
            ["Harvest Maturity Stage", "Surface Colour Description", "Commercial Logistics Application"],
            ["Mature Green", "Glossy green, buff-coloured star at blossom end", "Long-distance multi-state transport (7-10 days)"],
            ["Breaker / Turning", "10-30% pinkish-red break at blossom apex", "Regional transport to terminal wholesale markets"],
            ["Pink / Light Red", "60-90% pink-red skin, firm pulp", "Local retail markets, supermarkets (1-2 days)"],
            ["Red Ripe (Table Ripe)", "100% deep red, rich lycopene, full aroma", "Processing, sauce/paste production, direct dining"]
        ]
    ]
]

def main():
    KB_DIR.mkdir(parents=True, exist_ok=True)
    
    print("Generating Turmeric Manual (10 pages)...")
    build_pdf(
        "turmeric.pdf",
        "Turmeric Production, Pest & Disease Advisory",
        "Authoritative Scientific Compendium: Curcuma longa L. (Zingiberaceae)",
        turmeric_pages
    )
    
    print("\nGenerating Tomato Manual (14 pages)...")
    build_pdf(
        "tomato.pdf",
        "Tomato Production, Pest & Disease Advisory",
        "Authoritative Scientific Compendium: Solanum lycopersicum L. (Solanaceae)",
        tomato_pages
    )

if __name__ == "__main__":
    main()
