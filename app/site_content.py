"""Single source of truth for all FCCE site content."""

import re

SITE_NAME = "FC Consulting Engineers"
SITE_SHORT = "FCCE"
TAGLINE = "Sustainable energy creation"
MOTTO = "Engineering a sustainable future for all"
HEADER_TAGLINE = "Electrical power... energy... environment"
REGISTRATION_LINE = "Registered with relevant regulatory bodies"
EMAIL = "info@fcceconsultingmw.com"
HERO_IMAGE = "/static/img/media/hero/energy-power.webp"

# Hero rotator images are compressed WebP derivatives of photographs already
# stored in static/img/media. No new third-party images were added.
HERO_SLIDES = [
    {
        "key": "planning",
        "short": "Planning",
        "title": "Planning & assessment",
        "body": "Planning studies, investigations and feasibility work for power, energy and environmental projects.",
        "href": "/services/planning-studies",
        "link_label": "Planning studies and assessments",
        "image": "/static/img/media/hero/energy-power.webp",
        "alt": "High-voltage transmission lines crossing an open landscape at sunset",
        "width": 1400,
        "height": 934,
    },
    {
        "key": "esia",
        "short": "ESIA",
        "title": "ESIA",
        "body": "Project briefs, Terms of Reference, ESIA studies and the ESIA report for the project.",
        "href": "/services/environmental-social-impact-assessment",
        "link_label": "View ESIA service",
        "image": "/static/img/media/hero/environment.webp",
        "alt": "A field worker harvesting tea in a green rural landscape",
        "width": 1400,
        "height": 934,
    },
    {
        "key": "design",
        "short": "Design",
        "title": "Design",
        "body": "Concept, viability and detailed design for generation, networks, renewables and efficiency.",
        "href": "/services/design-development",
        "link_label": "Design development",
        "image": "/static/img/media/hero/renewable-energy.webp",
        "alt": "Solar panels installed across a rural hillside",
        "width": 1400,
        "height": 934,
    },
    {
        "key": "delivery",
        "short": "Delivery",
        "title": "Delivery",
        "body": "Procurement, supervision, construction monitoring and close-out through to handover.",
        "href": "/services/contract-administration",
        "link_label": "Contract administration and inspection",
        "image": "/static/img/media/hero/delivery-assurance.webp",
        "alt": "An engineering team reviewing drawings during project delivery",
        "width": 1400,
        "height": 934,
    },
]

PROJECT_MEDIA = [
    {
        "image": "/static/img/media/african-water-project.jpg",
        "alt": "African worker carrying a large pipe in a rural water project",
        "category": "Water systems",
    },
    {
        "image": "/static/img/media/african-solar-community.jpg",
        "alt": "African woman working beside a traditional rural home",
        "category": "Community infrastructure",
    },
    {
        "image": "/static/img/media/african-industrial-worker.jpg",
        "alt": "African industrial worker in a technical setting",
        "category": "Waste-to-energy",
    },
    {
        "image": "/static/img/media/african-solar-technician.jpg",
        "alt": "African technician installing solar panels on a rooftop",
        "category": "Solar water systems",
    },
    {
        "image": "/static/img/media/african-engineering-team.jpg",
        "alt": "African engineering team reviewing a project blueprint",
        "category": "Power policy",
    },
    {
        "image": "/static/img/media/african-technology-team.jpg",
        "alt": "African technology team collaborating in an office",
        "category": "Energy policy",
    },
    {
        "image": "/static/img/media/black-man-solar.jpg",
        "alt": "Black technician working with a solar panel",
        "category": "Utility-scale solar",
    },
    {
        "image": "/static/img/media/black-solar-engineer.jpg",
        "alt": "Black engineer working on solar energy equipment",
        "category": "Solar microgrid",
    },
    {
        "image": "/static/img/media/african-solar-worker.jpg",
        "alt": "African solar worker supporting renewable energy delivery",
        "category": "Programme review",
    },
    {
        "image": "/static/img/media/african-woman-technology.jpg",
        "alt": "African woman using technology outdoors",
        "category": "Energy evaluation",
    },
    {
        "image": "/static/img/media/african-electrician.jpg",
        "alt": "African female technician working on an electrical control panel",
        "category": "PV design review",
    },
    {
        "image": "/static/img/media/african-construction-team.jpg",
        "alt": "African construction workers building infrastructure",
        "category": "Solar backup",
    },
    {
        "image": "/static/img/media/black-renewable-team.jpg",
        "alt": "Two people silhouetted against wind turbines",
        "category": "Solar-wind hybrid",
    },
    {
        "image": "/static/img/media/black-technician-work.jpg",
        "alt": "Black technician working in a technical environment",
        "category": "Power generation",
    },
    {
        "image": "/static/img/media/black-woman-engineer.jpg",
        "alt": "Black woman engineer in a professional technical setting",
        "category": "Electrical design",
    },
    {
        "image": "/static/img/media/african-field-worker.jpg",
        "alt": "African field worker in a productive rural landscape",
        "category": "Implementation",
    },
]

