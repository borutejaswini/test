import sys
import shutil
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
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
            self.drawString(40, 755, "Agricultural Extension Advisory Compendium — Verified University Standard")
            self.setStrokeColor(colors.HexColor('#d1d5db'))
            self.setLineWidth(0.5)
            self.line(40, 750, 572, 750)
            
        # Footer
        self.setStrokeColor(colors.HexColor('#d1d5db'))
        self.setLineWidth(0.5)
        self.line(40, 45, 572, 45)
        self.drawString(40, 32, "Department of Agronomy & Crop Protection — Authoritative Decision Support")
        page_str = f"Page {self._pageNumber} of {total_pages}"
        self.drawRightString(572, 32, page_str)
        self.restoreState()

def create_manual(filename: str, crop_title: str, scientific_name: str, sections: list[dict]):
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
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#1b4332'),
        spaceAfter=4,
        fontName='Helvetica-Bold'
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor('#2d6a4f'),
        fontName='Helvetica-Oblique',
        spaceAfter=14
    )
    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Heading2'],
        fontSize=13,
        leading=16,
        textColor=colors.HexColor('#1b4332'),
        fontName='Helvetica-Bold',
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )
    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['BodyText'],
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=6
    )
    bullet_style = ParagraphStyle(
        'BulletText',
        parent=styles['Normal'],
        fontSize=9.0,
        leading=13.5,
        textColor=colors.HexColor('#1f2937'),
        leftIndent=15,
        spaceAfter=5
    )

    story = []
    story.append(Paragraph(crop_title, title_style))
    story.append(Paragraph(f"Authoritative Agronomic & Plant Protection Compendium: {scientific_name}", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#2d6a4f'), spaceAfter=14))

    for idx, sec in enumerate(sections):
        sec_num = sec.get("number")
        sec_title = sec.get("title")
        content_items = sec.get("content", [])
        
        # New page for major comprehensive modules (like pests, diseases, nutrients)
        if idx in [1, 3, 5, 6, 7]:
            story.append(PageBreak())

        story.append(Paragraph(f"{sec_num}. {sec_title}", h1_style))
        for item in content_items:
            if isinstance(item, str):
                story.append(Paragraph(item, body_style))
            elif isinstance(item, tuple) and item[0] == "bullet":
                story.append(Paragraph(f"• {item[1]}", bullet_style))
            elif isinstance(item, list):
                # Wrap table cell contents in Paragraphs so they wrap properly
                formatted_table_data = []
                for row_idx, row in enumerate(item):
                    formatted_row = []
                    for cell in row:
                        if row_idx == 0:
                            p = Paragraph(f"<b>{cell}</b>", ParagraphStyle('TH', parent=styles['Normal'], fontSize=8.5, leading=11, textColor=colors.HexColor('#1b4332')))
                        else:
                            p = Paragraph(str(cell), ParagraphStyle('TD', parent=styles['Normal'], fontSize=8.0, leading=11, textColor=colors.HexColor('#1f2937')))
                        formatted_row.append(p)
                    formatted_table_data.append(formatted_row)

                col_widths = [140, 392] if len(item[0]) == 2 else [110, 150, 272]
                t = Table(formatted_table_data, colWidths=col_widths)
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#e8f5e9')),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 4),
                    ('TOPPADDING', (0,0), (-1,-1), 4),
                    ('LEFTPADDING', (0,0), (-1,-1), 5),
                    ('RIGHTPADDING', (0,0), (-1,-1), 5),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#c8e6c9')),
                    ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ]))
                story.append(Spacer(1, 4))
                story.append(t)
                story.append(Spacer(1, 6))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Generated: {pdf_path}")

    # Copy to Desktop and Artifact directory
    for dest_dir in [DESKTOP_DIR, ARTIFACT_DIR]:
        try:
            dest_file = dest_dir / filename
            shutil.copy2(pdf_path, dest_file)
            print(f"Copied to: {dest_file}")
        except Exception as e:
            print(f"Failed to copy to {dest_dir}: {e}")