SERVICE_GROUPS = [
    {"title": "Planning & assessment", "body": "Planning studies, investigations, feasibility and ESIA for power, energy and environmental projects.", "anchor": "planning"},
    {"title": "Design", "body": "Inception, concept, viability and detailed design for electrical power, energy and environment work.", "anchor": "design"},
    {"title": "Delivery", "body": "Procurement, supervision, construction monitoring and close-out through handover.", "anchor": "delivery"},
    {"title": "Management & assurance", "body": "Engineering management, principal agent duties, quality assurance and specialist support.", "anchor": "assurance"},
]

SERVICE_MEDIA = [
    {"image": "/static/img/media/policy-analysis.jpg", "alt": "Technical planning and project analysis documents"},
    {"image": "/static/img/media/african-field-worker.jpg", "alt": "Field assessment in a rural landscape"},
    {"image": "/static/img/media/african-engineering-team.jpg", "alt": "Engineering team agreeing a project brief"},
    {"image": "/static/img/media/africa-solar-landscape.jpg", "alt": "Solar installation used to test project viability"},
    {"image": "/static/img/media/african-electrician.jpg", "alt": "Electrical engineer inspecting a control panel"},
    {"image": "/static/img/media/implementation.jpg", "alt": "Engineer preparing procurement and construction documents"},
    {"image": "/static/img/media/african-construction-team.jpg", "alt": "Construction team delivering infrastructure works"},
    {"image": "/static/img/media/african-industrial-worker.jpg", "alt": "Site monitoring of technical equipment"},
    {"image": "/static/img/media/african-technology-team.jpg", "alt": "Project team completing handover documentation"},
    {"image": "/static/img/media/black-woman-engineer.jpg", "alt": "Engineer coordinating a multi-consultant project"},
    {"image": "/static/img/media/africa-power-lines.jpg", "alt": "Transmission infrastructure under client representation"},
    {"image": "/static/img/media/black-technician-work.jpg", "alt": "Technician supporting quality assurance checks"},
    {"image": "/static/img/media/african-solar-technician.jpg", "alt": "Lead engineer reviewing renewable energy works"},
    {"image": "/static/img/media/energy-framework.jpg", "alt": "Energy systems context for specialist engineering support"},
    {"image": "/static/img/media/african-woman-technology.jpg", "alt": "Health and safety awareness on an energy project"},
    {"image": "/static/img/media/african-engineering-team.jpg", "alt": "Engineering team supporting project proceedings"},
]

NAV = [
    {"label": "Home", "href": "/", "key": "home"},
    {"label": "About", "href": "/about", "key": "about"},
    {"label": "Services", "href": "/services", "key": "services"},
    {"label": "Projects", "href": "/projects", "key": "projects"},
    {"label": "Contact", "href": "/contact", "key": "contact"},
]

OFFICES = [
    {
        "name": "Lilongwe",
        "role": "Headquarters",
        "address_lines": ["Plot No. 43/793, Area 43", "P.O. Box 31208, Lilongwe 3", "Malawi"],
        "phone": "+265 888 107 134",
        "whatsapp": "265888107134",
    },
    {
        "name": "Mzuzu",
        "role": "Regional Office",
        "address_lines": ["Crisis Nursery Road 003", "Chimaliro, Mzuzu", "Malawi"],
        "phone": "+265 992 770 811",
        "whatsapp": "265992770811",
    },
]

STATS = [
    {"value": "2016", "label": "Established in Malawi"},
    {"value": "20+", "label": "Years combined expertise"},
    {"value": "16", "label": "Specialist services"},
    {"value": "16", "label": "Documented projects"},
]

VALUES = [
    {"title": "Professionalism", "body": "Independent, evidence-led engineering advice you can put your name to."},
    {"title": "Sustainability", "body": "Solutions that respect people, budgets and the environment for the long run."},
    {"title": "Quality", "body": "Rigorous design, review and documentation at every stage."},
    {"title": "Efficiency", "body": "Lean systems and lean delivery — more output from every kilowatt and every kwacha."},
    {"title": "Effectiveness", "body": "Outcomes measured against the client’s real objectives, not just deliverables."},
    {"title": "Satisfaction culture", "body": "We treat client satisfaction as a design requirement from day one."},
]

LEADERSHIP = [
    {
        "name": "Eng. Fredrick Munthali",
        "role": "Managing Partner",
        "focus": "Mechanical and Environmental Engineering",
        "experience": "20+ years",
        "image": "/static/img/Mr%20Fredrick%20Munthali.jpg",
        "bio": "Mechanical and environmental engineering specialist in industrial process and engineering, environmental protection and energy engineering.",
        "email": "munthali@fcceconsultingmw.com",
        "linkedin": "https://www.linkedin.com/in/fredrick-munthali-71045932/",
        "facebook": "https://www.facebook.com/fredrick.munthali.7",
        "credentials": [
            "MSc Environmental Engineering — University of Nottingham, United Kingdom",
            "BSc Mechanical Engineering — University of Malawi (The Polytechnic)",
        ],
    },
    {
        "name": "Eng. Dr. Collen Zalengera",
        "role": "Partner",
        "focus": "Electrical Power & Renewable Energy",
        "experience": "10+ years",
        "image": "/static/img/Dr%20Collen%20Zalengera.jpg",
        "bio": "Electrical power and renewable energy expert with more than 10 years of professional experience in the energy sector.",
        "email": "fzalengera@fcceconsultingmw.com",
        "linkedin": "https://mw.linkedin.com/in/eng-dr-collen-zalengera-r-eng-sre-phd-msc-bsc-01830a21",
        "facebook": "https://www.facebook.com/collen.zalengera",
        "credentials": [
            "PhD Renewable Energy Systems Development — Loughborough University, United Kingdom",
            "MSc Renewable Energy Systems Development — Loughborough University, United Kingdom",
            "BSc Electrical Engineering — University of Malawi (The Polytechnic)",
        ],
    },
]