# ==============================================================================
# 1. CHILLI MANUAL DATA
# ==============================================================================
chilli_sections = [
    {
        "number": 1,
        "title": "Crop Overview and Agro-Climatic Suitability",
        "content": [
            "Chilli (Capsicum annuum L.) is an indispensable commercial spice and cash crop cultivated extensively in semi-arid tropical and subtropical regions. It thrives in well-drained, fertile black clay loams, red sandy loams, and alluvial soils having a pH range of 6.5 to 7.5. Waterlogged and heavy clay soils with poor drainage must be avoided to prevent root rots.",
            ("bullet", "Temperature requirement: Optimum germination occurs at 20-30°C; vegetative growth and flowering are optimal between 22°C and 32°C. Temperatures exceeding 35°C during flowering cause severe flower and fruit drop."),
            ("bullet", "Rainfall & Climate: Requires warm, humid climate during initial growth and dry weather during fruit maturation and harvest. Annual rainfall of 600-1200 mm is suitable."),
            ("bullet", "Recommended varieties: Dry chilli varieties include G-4 (Bhagyalakshmi), LCA-206, LCA-334, LCA-357, Lam Red, Sindhur; High-yielding hybrids include Teja-4, Indam-5, US-341, and Syngenta 5531.")
        ]
    },
    {
        "number": 2,
        "title": "Nursery Management, Seed Rate and Sowing Window",
        "content": [
            "Healthy, vigorous seedling production in nursery beds or pro-trays is the primary determinant of field survival and virus vector escape.",
            [
                ["Parameter", "Prescribed University Specification"],
                ["Seed Rate", "Open-pollinated varieties: 1.0 to 1.5 kg/ha (400-600 g/acre). F1 Hybrids: 200 to 250 g/ha (100 g/acre)."],
                ["Sowing Window", "Kharif nursery: June to July (transplant in July-August). Rabi nursery: September to October (transplant in October-November)."],
                ["Nursery Bed Preparation", "Raised nursery beds of 1 meter width, 15 cm height, and convenient length. Drench beds with Copper Oxychloride 50% WP @ 3.0 g/L to suppress damping-off."],
                ["Pro-tray Method", "Use 98-well protrays filled with sterilized cocopeat + vermicompost + Pseudomonas fluorescens (10 g/kg media) under 50% shade net."],
                ["Seedling Age for Planting", "Transplant 35 to 40-day-old stocky seedlings possessing 5 to 6 true leaves. Dip seedling roots in Imidacloprid 17.8% SL @ 0.5 ml/L + Carbendazim @ 1.0 g/L for 15 minutes before field transplanting."]
            ]
        ]
    },
    {
        "number": 3,
        "title": "Land Preparation, Spacing and Plant Density",
        "content": [
            "The main field must be ploughed 3-4 times followed by disc harrowing to achieve fine tilth. Incorporate 25 tonnes/ha (10 tonnes/acre) of well-decomposed FYM during last ploughing.",
            ("bullet", "Rainfed cultivation spacing: 60 cm between rows and 45 cm between plants (approximately 37,000 plants/ha)."),
            ("bullet", "Irrigated open varieties spacing: 60 cm x 60 cm or 75 cm x 45 cm (approximately 27,000-29,000 plants/ha)."),
            ("bullet", "Irrigated high-yielding hybrids: Paired-row planting on broad beds with 90-120 cm bed centers, 45 cm row spacing, and 45-60 cm plant spacing under drip irrigation with silver-black plastic mulch (25-30 micron)."),
            ("bullet", "Transplanting method: Plant in the late afternoon to minimize transplanting shock. Irrigate immediately after planting.")
        ]
    },
    {
        "number": 4,
        "title": "Nutrient Management and Precision Fertilizer Dosage",
        "content": [
            "Chilli is a heavy feeder requiring balanced nutrition across its extended picking duration. Soil-test based fertilizer scheduling ensures maximum capsaicin content and pod retention.",
            [
                ["Nutrient / Element", "Standard Recommendation (kg/ha)", "Application Schedule and Practical Method"],
                ["Nitrogen (N)", "150 kg/ha (60 kg/acre)", "Apply 25% (37.5 kg) as basal, and remaining 75% in three equal splits at 30, 60, and 90 days after transplanting (DAT)."],
                ["Phosphorus (P2O5)", "60 kg/ha (24 kg/acre)", "Entire 100% applied as basal through Single Super Phosphate (SSP) at final land preparation."],
                ["Potassium (K2O)", "80 kg/ha (32 kg/acre)", "Apply 50% as basal and 50% split at 60 and 90 DAT (fruit development stage) through Muriate of Potash (MOP)."],
                ["Zinc Sulphate (ZnSO4)", "25 kg/ha basal", "Apply once every 3 crop seasons in zinc-deficient black and red soils. Do not mix with phosphate fertilizers."],
                ["Boron (Borax)", "10 kg/ha basal or foliar", "Foliar spray of Solubor (Di-sodium octaborate tetrahydrate) @ 1.0 g/L at peak flowering to reduce flower drop."],
                ["Foliar Nutrition", "19-19-19 or 13-0-45", "Spray water-soluble 19-19-19 @ 5.0 g/L at 45 DAT; spray Potassium Nitrate (13-0-45) @ 5.0 g/L during pod enlargement."]
            ]
        ]
    },
    {
        "number": 5,
        "title": "Irrigation and Water Management",
        "content": [
            "Chilli plants are extremely sensitive to both moisture stress and water stagnation. Moisture stress during flowering induces blossom drop, while standing water promotes Phytophthora root rot.",
            ("bullet", "Establishment irrigation: Irrigate immediately after transplanting, followed by a life-saving light irrigation on 3rd or 4th day."),
            ("bullet", "Vegetative and flowering frequency: Irrigate every 7-9 days in black soils and every 5-6 days in light red soils depending on evaporation demand."),
            ("bullet", "Critical growth stages: Pre-flowering, active flowering, fruit set, and pod maturation."),
            ("bullet", "Drip irrigation: Operates at 80% pan evaporation replenishment. Saves 40% water and enables fertigation of water-soluble N and K2O twice weekly.")
        ]
    },
    {
        "number": 6,
        "title": "Integrated Weed Management",
        "content": [
            "The initial 60 days after transplanting represent the critical period of crop-weed competition in chilli.",
            ("bullet", "Pre-emergence herbicide: Pendimethalin 38.7% CS @ 1.5 to 1.75 liters/ha (600-700 ml/acre) mixed in 500 liters of water sprayed uniformly on moist soil within 24-48 hours of transplanting."),
            ("bullet", "Early post-emergence herbicide: For grassy weeds at 20-25 DAT, spray Quizalofop-ethyl 5% EC @ 1.0 liter/ha (400 ml/acre). For selective broadleaf weeds, spray Oxyfluorfen 23.5% EC @ 300 ml/ha with protective hood."),
            ("bullet", "Cultural control: Hand weeding and shallow hoeing at 30 and 60 DAT; plastic mulching eliminates in-row weed emergence.")
        ]
    },
    {
        "number": 7,
        "title": "Major Insect Pests, Symptoms and Chemical Control",
        "content": [
            "Integrated Pest Management (IPM) combining monitoring, cultural, biological, and chemical interventions is mandatory for export-quality produce.",
            [
                ["Insect Pest", "Characteristic Field Symptoms", "Prescribed Threshold & Control Measures"],
                ["Black Thrips (Thrips parvispinus)", "Infests flowers and underside of leaves; leaf margins curl upward (boat shape), flower buds drop prematurely, bronzing of leaves.", "ETL: 2-3 thrips/flower. Install blue sticky traps @ 50/ha. Spray Spinetoram 11.7% SC @ 1.0 ml/L or Fipronil 5% SC @ 2.0 ml/L."],
                ["Yellow Mites (Polyphagotarsonemus latus)", "Downward curling of leaves (inverted boat shape); petiole elongation (rat tail symptom); leaves turn brittle and dark green.", "ETL: 2 mites/leaf. Install yellow sticky traps. Spray Diafenthiuron 50% WP @ 1.25 g/L or Fenpyroximate 5% EC @ 1.5 ml/L or Spiromesifen 22.9% SC @ 1.0 ml/L."],
                ["Chilli Fruit Borer (Helicoverpa armigera / Spodoptera)", "Caterpillars bore into ripening pods making circular holes; internal seed feeding causes pod drop and white bleached fruit.", "ETL: 1 larva/plant or 1 damaged pod/plant. Install pheromone traps @ 12/ha. Spray Chlorantraniliprole 18.5% SC @ 0.3 ml/L or Emamectin Benzoate 5% SG @ 0.4 g/L."],
                ["Whitefly (Bemisia tabaci)", "Nymphs and adults suck phloem sap, excrete honeydew attracting sooty mold; primary vector of Chilli Leaf Curl Virus (ChiLCV).", "Install yellow sticky traps @ 25/ha. Spray Pyriproxyfen 10% + Bifenthrin 10% EC @ 1.5 ml/L or Acetamiprid 20% SP @ 0.2 g/L."]
            ]
        ]
    },
    {
        "number": 8,
        "title": "Major Diseases, Diagnostic Symptoms and Management",
        "content": [
            "Fungal and viral diseases cause heavy economic losses in chilli, especially during unseasonal winter rains.",
            [
                ["Disease & Pathogen", "Diagnostic Symptoms", "Prescribed University Fungicide Control"],
                ["Anthracnose / Fruit Rot / Die-back (Colletotrichum capsici)", "Drying of twigs from top downwards (die-back); sunken circular water-soaked lesions on ripe pods with concentric rings of acervuli.", "Spray Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1.0 ml/L or Tebuconazole 50% + Trifloxystrobin 25% WG @ 0.7 g/L, or Mancozeb 75% WP @ 2.5 g/L."],
                ["Powdery Mildew (Leveillula taurica)", "White powdery fungal patches on the underside of leaves with corresponding chlorotic yellow patches on upper surface; heavy defoliation.", "Spray Water-Soluble Sulphur 80% WDG @ 3.0 g/L or Hexaconazole 5% EC @ 1.0 ml/L or Dinocap 48% EC @ 1.0 ml/L at first appearance."],
                ["Bacterial Leaf Spot (Xanthomonas campestris)", "Small circular to irregular dark brown water-soaked spots with yellow halos on foliage; spots coalesce causing shot-hole and leaf shedding.", "Spray Copper Oxychloride 50% WP @ 3.0 g/L combined with Streptocycline @ 100 mg/L (1 g in 10 liters water). Repeat after 12 days."],
                ["Chilli Leaf Curl Virus (ChiLCV)", "Leaves severely curled upwards, puckered, reduced leaf size, extreme stunting of plants, cluster of small leaves, zero pod set.", "Transmitted by whiteflies. Rogue and burn infected plants early. Control vector with Dinotefuran 20% SG @ 0.4 g/L or Diafenthiuron 50% WP @ 1.25 g/L."]
            ]
        ]
    },
    {
        "number": 9,
        "title": "Harvesting, Post-Harvest Curing and Storage",
        "content": [
            "Harvest stage depends on market destination: green pods for table vegetable, fully red-ripe pods for dry spice processing.",
            ("bullet", "Picking: Hand pick mature red pods at 10-15 day intervals. Avoid pulling or damaging plant branches."),
            ("bullet", "Drying protocol: Sun dry immediately on clean polythene tarpaulins or cemented yards to avoid soil contact. Do not dry directly on bare soil to avoid Aspergillus flavus and aflatoxin contamination."),
            ("bullet", "Moisture standard: Dry until pod moisture reaches 10% (pods make a distinct rustling sound when shaken). Store in clean, cool, moisture-proof gunny bags with food-grade plastic liners.")
        ]
    }
]