SERVICES = [
    {
        "slug": "planning-studies",
        "group": "planning",
        "title": "Planning studies, investigations and assessments",
        "body": "Early studies that test whether a power, energy or environmental project should proceed.",
        "detail": "We help clients decide whether a generation, transmission, distribution, renewable energy, efficiency or environmental project should go ahead. The work covers site inspection, available data, technical options, integration with existing infrastructure, financial implications and the next project stages.",
        "scope": [
            "Consult with the client and inspect the project site",
            "Define the scope of work and gather drawings, data and plans",
            "Carry out preliminary investigation, routing, location and planning",
            "Assess existing electrical and energy infrastructure and how new works can connect",
            "Advise on statutory requirements, surveys, tests and further investigations",
            "Review financial and economic implications and outline next-stage timeframes",
        ],
        "stages": [
            "Briefing and site inspection",
            "Data gathering and preliminary investigation",
            "Options, feasibility and integration assessment",
            "Reporting and advice on the next stages",
        ],
        "deliverables": [
            "Collated project information",
            "Technical and financial feasibility report",
            "List of consents and approvals",
            "Schedule of surveys, tests and investigations",
            "Timeframes for upcoming deliverables",
        ],
    },
    {
        "slug": "environmental-social-impact-assessment",
        "group": "planning",
        "title": "Environmental and Social Impact Assessment (ESIA)",
        "body": "Project briefs, Terms of Reference, ESIA studies and the ESIA report.",
        "detail": "FCCE supports clients by developing project briefs and submitting them to the environmental regulatory authority to obtain the Terms of Reference for the Environmental and Social Impact Assessment (ESIA). Thereafter FCCE conducts the relevant ESIA studies and produces the ESIA report for the project.",
        "scope": [
            "Develop the project brief for the proposed works",
            "Submit the brief to the environmental regulatory authority",
            "Obtain the Terms of Reference for the ESIA",
            "Conduct the relevant environmental and social studies",
            "Produce the ESIA report for the project",
        ],
        "stages": [
            "Project brief preparation",
            "Submission and Terms of Reference",
            "ESIA studies",
            "ESIA report",
        ],
        "deliverables": [
            "Project brief",
            "Terms of Reference for the ESIA",
            "ESIA study findings",
            "ESIA report",
        ],
    },
    {
        "slug": "inception",
        "group": "design",
        "title": "Inception",
        "body": "Clarify client requirements, site conditions and the project brief before design begins.",
        "detail": "At inception we establish what the client needs from a power, energy or environmental project: objectives, constraints, site conditions, required surveys and the approvals that will shape later design.",
        "scope": [
            "Help develop a clear project brief",
            "Advise on procurement approach, rights, constraints and approvals",
            "Define the scope of services and the scope of work",
            "Inspect the site and identify surveys, tests and investigations needed for concept design",
            "Check available data, drawings and plans",
            "Advise on issues that could affect lifecycle cost",
        ],
        "stages": [
            "Client briefing and initiation meetings",
            "Site inspection and information review",
            "Scope, approvals and investigation schedule",
            "Agreement of services",
        ],
        "deliverables": [
            "Agreed scope of services and scope of work",
            "Report on site and functional requirements",
            "Schedule of surveys, tests and investigations",
            "Schedule of consents, approvals and timeframes",
        ],
    },
    {
        "slug": "concept-and-viability",
        "group": "design",
        "title": "Concept and viability",
        "body": "Turn the brief into a workable concept, preliminary design and view of project viability.",
        "detail": "We prepare the project concept for generation, networks, renewable energy, efficiency or environmental works: scope, scale, function, preliminary design, authority requirements, connections and cost estimates sufficient for a go-ahead decision.",
        "scope": [
            "Set concept design criteria and prepare the initial concept",
            "Advise on further surveys, tests and investigations",
            "Incorporate regulatory requirements, access, utilities and connections",
            "Prepare process and preliminary designs suitable for costing and approval",
            "Provide cost estimates and lifecycle costs where required",
        ],
        "stages": [
            "Concept criteria and initial design",
            "Regulatory and site constraints",
            "Preliminary design and costing",
            "Client and authority review",
        ],
        "deliverables": [
            "Concept design",
            "Process design where required",
            "Preliminary design",
            "Schedule of further investigations",
            "Cost estimates where required",
        ],
    },
    {
        "slug": "design-development",
        "group": "design",
        "title": "Design development",
        "body": "Develop the approved concept into detailed design, specifications and cost estimates.",
        "detail": "We take an approved concept through detailed design for electrical power, energy and environmental projects, including drawings, outline specifications, cost control and submissions for approval.",
        "scope": [
            "Incorporate client and authority requirements into the design",
            "Coordinate with other consultants’ designs",
            "Prepare design development drawings, technical details and outline specifications",
            "Review cost and prepare detailed construction estimates",
            "Submit design documentation for approval",
        ],
        "stages": [
            "Design coordination",
            "Detailed drawings and specifications",
            "Cost review",
            "Authority submission",
        ],
        "deliverables": [
            "Design development drawings",
            "Outline specifications",
            "Authority submission drawings and reports",
            "Detailed estimates of construction cost",
        ],
    },
    {
        "slug": "documentation-and-procurement",
        "group": "delivery",
        "title": "Documentation and procurement",
        "body": "Specifications, working drawings, tender documents and contractor selection.",
        "detail": "We prepare the documents needed to procure contractors for power, energy and environmental works, keep the design within budget, and help evaluate tenders and assemble contract documents.",
        "scope": [
            "Prepare specifications and working drawings",
            "Coordinate services design and check estimates against budget",
            "Formulate the procurement strategy and tender documents",
            "Assist with tender invitations, evaluation and recommendations",
            "Help prepare contract documentation and check proposed products against the design",
        ],
        "stages": [
            "Specifications and working drawings",
            "Procurement strategy",
            "Tender and evaluation",
            "Contract documentation",
        ],
        "deliverables": [
            "Specifications",
            "Working drawings",
            "Budget construction cost",
            "Tender documentation",
            "Tender evaluation report and recommendation",
            "Contract documentation",
        ],
    },
    {
        "slug": "contract-administration",
        "group": "delivery",
        "title": "Contract administration and inspection",
        "body": "Supervise construction, inspect the works and administer the contract through practical completion.",
        "detail": "During construction we administer the contract, inspect work against the design, review quality records, clarify details, support payment valuations and issue practical completion and defects lists.",
        "scope": [
            "Attend site handover and issue construction documentation",
            "Inspect the works and witness tests",
            "Clarify details and issue contract instructions",
            "Support financial control, variations and payment valuations",
            "Review contractor drawings, manuals and warranties",
            "Inspect for practical completion and compile defects lists",
        ],
        "stages": [
            "Site handover and documentation issue",
            "Inspection, testing and contract administration",
            "Payment and variation support",
            "Practical completion",
        ],
        "deliverables": [
            "Construction documentation and drawing register",
            "Contract instructions",
            "Financial control reports and payment valuations",
            "Practical completion and defects list",
            "Certificates of compliance where required",
        ],
    },
    {
        "slug": "construction-monitoring",
        "group": "delivery",
        "title": "Construction monitoring",
        "body": "Agree the right level of site monitoring so works can be checked before they are covered up.",
        "detail": "We agree with the client how often the site should be visited and how closely materials and workmanship should be checked. Monitoring can be periodic, part-time or full-time, depending on the works, location and quality risk.",
        "scope": [
            "Agree the level, frequency and duration of site visits",
            "Review materials, work procedures and completed work against the contract",
            "Provide design clarifications during construction",
            "Increase monitoring where quality risk requires it",
        ],
        "stages": [
            "Agree the monitoring arrangement",
            "Periodic, part-time or full-time site monitoring",
            "Review and clarification during construction",
        ],
        "deliverables": [
            "Agreed construction monitoring arrangement",
            "Site inspection records",
            "Technical clarifications",
            "Quality review comments",
        ],
    },
    {
        "slug": "close-out",
        "group": "delivery",
        "title": "Close-out",
        "body": "Complete handover with defects closed, as-built records, manuals and final accounts.",
        "detail": "At close-out we verify defect rectification, assemble operating information and as-built records, and complete the final documentation needed to operate the power, energy or environmental asset.",
        "scope": [
            "Inspect and verify rectification of defects",
            "Review completion valuations and certificates",
            "Prepare or procure operating manuals, guarantees and warranties",
            "Prepare or procure as-built drawings and documentation",
            "Conclude final accounts where relevant",
        ],
        "stages": [
            "Defects close-out",
            "Handover documentation",
            "Final account",
        ],
        "deliverables": [
            "Completion lists",
            "Operations and maintenance manuals, guarantees and warranties",
            "As-built drawings and documentation",
            "Final accounts",
        ],
    },
    {
        "slug": "engineering-management",
        "group": "assurance",
        "title": "Engineering management services",
        "body": "Lead a multi-consultant team from project brief through design, procurement, construction and close-out.",
        "detail": "Where FCCE acts as principal consultant, we coordinate other consultants, programmes, approvals and reporting so the client has one engineering lead across the project stages.",
        "scope": [
            "Facilitate the project brief, procurement policy and consultant appointments",
            "Coordinate concept, design and documentation programmes",
            "Manage procurement recommendations and contract assembly",
            "Monitor construction progress, payments, claims and completion",
            "Coordinate close-out documents and the project close-out report",
        ],
        "stages": [
            "Inception and consultant coordination",
            "Concept, design and procurement",
            "Construction administration",
            "Close-out",
        ],
        "deliverables": [
            "Project brief and agreed scopes",
            "Programmes and meeting records",
            "Tender recommendations and contract documents",
            "Progress reports and payment certificates",
            "Project close-out report",
        ],
    },
    {
        "slug": "principal-agent",
        "group": "assurance",
        "title": "Principal agent of the client",
        "body": "Act for the client during procurement and construction, alongside the normal engineering role.",
        "detail": "When appointed as principal agent, we represent the client in procurement and construction: strategy, tender process, site handover, programme, payments, claims and close-out.",
        "scope": [
            "Agree procurement strategy and programme",
            "Help manage tendering and recommend contractors",
            "Arrange site handover and administer construction documentation",
            "Monitor programme, quality, cost variations and claims",
            "Issue completion documents and coordinate final accounts",
        ],
        "stages": [
            "Procurement",
            "Construction administration",
            "Close-out",
        ],
        "deliverables": [
            "Procurement programme",
            "Contract documentation",
            "Payment certificates and progress reports",
            "Practical completion certificate",
            "Project close-out report",
        ],
    },
    {
        "slug": "quality-assurance",
        "group": "assurance",
        "title": "Quality assurance",
        "body": "Set and monitor a quality system for the project, over and above routine site inspection.",
        "detail": "Where the client wants a defined quality management or quality assurance service, we agree the system in writing and apply it alongside construction monitoring.",
        "scope": [
            "Define the quality assurance service with the client",
            "Agree procedures with consultants and contractors",
            "Monitor implementation during design and construction",
        ],
        "stages": [
            "Agree the quality arrangement",
            "Monitor implementation",
            "Report on quality performance",
        ],
        "deliverables": [
            "Agreed quality assurance arrangements",
            "Quality monitoring records",
            "Quality reports",
        ],
    },
    {
        "slug": "lead-professional-engineer",
        "group": "assurance",
        "title": "Lead professional engineer",
        "body": "Lead a team of engineers in the same discipline and coordinate design, programme and cost.",
        "detail": "If the client appoints FCCE to lead a joint venture or team of engineers, we take responsibility for overall administration, design coordination, programming and financial control of the engineering services.",
        "scope": [
            "Administer all sections of the engineering services",
            "Coordinate design, programme and financial control",
            "Process payment certificates or recommendations",
        ],
        "stages": [
            "Team coordination",
            "Design and cost control",
            "Payment recommendations",
        ],
        "deliverables": [
            "Coordinated engineering programme",
            "Integrated design information",
            "Payment certificates or recommendations",
        ],
    },
    {
        "slug": "additional-specialist-services",
        "group": "assurance",
        "title": "Additional specialist services",
        "body": "Surveys, specialist investigations, valuations, wayleaves and other agreed support beyond standard services.",
        "detail": "Some tasks sit outside the standard appointment and are agreed in writing when needed. These can include surveys and tests, valuations, wayleaves, extra authority approvals, specialist manuals, tariff reviews and other support for power, energy and environmental projects.",
        "scope": [
            "Topographical, environmental and laboratory investigations arranged for the client",
            "Valuations, wayleaves and arrangements for services or infrastructure",
            "Extra work arising from authority decisions or project scope changes",
            "Specialist manuals, record drawings, tariff reviews and targeted procurement support",
        ],
        "stages": [
            "Agree the additional scope in writing",
            "Carry out the specialist task",
            "Report and hand over the agreed outputs",
        ],
        "deliverables": [
            "Investigation and survey reports",
            "Valuation or authority submission documents",
            "Specialist manuals or record drawings",
            "Other outputs agreed for the assignment",
        ],
    },
    {
        "slug": "health-and-safety-support",
        "group": "assurance",
        "title": "Health and safety support",
        "body": "Help the client meet health and safety duties on electrical power, energy and environmental projects.",
        "detail": "Where the client asks FCCE to support health and safety duties, we arrange for the contractor to provide evidence of compliance and carry out the agreed client-side duties for the project.",
        "scope": [
            "Arrange documentary evidence of contractor health and safety compliance",
            "Carry out agreed client-side health and safety duties",
        ],
        "stages": [
            "Agree the health and safety appointment",
            "Monitor contractor compliance evidence",
            "Report to the client",
        ],
        "deliverables": [
            "Compliance records",
            "Health and safety reports",
        ],
    },
    {
        "slug": "proceedings-support",
        "group": "assurance",
        "title": "Proceedings and statutory support",
        "body": "Support statutory approvals and, where agreed, mediation, arbitration or related proceedings.",
        "detail": "Where agreed, we help with statutory approvals, licences or permits, and support the client in mediation, arbitration or similar proceedings connected with the engineering works.",
        "scope": [
            "Assist with statutory approvals, licences or permits",
            "Support contemplated or actual mediation, arbitration or related proceedings",
            "Attend hearings or similar bodies where the client requires it",
        ],
        "stages": [
            "Agree the support required",
            "Prepare technical input",
            "Attend or support the proceedings",
        ],
        "deliverables": [
            "Technical submissions",
            "Supporting reports",
            "Attendance records where required",
        ],
    },
]

DELIVERABLES = [
    "Technical and financial feasibility reports",
    "Project briefs",
    "ESIA Terms of Reference support and ESIA reports",
    "Concept and preliminary designs",
    "Design development drawings and specifications",
    "Cost estimates",
    "Tender documentation and evaluation reports",
    "Construction monitoring and inspection records",
    "Practical completion and defects lists",
    "As-built drawings and operating manuals",
    "Project close-out reports",
]

FEATURED_SERVICE_SLUGS = (
    "environmental-social-impact-assessment",
    "planning-studies",
    "design-development",
    "documentation-and-procurement",
    "contract-administration",
    "construction-monitoring",
)

for _service, _media in zip(SERVICES, SERVICE_MEDIA):
    _service["image"] = _media["image"]
    _service["alt"] = _media["alt"]

FEATURED_SERVICES = [
    next(service for service in SERVICES if service["slug"] == slug)
    for slug in FEATURED_SERVICE_SLUGS
]

for _stat in STATS:
    if _stat["label"] == "Specialist services":
        _stat["value"] = str(len(SERVICES))

SERVICE_REDIRECTS = {
    "feasibility-studies": "planning-studies",
    "environmental-assessments": "environmental-social-impact-assessment",
    "system-design": "design-development",
    "design-review": "design-development",
    "procurement-support": "documentation-and-procurement",
    "construction-supervision": "contract-administration",
    "project-management": "engineering-management",
    "environmental-management": "environmental-social-impact-assessment",
}