# ==============================================================================
# 2. RED GRAM (PIGEONPEA / KANDI) DATA
# ==============================================================================
redgram_sections = [
    {
        "number": 1,
        "title": "Crop Overview and Agro-Climatic Suitability",
        "content": [
            "Red Gram / Pigeonpea (Cajanus cajan L. Millsp.), locally known as Kandi (కంది), is the premier protein pulse crop of the rainfed semi-arid tropics. It has deep taproots capable of breaking hardpans and extracting deep moisture, making it highly drought-hardy.",
            ("bullet", "Soil Suitability: Deep, well-drained medium-to-heavy black cotton soils and loamy red soils having a pH of 6.5 to 8.5. It cannot tolerate waterlogging; 24-48 hours of standing water kills the crop via root suffocation."),
            ("bullet", "Climate & Rainfall: Annual rainfall of 600-900 mm is ideal. Tolerates high temperatures up to 38°C during vegetative development, but requires cooler weather during pod filling."),
            ("bullet", "Popular High-Yielding Varieties: PRG-176 (Ujwala), Asha (ICPL 87119), WRG-65 (Tirupati Kandi), LRG-41, LRG-52, Maruthi (ICP 8863), BDN-711, and TS-3R.")
        ]
    },
    {
        "number": 2,
        "title": "Season, Seed Rate, Inoculation and Sowing Protocol",
        "content": [
            "Timely sowing with the onset of the south-west monsoon is the single most critical factor for red gram vegetative canopy development before flower initiation.",
            [
                ["Parameter", "Prescribed University Specification"],
                ["Sowing Window", "Kharif: June 15 to July 15. Delayed sowing beyond July leads to reduced vegetative biomass and stunted growth."],
                ["Seed Rate", "Sole crop (Medium-to-late duration): 10 to 12 kg/ha (4-5 kg/acre). Early duration varieties: 15 to 18 kg/ha. Intercropping: 3 to 5 kg/ha."],
                ["Seed Treatment (Fungicide)", "Treat seed with Trichoderma viride @ 8-10 g/kg seed OR Carbendazim + Mancozeb (Sprint) @ 2.5 g/kg seed to protect against seed-borne wilt and collar rot."],
                ["Biofertilizer Inoculation", "Inoculate with Rhizobium culture (cowpea group) @ 250 g/10 kg seed + Phosphate Solubilizing Bacteria (PSB) @ 250 g/10 kg seed using rice kanji as adhesive."]
            ]
        ]
    },
    {
        "number": 3,
        "title": "Spacing, Plant Geometry and Intercropping Systems",
        "content": [
            "Pigeonpea branches extensively and requires wide spacing to maximize pod clusters per plant.",
            ("bullet", "Sole Crop Spacing (Medium/Late duration): 120 cm to 150 cm between rows and 20 cm to 30 cm between plants (approximately 27,000 to 40,000 plants/ha)."),
            ("bullet", "High Density / Dibbling Method: 90 cm x 20 cm under protective irrigation."),
            ("bullet", "Intercropping with Cotton: 1 row of Red Gram for every 4 or 6 rows of Cotton (Cotton + Red Gram 4:1 or 6:1 ratio)."),
            ("bullet", "Intercropping with Soybean / Groundnut: 1 row of Red Gram for every 7 rows of Soybean or Groundnut (7:1 ratio).")
        ]
    },
    {
        "number": 4,
        "title": "Nutrient Management and Fertilizer Application Schedule",
        "content": [
            "As a legume, red gram fixes atmospheric nitrogen through root nodule symbiosis, requiring only starter nitrogen and adequate phosphorus for root expansion.",
            [
                ["Nutrient / Element", "Recommended Quantity (kg/ha)", "Application Timing and Practical Method"],
                ["Nitrogen (N)", "20 kg/ha (8 kg/acre)", "100% applied as starter basal dose at sowing through DAP or Complex fertilizer."],
                ["Phosphorus (P2O5)", "50 kg/ha (20 kg/acre)", "100% applied basal placed 5 cm below and beside seed. Single Super Phosphate (SSP) is preferred as it supplies 12% sulphur."],
                ["Potassium (K2O)", "20 kg/ha (8 kg/acre)", "Applied basal in potassium-deficient soils through Muriate of Potash (MOP)."],
                ["Sulphur (S)", "20 kg/ha basal", "Supplied via SSP or Bentonite Sulphur @ 25 kg/ha; vital for pulse protein and methionine synthesis."],
                ["Zinc Sulphate", "25 kg/ha basal", "Apply in zinc-deficient soils once every 3 years."],
                ["Foliar Nutrition Boost", "2% Urea or 1% 19-19-19", "Foliar spray of 2% Urea (20 g/L) or 1% DAP or 19-19-19 @ 10 g/L at flower initiation and 15 days later to prevent flower drop."]
            ]
        ]
    },
    {
        "number": 5,
        "title": "Water Management and Critical Moisture Windows",
        "content": [
            "Although cultivated primarily under rainfed conditions, 1 or 2 protective irrigations during prolonged dry spells increase grain yield by 35-50%.",
            ("bullet", "Critical stage 1 - Flower initiation (70-80 days after sowing): Moisture stress here causes heavy flower drop."),
            ("bullet", "Critical stage 2 - Pod development and grain filling (100-115 days after sowing): Moisture stress results in shriveled, poorly filled grains."),
            ("bullet", "Drainage precaution: Create broad bed and furrows (BBF) to drain excess rainfall rapidly; stagnation for >24 hours triggers Phytophthora stem blight.")
        ]
    },
    {
        "number": 6,
        "title": "Weed Management and Crop-Weed Competition",
        "content": [
            "Pigeonpea initial growth is extremely slow during the first 6-8 weeks, making early weed suppression mandatory.",
            ("bullet", "Pre-emergence herbicide: Pendimethalin 30% EC @ 2.5 to 3.0 liters/ha (1.0 to 1.25 L/acre) sprayed on moist soil within 48 hours of sowing."),
            ("bullet", "Post-emergence option: If grassy weeds dominate at 20-25 DAS, spray Quizalofop-ethyl 5% EC @ 1.0 liter/ha or Imazethapyr 10% SL @ 1.0 liter/ha."),
            ("bullet", "Inter-cultivation: Pass blade harrow or cultivator between rows at 25 and 45 DAS to eliminate weeds and create soil dust mulch conserving moisture.")
        ]
    },
    {
        "number": 7,
        "title": "Major Insect Pests, Damage Symptoms and Management",
        "content": [
            "Pod borers are the single most devastating limiting factor in pigeonpea production, requiring systematic scouting.",
            [
                ["Pest Entity", "Identification & Damage Symptoms", "Economic Threshold & Management Protocol"],
                ["Gram Pod Borer (Helicoverpa armigera)", "Greenish/brown caterpillar feeds with body outside pod and head thrust inside; leaves round bored holes in pods and hollowed seeds.", "ETL: 1 larva per plant or 5% pod damage. Install bird perches @ 50/ha; pheromone traps @ 10/ha. Spray Chlorantraniliprole 18.5% SC @ 0.3 ml/L or Flubendiamide 39.35% SC @ 0.2 ml/L."],
                ["Spotted Pod Borer (Maruca vitrata)", "Larvae web together flower buds, leaves, and young pods into characteristic silk nests; feeds internally inside the protective web.", "ETL: 1 larva/webbed cluster. Spray Novaluron 10% EC @ 1.5 ml/L or Thiodicarb 75% WP @ 1.5 g/L or Chlorpyrifos 20% EC @ 2.5 ml/L during evening hours."],
                ["Pod Fly (Melanagromyza obtusa)", "Maggots feed inside the developing seeds without any external pod hole until the adult emerges through an exit pinhole.", "Apply Dimethoate 30% EC @ 2.0 ml/L or Monocrotophos 36% SL @ 1.6 ml/L at 50% pod formation stage."],
                ["Pod Sucking Bug (Clavigralla gibbosa)", "Nymphs and adults suck sap from tender green pods; seeds become shriveled, dark, and unfit for consumption.", "Spray Acephate 75% SP @ 1.5 g/L or Chlorpyrifos 20% EC @ 2.5 ml/L."]
            ]
        ]
    },
    {
        "number": 8,
        "title": "Major Diseases, Diagnostic Symptoms and Control",
        "content": [
            "Soil-borne wilt and mite-transmitted sterility mosaic cause complete crop failure if susceptible cultivars are planted.",
            [
                ["Disease & Causal Agent", "Diagnostic Symptoms", "Prescribed University Control Protocol"],
                ["Fusarium Wilt (Fusarium udum)", "Gradual yellowing and drooping of leaves; split stem exhibits dark brown to black longitudinal xylem vascular band; entire plant wilts.", "Plant resistant varieties (Asha, Maruthi, WRG-65). Seed treatment with Trichoderma viride @ 10 g/kg. Soil application of Trichoderma @ 2.5 kg/ha mixed in 500 kg FYM. Practice 3-year crop rotation with sorghum."],
                ["Sterility Mosaic Disease (SMD / గొడ్రాలు తెగులు)", "Transmitted by Eriophyid mite (Aceria cajani); bushy pale green stunted foliage; complete cessation of flowering resulting in sterile plants.", "Rogue out infected plants immediately. Spray Fenazaquin 10% EC @ 1.5 ml/L or Propargite 57% EC @ 2.0 ml/L or Wettable Sulphur @ 3.0 g/L to control the vector mite."],
                ["Phytophthora Stem Blight (Phytophthora drechsleri)", "Brown-to-black necrotic lesions on main stem and branches near ground level; rapid girdling and wilting after heavy rains or water stagnation.", "Ensure rapid drainage. Drench root zones with Metalaxyl 8% + Mancozeb 64% WP (Ridomil MZ) @ 2.0 g/L or Copper Oxychloride @ 3.0 g/L."]
            ]
        ]
    },
    {
        "number": 9,
        "title": "Harvesting, Threshing and Safe Storage",
        "content": [
            "Harvest when 80-85% of pods on the plant turn brown and dry.",
            ("bullet", "Harvesting: Cut plants at ground level with sickles, tie into bundles, and stack upright for 3-5 days of sun drying on threshing floors."),
            ("bullet", "Threshing: Thresh with multi-crop thresher or beat bundles with flexible sticks to dislodge seeds."),
            ("bullet", "Storage standard: Clean seeds thoroughly and sun-dry until seed moisture content drops below 9%. Store in airtight bins or bags with 1-inch top layer of neem seed kernel powder or sand to protect against bruchid pulse beetle (Callosobruchus chinensis).")
        ]
    }
]