CLIENTS = [
    {"title": "Companies", "body": "Private and public companies requiring engineering, energy or environmental advice."},
    {"title": "Public sector", "body": "Government departments, utilities and public agencies delivering national programmes."},
    {"title": "Private sector", "body": "Commercial and industrial organisations investing in reliable, lower-cost energy."},
    {"title": "NGOs", "body": "Non-governmental organisations running energy access and climate programmes."},
    {"title": "Individuals", "body": "Private clients seeking independent technical guidance."},
    {"title": "Country governments", "body": "National programmes and projects implemented across Malawi and the region."},
    {"title": "Financial institutions", "body": "Banks and lenders requiring technical due diligence and verification."},
    {"title": "Insurance companies", "body": "Insurers seeking independent technical assessment and specialist support."},
    {"title": "Development financiers", "body": "Development banks and financing partners investing in sustainable projects."},
    {"title": "Contractors", "body": "Implementation partners requiring design, supervision and technical assurance."},
]

PROJECTS = [
    {"year": "2011–2013", "client": "World Vision", "title": "Maintenance and sustainability assessment of the Malawi World Vision–Danone water supply project", "location": "Zomba and Mzimba, Malawi", "summary": "Maintenance and sustainability assessments of water supply systems powered by photovoltaic solar water pumps."},
    {"year": "2011–2012", "client": "World Vision Malawi", "title": "Sustainability assessment and redesign of solar-powered community water supply systems", "location": "Zomba and Mzimba, Malawi", "summary": "Assessment of solar-powered community water supply systems and development of redesign solutions to improve performance and long-term operation."},
    {"year": "2013–2018", "client": "GEBIS Energy", "title": "Development of a 10 MW waste-to-energy power plant", "location": "Malawi", "summary": "Technical and economic feasibility assessments, environmental studies and financial modelling, including support for Power Purchase Agreement negotiations.", "scope_items": ["Technical and economic feasibility assessments", "Environmental studies", "Financial modelling", "Support for Power Purchase Agreement negotiations"]},
    {"year": "2014", "client": "World Vision", "title": "Design of a solar-powered water supply system in Dedza", "location": "Dedza, Malawi", "summary": "Design of a solar-powered water supply system and preparation of the schedule of materials required for implementation."},
    {"year": "2015", "client": "Malawi Energy Regulatory Authority", "title": "Power sector regulation and policy analysis", "location": "Malawi", "summary": "Analysis of Malawi’s power sector, focusing on regulatory and policy matters."},
    {"year": "2016", "client": "Oxfam Malawi", "title": "Review of Malawi’s energy policy and legal framework", "location": "Malawi", "summary": "Examination of Malawi’s energy policy and legal framework, identifying gaps and proposing possible solutions."},
    {"year": "2016–2018", "client": "Electricity Generation Company of Malawi", "title": "Development of solar power plants for Likoma and Chizumulu Islands", "location": "Likoma and Chizumulu Islands, Malawi", "summary": "Technical and economic feasibility assessments, engineering design, financial modelling and environmental studies for a 1 MW Likoma Island plant and a 500 kW Chizumulu Island plant.", "scope_items": ["Technical and economic feasibility assessments", "Engineering design", "Financial modelling", "Environmental studies", "1 MW plant for Likoma Island", "500 kW plant for Chizumulu Island"]},
    {"year": "2017", "client": "Community Energy Malawi", "title": "Design of an 80 kW solar photovoltaic microgrid for Sitolo Village", "location": "Sitolo Village, Malawi", "summary": "Engineering design, financial modelling and an environmental scoping study for an 80 kW solar photovoltaic microgrid.", "scope_items": ["Engineering design", "Financial modelling", "Environmental scoping study", "80 kW solar photovoltaic microgrid"]},
    {"year": "2017", "client": "Practical Action Southern Africa", "title": "Mid-term review of solar microgrid projects in Zimbabwe and Malawi", "location": "Zimbabwe and Malawi", "summary": "Mid-term review of solar microgrid projects ranging from 25 kW to 100 kW under the Sustainable Energy for Rural Communities programme."},
    {"year": "May–June 2017", "client": "Practical Action Southern Africa", "title": "Evaluation of the Sustainable Energy for Rural Communities programme", "location": "Zimbabwe and Malawi", "summary": "Mid-term evaluation of mini-grid-based sustainable energy projects implemented under the Sustainable Energy for Rural Communities (SE4RC) programme."},
    {"year": "2018", "client": "M & E Consulting Engineers", "title": "Review and redesign of the photovoltaic system at the Malawi Energy Regulatory Authority House", "location": "Malawi", "summary": "Review and redesign of the photovoltaic solar power system at the Malawi Energy Regulatory Authority House, with a stated capacity of 72.8 kW."},
    {"year": "2018", "client": "Malawi Revenue Authority", "title": "Energy audit and design of solar backup systems for Malawi Revenue Authority stations", "location": "Malawi", "summary": "Energy audits and design of backup solar photovoltaic systems for 42 Malawi Revenue Authority stations across the country."},
    {"year": "2018", "client": "National Commission for Science and Technology", "title": "Design of a 4 kW solar-wind hybrid system for milk cooling", "location": "Matapwata, Malawi", "summary": "Design of a 4 kW solar-wind hybrid energy system to support milk cooling operations for the Matapwata Bulking Group."},
    {"year": "2018", "client": "UR Energy", "title": "Financial modelling of a 72.8 MW combined-cycle gas turbine and organic Rankine cycle power plant", "location": "Malawi", "summary": "Financial modelling for a proposed 72.8 MW power plant incorporating Combined-Cycle Gas Turbine and Organic Rankine Cycle technologies."},
    {"year": "October–November 2019", "client": "Sempha Investments Co. Ltd", "title": "Electrical design services for Sempha Investments", "location": "Malawi", "summary": "Electrical power calculations, equipment selection, single-line diagrams, bills of quantities and design reports."},
    {"year": "October 2018–September 2019", "client": "Malawi Revenue Authority", "title": "Nationwide energy audits, solar backup system design and installation supervision", "location": "Malawi", "summary": "Joint venture with Prism Consultants. FC Consulting Engineers provided the Team Leader for energy audits, solar system design, ESIA and implementation supervision at all 42 stations and ports."},
]

FEATURED_PROJECT_INDICES = (6, 7, 2)


def _project_slug(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


FEATURED_PROJECTS = [
    {**PROJECTS[index], **PROJECT_MEDIA[index], "slug": _project_slug(PROJECTS[index]["title"])}
    for index in FEATURED_PROJECT_INDICES
]
PROJECT_CATALOGUE = FEATURED_PROJECTS + [
    {**project, **PROJECT_MEDIA[index], "slug": _project_slug(project["title"])}
    for index, project in enumerate(PROJECTS)
    if index not in FEATURED_PROJECT_INDICES
]

# Simplified continent outline in the same projection as the project pins.
# Places below are named in the project record; coordinates locate those names,
# they do not add assignments.
AFRICA_PATH = (
    "M25.9,165.4 L32.9,121.6 L58.8,91.5 L88.2,56.4 L119.4,23.4 L160.0,17.5 "
    "L200.6,10.7 L257.7,8.8 L269.8,40.9 L261.2,66.2 L285.4,54.5 L345.9,52.5 "
    "L390.9,62.3 L454.9,65.2 L472.2,102.2 L477.4,141.1 L494.7,180.0 L523.2,218.9 "
    "L546.6,249.1 L588.1,257.8 L615.8,254.9 L607.1,282.2 L575.1,306.5 L551.8,348.3 "
    "L534.5,384.3 L529.3,433.0 L515.5,469.0 L522.4,510.8 L493.0,544.9 L479.1,585.7 "
    "L457.5,624.6 L425.5,677.2 L394.4,699.6 L347.7,708.3 L332.1,700.5 L326.9,676.2 "
    "L316.5,647.0 L295.8,585.7 L278.5,537.1 L273.3,471.9 L288.9,452.4 L280.2,423.2 "
    "L256.0,381.4 L252.5,346.4 L245.6,326.9 L209.3,315.2 L160.0,323.0 L131.5,319.1 "
    "L105.5,325.0 L89.9,307.5 L55.4,289.9 L32.9,251.0 L27.7,227.7 L31.1,206.3 L25.9,165.4 Z"
)
AFRICA_VIEWBOX = "0 0 640 720"
# Local map of Malawi, where every named project place in the record sits.
MALAWI_VIEWBOX = "0 0 360 640"
_MALAWI_OUTLINE = (
    (33.85, -9.65), (34.55, -10.2), (34.3, -11.4), (35.35, -12.15), (34.95, -12.9),
    (35.6, -14.2), (35.95, -15.6), (35.45, -16.95), (34.7, -17.12), (33.9, -16.2),
    (33.15, -14.85), (32.15, -13.95), (32.15, -12.55), (33.25, -11.0), (33.7, -9.95),
    (33.85, -9.65),
)

_MAP_LON0, _MAP_LON1 = 32.55, 35.95
_MAP_LAT1, _MAP_LAT0 = -9.6, -17.15
_MAP_W, _MAP_H = 360.0, 640.0

_PLACE_SEEDS = [
    {"id": "mzimba", "name": "Mzimba", "detail": "Malawi", "lat": -11.900, "lon": 33.600, "tokens": ("Mzimba",)},
    {"id": "islands", "name": "Likoma and Chizumulu Islands", "detail": "Malawi", "lat": -12.043, "lon": 34.679, "tokens": ("Likoma", "Chizumulu")},
    {"id": "sitolo", "name": "Sitolo Village", "detail": "Malawi", "lat": -13.800, "lon": 32.893, "tokens": ("Sitolo",)},
    {"id": "dedza", "name": "Dedza", "detail": "Malawi", "lat": -14.378, "lon": 34.333, "tokens": ("Dedza",)},
    {"id": "zomba", "name": "Zomba", "detail": "Malawi", "lat": -15.385, "lon": 35.318, "tokens": ("Zomba",)},
    {"id": "matapwata", "name": "Matapwata", "detail": "Malawi", "lat": -15.951, "lon": 35.192, "tokens": ("Matapwata",)},
]


def _map_xy(lon: float, lat: float) -> tuple[float, float]:
    x = (lon - _MAP_LON0) / (_MAP_LON1 - _MAP_LON0) * _MAP_W
    y = (_MAP_LAT1 - lat) / (_MAP_LAT1 - _MAP_LAT0) * _MAP_H
    return x, y


def _place_matches(place: dict, project: dict) -> bool:
    haystack = f"{project['location']} {project['title']}".lower()
    return any(token.lower() in haystack for token in place["tokens"])


def _public_project(project: dict) -> dict:
    return {
        "title": project["title"],
        "slug": project["slug"],
        "year": project["year"],
        "client": project["client"],
        "location": project["location"],
    }


def _build_map():
    pins = []
    for place in _PLACE_SEEDS:
        projects = [_public_project(item) for item in PROJECT_CATALOGUE if _place_matches(place, item)]
        if not projects:
            continue
        x, y = _map_xy(place["lon"], place["lat"])
        pins.append({
            "id": place["id"],
            "name": place["name"],
            "detail": place["detail"],
            "x": round(x, 1),
            "y": round(y, 1),
            "left": round(x / _MAP_W * 100, 2),
            "top": round(y / _MAP_H * 100, 2),
            "projects": projects,
        })
    links = []
    seen = set()
    by_id = {pin["id"]: pin for pin in pins}
    for project in PROJECT_CATALOGUE:
        matched = [place["id"] for place in _PLACE_SEEDS if _place_matches(place, project) and place["id"] in by_id]
        for start, end in zip(matched, matched[1:]):
            key = tuple(sorted((start, end)))
            if key in seen:
                continue
            seen.add(key)
            links.append({
                "x1": by_id[start]["x"], "y1": by_id[start]["y"],
                "x2": by_id[end]["x"], "y2": by_id[end]["y"],
            })
    placed_slugs = {project["slug"] for pin in pins for project in pin["projects"]}
    unplaced = [_public_project(item) for item in PROJECT_CATALOGUE if item["slug"] not in placed_slugs]
    return pins, links, unplaced


def _malawi_path() -> str:
    commands = []
    for index, (lon, lat) in enumerate(_MALAWI_OUTLINE):
        x, y = _map_xy(lon, lat)
        commands.append(("M" if index == 0 else "L") + f"{x:.1f},{y:.1f}")
    return " ".join(commands) + " Z"


MALAWI_PATH = _malawi_path()
MAP_PINS, MAP_LINKS, MAP_UNPLACED = _build_map()