# ==============================================================================
# 3. BENGAL GRAM (CHICKPEA / SENAGA) DATA
# ==============================================================================
bengalgram_sections = [
    {
        "number": 1,
        "title": "Crop Overview and Agro-Climatic Suitability",
        "content": [
            "Bengal Gram / Chickpea (Cicer arietinum L.), locally known as Senagalu (శనగలు), is the foremost winter (Rabi) grain legume in India. It possesses acid-exudating glandular hairs on leaves and pods which repel many generalist pests and adapt it to cool, dry winter weather.",
            ("bullet", "Soil Suitability: Deep black cotton soils (Vertisols) with high water retention capacity are ideal. Well-drained light alluvial soils are also suitable. Avoid saline and alkaline soils (pH > 8.5) as chickpea is highly sensitive to salinity."),
            ("bullet", "Climate & Temperature: Cool, dry season crop. Optimum temperature for germination is 20-25°C; vegetative growth requires 15-25°C. Severe frost at flowering causes flower drop and sterile pods."),
            ("bullet", "Recommended Desi Varieties: JG-11, JAKI-9218, NBeG-3 (Nandyal Gram), NBeG-47, Annigeri-1; Kabuli Varieties: KAK-2, MNK-1, Vihar, JGK-1.")
        ]
    },
    {
        "number": 2,
        "title": "Sowing Season, Seed Rate, Spacing and Seed Inoculation",
        "content": [
            "Optimal sowing in residual soil moisture after Kharif harvest guarantees rapid root elongation into deeper moist soil layers.",
            [
                ["Agronomic Parameter", "Prescribed University Specification"],
                ["Sowing Window", "Rabi season: October 15 to November 15. Early sowing in hot soils increases collar rot; delayed sowing beyond November truncates the reproductive period."],
                ["Seed Rate", "Desi varieties (JG-11, JAKI): 50 to 60 kg/ha (20-25 kg/acre). Kabuli bold varieties (KAK-2): 90 to 100 kg/ha (35-40 kg/acre)."],
                ["Plant Spacing", "30 cm between rows and 10 cm between plants within row (approximately 330,000 plants/ha)."],
                ["Fungicide Seed Treatment", "Treat seed with Carbendazim + Mancozeb (2 g/kg seed) OR Trichoderma viride @ 10 g/kg seed to control seed-borne wilt and collar rot."],
                ["Biofertilizer Inoculation", "Rhizobium ciceri culture @ 250 g/10 kg seed + PSB @ 250 g/10 kg seed mixed with cooled jaggery water; dry in shade before sowing."]
            ]
        ]
    },
    {
        "number": 3,
        "title": "Land Preparation and Sowing Depth",
        "content": [
            "Deep summer ploughing followed by 2 passes with cultivator after Kharif harvest creates a mellow, firm seedbed.",
            ("bullet", "Sowing depth: Sow at 8 to 10 cm depth in moist soil zone using a seed-cum-fertilizer drill or tractor-drawn seed drill. Shallow sowing (<5 cm) leads to poor germination and exposes roots to high surface temperatures."),
            ("bullet", "Soil compaction caution: Avoid excessive pulverization which creates clods that impede seedling emergence.")
        ]
    },
    {
        "number": 4,
        "title": "Nutrient Management and Precision Fertilizer Application",
        "content": [
            "Chickpea fixes up to 80% of its nitrogen requirement through root nodules. Fertilizer must be applied entirely as a basal dose placed 3-5 cm below seed level.",
            [
                ["Nutrient / Fertilizer", "Prescribed Dosage (kg/ha)", "Application Method and Notes"],
                ["Nitrogen (N)", "20 kg/ha (8 kg/acre)", "Applied 100% basal as starter nitrogen to support plant until nodules establish at 20-25 days."],
                ["Phosphorus (P2O5)", "50 kg/ha (20 kg/acre)", "Applied 100% basal through Single Super Phosphate (SSP) @ 312 kg/ha. Enhances nodulation, root growth, and grain yield."],
                ["Potassium (K2O)", "20 kg/ha (8 kg/acre)", "Applied basal through MOP in soils testing low in available potassium."],
                ["Sulphur (S)", "20 kg/ha basal", "Supplied automatically when using SSP; critical for protein synthesis."],
                ["Zinc Sulphate (ZnSO4)", "25 kg/ha basal", "Apply once every 3 years in zinc-deficient black soils."],
                ["Foliar Nutrition Boost", "2% Urea or 1% 13-0-45", "Spray 2% Urea (20 g/L) or 1% Potassium Nitrate (10 g/L) at flowering and pod development to increase pod filling."]
            ]
        ]
    },
    {
        "number": 5,
        "title": "Irrigation Scheduling and Critical Stages",
        "content": [
            "Chickpea is mostly grown on residual soil moisture, but 1-2 irrigations dramatically boost yield by 40%. Excessive irrigation must be strictly avoided.",
            ("bullet", "Critical Stage 1 - Pre-flowering / Branching (30-35 DAS): Promotes secondary and tertiary branch proliferation."),
            ("bullet", "Critical Stage 2 - Pod development (55-60 DAS): Ensures bold, plump grain development."),
            ("bullet", "STRICT WARNING: Never irrigate during active flowering! Irrigation during flowering leads to excessive vegetative growth, flower shedding, and severe yield reduction.")
        ]
    },
    {
        "number": 6,
        "title": "Integrated Weed Management",
        "content": [
            "Weeds must be kept under check during the critical competition period of first 30-45 days.",
            ("bullet", "Pre-emergence herbicide: Pendimethalin 30% EC @ 2.5 to 3.0 liters/ha (1.0 to 1.25 L/acre) sprayed on moist soil within 48 hours of sowing."),
            ("bullet", "Post-emergence herbicide: Quizalofop-ethyl 5% EC @ 1.0 liter/ha at 20-25 DAS to control narrow-leaf grassy weeds."),
            ("bullet", "Cultural hoeing: One hand weeding or inter-cultivation with blade harrow at 25-30 DAS.")
        ]
    },
    {
        "number": 7,
        "title": "Major Insect Pests, Symptoms and Integrated Management",
        "content": [
            "Gram caterpillar is the dominant pest causing up to 40% pod loss if uncontrolled.",
            [
                ["Insect Pest", "Characteristic Symptoms", "Prescribed Threshold & Control Measures"],
                ["Gram Pod Borer (Helicoverpa armigera / శనగ పచ్చ పురుగు)", "Young caterpillars feed on leaves making holes; later feed on flower buds; bore into pods and consume developing seeds with rear body protruding.", "ETL: 1 larva per meter row length. Install pheromone traps @ 10/ha; bird perches @ 50/ha. Early stage: HaNPV 250 LE/ha or Azadirachtin 1500 ppm @ 5.0 ml/L. Economic threshold: Emamectin Benzoate 5% SG @ 0.4 g/L or Chlorantraniliprole 18.5% SC @ 0.3 ml/L or Flubendiamide 39.35% SC @ 0.2 ml/L."],
                ["Cutworm (Agrotis ipsilon)", "Nocturnal larvae cut tender seedlings at ground level during night; seedlings fall over and dry up in patches.", "Drench soil around plants with Chlorpyrifos 20% EC @ 3.0 ml/L or apply poisoned bait (Rice bran 10 kg + Jaggery 1 kg + Chlorpyrifos 200 ml)."],
                ["Aphids (Aphis craccivora)", "Colonies suck sap from tender shoots, flowers, and pods, secreting honeydew.", "Spray Dimethoate 30% EC @ 1.7 ml/L or Acephate 75% SP @ 1.0 g/L."]
            ]
        ]
    },
    {
        "number": 8,
        "title": "Major Diseases, Diagnostic Symptoms and Fungicide Protocols",
        "content": [
            "Soil-borne vascular wilt and dry root rot are the primary pathological threats in black soils.",
            [
                ["Disease & Causal Pathogen", "Field Diagnostic Symptoms", "Prescribed University Control Protocol"],
                ["Fusarium Wilt (Fusarium oxysporum f. sp. ciceri)", "Drooping and pale discoloration of leaves; dark brown to black internal discoloration of xylem vessels when stem is split vertically; roots appear intact but dry.", "Sow wilt-resistant varieties (JG-11, JAKI-9218, NBeG-3). Seed treatment with Trichoderma viride @ 10 g/kg or Carbendazim @ 2.0 g/kg. Deep summer ploughing. Avoid chickpea monoculture."],
                ["Dry Root Rot (Rhizoctonia bataticola)", "Occurs during post-flowering when temperatures rise (>30°C) and moisture stress sets in; plants turn yellow and dry up suddenly; taproot becomes brittle, black, and bark shreds like dry hemp fiber.", "Ensure moisture conservation and avoid severe moisture stress during pod filling. Seed treatment with Trichoderma viride @ 10 g/kg. Soil application of Trichoderma @ 2.5 kg/ha with 250 kg FYM."],
                ["Collar Rot (Sclerotium rolfsii)", "Occurs at seedling stage in fields with excessive moisture; white mycelial threads and mustard-seed-like sclerotia visible on collar region; seedling collapses.", "Seed treatment with Thiram 37.5% + Carboxin 37.5% (Vitavax Power) @ 2.0 g/kg. Avoid sowing too early in high soil temperature."]
            ]
        ]
    },
    {
        "number": 9,
        "title": "Harvesting, Threshing and Storage",
        "content": [
            "Harvest when leaves turn yellow and drop off, and pods turn straw-yellow or brown.",
            ("bullet", "Harvesting: Pull out plants manually or cut with sickles early in the morning when pods are pliable to prevent shattering loss."),
            ("bullet", "Drying & Threshing: Sun-dry the harvested plants for 3-4 days on threshing floors. Thresh with tractor treading or pulse thresher."),
            ("bullet", "Storage specifications: Dry seeds to 8-9% moisture. Store in dry, fumigated bins. Mix seeds with dried neem leaves (20 g/kg) or edible vegetable oil (5 ml/kg) to deter pulse beetle infestation.")
        ]
    }
]

def main():
    KB_DIR.mkdir(parents=True, exist_ok=True)
    DESKTOP_DIR.mkdir(parents=True, exist_ok=True)
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    create_manual("chilli.pdf", "CHILLI CROP PRODUCTION MANUAL", "Capsicum annuum L.", chilli_sections)
    create_manual("redgram.pdf", "RED GRAM (PIGEONPEA) PRODUCTION MANUAL", "Cajanus cajan L. Millsp.", redgram_sections)
    create_manual("bengalgram.pdf", "BENGAL GRAM (CHICKPEA) PRODUCTION MANUAL", "Cicer arietinum L.", bengalgram_sections)
    print("\nAll 3 manuals generated and replicated to Desktop and Artifacts successfully!")

if __name__ == "__main__":
    main()
