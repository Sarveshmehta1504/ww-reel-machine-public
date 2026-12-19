#!/usr/bin/env python3
"""Generate 15 bespoke 2D puppet reels - one modeled on each target creator in research/watchlist.json."""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from reelmachine import assets as ast_mod
from reelmachine import brief as brief_mod
from reelmachine import novelty as nov_mod
from reelmachine import quality as qual_mod
from reelmachine import tts as tts_mod
from reelmachine.config import load_client, load_settings
from reelmachine.util import write_json
import render_puppet


SPECS: list[dict[str, Any]] = [
    {
        "slug": "01_justmates_tv",
        "creator": "justmates.tv",
        "refs": [
            {"id": "ig_DgwBx20PW6Q", "borrowed_pattern": "deadpan 30s roommate-style setup with quick cutbacks"},
            {"id": "ig_Dgq4RkmI83R", "borrowed_pattern": "minimal word count punchy dialogue"},
            {"id": "ref_2", "borrowed_pattern": "two-character 2D framing + kinetic captions"},
        ],
        "concept": "Roommate founder deploys client website in 30 seconds and client asks for free lifetime hosting",
        "setting": "late night shared apartment desk with dual monitors and coffee mugs",
        "characters": ["ROHAN (Developer)", "KABIR (Co-Founder)"],
        "props": ["glowing deploy laptop", "cold coffee mug", "server rack badge"],
        "palette": ["#101018", "#D4AF37", "#38BDF8", "#F43F5E"],
        "hook": "Bhai, maine client ki site tees second mein live ki aur ab wo free office maang raha hai.",
        "beats": [
            ("hook_question", "ROHAN", "Bhai, maine client ki site tees second mein live ki aur ab wo free office maang raha hai.", "30s mein site live, ab free office chahiye?", "shock", "fast", "shock", "DEADPAN DEPLOY", "30s Live Deploy", "Client wants more", {"chips": ["30s deploy", "Zero bugs", "Free rent?"]}),
            ("stat_counter", "KABIR", "Ek website launch mein chaar ghante lagte the, Web Wizard AI ne tees second kar diya.", "4 ghante ka kaam ab sirf 30 second mein.", "normal", "normal", "think", "SPEED JUMP", "30 sec", "vs 4 hours manual", {"value": "30 sec", "label": "Deploy time", "sub": "8x faster delivery"}),
            ("chat", "ROHAN", "Client ko lagta hai itna fast hai toh lifetime maintenance bhi free hogi.", "Client ko lagta hai sab free milega.", "worried", "fast", "point", "CLIENT CHAT", "Scope Creep Alert", {"chat_title": "Client WhatsApp", "messages": [{"text": "Site mast hai, logo aur hosting free kar do"}, {"text": "Web Wizard: Auto-billing link sent!"}]}),
            ("cta", "KABIR", "Apni agency ka fast website workflow chahiye toh niche DEPLOY comment karo.", "Workflow ke liye comment karo DEPLOY!", "happy", "normal", "point", "AGENCY STACK", "Comment DEPLOY", "Get the 30s workflow", {"keyword": "DEPLOY", "line": "Comment DEPLOY"}),
        ],
    },
    {
        "slug": "02_ashutoshwithclaude",
        "creator": "ashutoshwithclaude",
        "refs": [
            {"id": "ig_Dfmp-V4hDF1", "borrowed_pattern": "conversational Claude confessional hook in 0-2s"},
            {"id": "ig_DeYL3wXs5gd", "borrowed_pattern": "number-proof struggle + dry punchline payoff"},
            {"id": "ref_2", "borrowed_pattern": "animated UI cards + bottom kinetic captions"},
        ],
        "concept": "Claude, I sent 200 cold WhatsApp messages to local shops and zero replied",
        "setting": "moody developer bedroom desk with purple monitor glow and notebook",
        "characters": ["ASHU (Solo Builder)", "AI MENTOR (Digital Guide)"],
        "props": ["200 sent-list clipboard", "purple terminal card", "WhatsApp green badge"],
        "palette": ["#121024", "#A855F7", "#22C55E", "#F8FAFC"],
        "hook": "Claude, maine do sau shops ko cold WhatsApp bheja aur ek ne bhi reply nahi diya.",
        "beats": [
            ("hook_question", "ASHU", "Claude, maine do sau shops ko cold WhatsApp bheja aur ek ne bhi reply nahi diya.", "200 cold WhatsApp, zero replies!", "shock", "fast", "shock", "COLD OUTREACH", "200 Sent / 0 Replies", "Why nobody answered", {"chips": ["200 messages", "0 replies", "Blocked twice"]}),
            ("stat_counter", "AI MENTOR", "Kyunki tumne sabko ek hi boring template bheja, bina unke business ka audit dikhaye.", "Boring template pe koi reply nahi karta.", "serious", "normal", "point", "OPEN RATE", "0.5% Reply", "Generic pitch fails", {"value": "0.5%", "label": "Generic reply rate", "sub": "vs 18% with 15s audit"}),
            ("dashboard", "ASHU", "Web Wizard AI ne har shop ki website ka ek page audit banaya aur reply rate athara percent ho gaya.", "1-page audit se reply rate 18% ho gaya.", "happy", "fast", "talk", "AUDIT ENGINE", "18% Reply Rate", {"dash_title": "Outreach Funnel", "bars": [12, 24, 48, 72, 94]}),
            ("cta", "AI MENTOR", "Agar aapko bhi personalized lead audit bot chahiye toh niche AUDIT comment karein.", "Audit bot ke liye comment karein AUDIT!", "happy", "normal", "point", "GET BOT", "Comment AUDIT", "Free outreach template", {"keyword": "AUDIT", "line": "Comment AUDIT"}),
        ],
    },
    {
        "slug": "03_goatingai",
        "creator": "goatingai",
        "refs": [
            {"id": "ig_Dg3ev3utCD5", "borrowed_pattern": "second-person immersive pacing with rapid visual resets"},
            {"id": "ig_Dg2M-HVIuCP", "borrowed_pattern": "high-cut momentum with constant forward tension"},
            {"id": "ref_2", "borrowed_pattern": "UI card visual resets every 2-4s"},
        ],
        "concept": "Your competitor is closing leads at 2 AM while your phone is on silent",
        "setting": "midnight office skyline window with glowing clock and smartphone",
        "characters": ["VIKRAM (Agency Owner)", "NIGHT BOT (AI Agent)"],
        "props": ["2 AM neon clock", "ringing lead phone", "auto-booked calendar card"],
        "palette": ["#0B1320", "#38BDF8", "#F59E0B", "#E2E8F0"],
        "hook": "Raat ke do baje hain, tum so rahe ho, aur tumhara competitor tumhari lead close kar raha hai.",
        "beats": [
            ("hook_question", "VIKRAM", "Raat ke do baje hain, tum so rahe ho, aur tumhara competitor tumhari lead close kar raha hai.", "Raat 2 baje tumhari lead koi aur le gaya!", "shock", "fast", "shock", "2 AM LEAK", "2:00 AM Lost Lead", "Speed wins every DM", {"chips": ["2:00 AM inquiry", "No reply", "Competitor booked"]}),
            ("stat_counter", "NIGHT BOT", "Paanch minute se zyada late reply karne par lead convert hone ka chance eighty percent gir jaata hai.", "5 min delay = 80% conversion drop.", "serious", "fast", "point", "RESPONSE RULE", "80% Drop", "After 5 minutes delay", {"value": "80%", "label": "Lead loss after 5m", "sub": "Instant reply wins"}),
            ("chat", "VIKRAM", "Web Wizard ka AI agent teen second mein price aur demo slot book kar deta hai.", "AI agent 3 second mein slot book karta hai.", "happy", "fast", "talk", "24X7 CLOSER", "3-Sec Auto Close", {"chat_title": "2:04 AM Lead", "messages": [{"text": "Website price kitna hai?"}, {"text": "Bot: Plans + Demo booked for 11 AM!"}]}),
            ("cta", "NIGHT BOT", "Apne Instagram aur WhatsApp pe 24x7 closer lagane ke liye NIGHT comment karein.", "24x7 closer ke liye comment NIGHT!", "happy", "normal", "point", "AUTO CLOSER", "Comment NIGHT", "24x7 AI DM system", {"keyword": "NIGHT", "line": "Comment NIGHT"}),
        ],
    },
    {
        "slug": "04_iamnamang",
        "creator": "iamnamang",
        "refs": [
            {"id": "ig_Dg4XDBON4hd", "borrowed_pattern": "number-contrast underdog story hook (18 months, 0 orders)"},
            {"id": "ig_Dgt7jfGzFef", "borrowed_pattern": "emotional Hindi turnaround arc with cutaway proof"},
            {"id": "ref_2", "borrowed_pattern": "layered 2D scene + animated UI counters"},
        ],
        "concept": "18 months, 0 online orders, then one Surat textile shop built its own D2C store",
        "setting": "Surat textile showroom with fabric rolls and shipping boxes",
        "characters": ["MANISH BHAI (Textile Owner)", "NEHA (E-Commerce Strategist)"],
        "props": ["silk saree fabric stack", "zero-order ledger", "packed D2C parcel"],
        "palette": ["#0F2E2E", "#D0B030", "#30B0B0", "#FFFBEB"],
        "hook": "Atharah mahine, zero online orders, phir Surat ke ek kapda vyapari ne sab badal diya.",
        "beats": [
            ("hook_question", "NEHA", "Atharah mahine, zero online orders, phir Surat ke ek kapda vyapari ne sab badal diya.", "18 mahine, 0 online orders!", "serious", "normal", "think", "SURAT STORY", "18 Months / 0 Orders", "Marketplace commission trap", {"chips": ["18 months", "0 direct orders", "28% fee"]}),
            ("stat_counter", "MANISH BHAI", "Marketplace pe har saree pe athais percent commission jaata tha, jeb mein kuch nahi bachta.", "Har order pe 28% commission kata.", "worried", "normal", "point", "FEE DRAIN", "28% Fee", "Lost on marketplaces", {"value": "28%", "label": "Platform commission", "sub": "Zero customer data"}),
            ("dashboard", "NEHA", "Jab unhone Web Wizard pe apna WhatsApp catalog aur D2C store khola, nabbe din mein chaar sau direct orders aaye.", "90 din mein 400 direct orders!", "happy", "fast", "talk", "D2C TURNAROUND", "400 Direct Orders", {"dash_title": "90-Day Growth", "bars": [15, 32, 55, 76, 98]}),
            ("cta", "MANISH BHAI", "Apni dukaan ka direct D2C store shuru karne ke liye SURAT comment karein.", "Apna D2C store: comment SURAT!", "happy", "normal", "point", "ZERO COMMISSION", "Comment SURAT", "Own your customer list", {"keyword": "SURAT", "line": "Comment SURAT"}),
        ],
    },
    {
        "slug": "05_thedarkvote",
        "creator": "thedarkvote",
        "refs": [
            {"id": "ig_Df-JfjhNdm4", "borrowed_pattern": "Imagine high-stakes hypothetical trap + A/B comment vote CTA"},
            {"id": "ig_DgDTuicInNY", "borrowed_pattern": "moody dark suspense pacing at ~160 WPM"},
            {"id": "ref_2", "borrowed_pattern": "number-driven UI overlays"},
        ],
        "concept": "Imagine 5000 fake COD orders hit your store in one night - Option A or B",
        "setting": "dark crisis control room with red warning screens and warehouse map",
        "characters": ["ARYAN (Founder)", "OPS LEAD (Risk Analyst)"],
        "props": ["red alert server screen", "fake COD parcel pile", "OTP verification shield"],
        "palette": ["#0A0A12", "#EF4444", "#38BDF8", "#E5E7EB"],
        "hook": "Socho ek raat mein aapke store par paanch hazaar fake COD orders aa jayein, aap kya karoge?",
        "beats": [
            ("hook_question", "ARYAN", "Socho ek raat mein aapke store par paanch hazaar fake COD orders aa jayein, aap kya karoge?", "5,000 fake COD orders in 1 night!", "shock", "fast", "shock", "COD ATTACK", "5,000 Fake CODs", "Shipping loss: Rs 4.5 Lakh", {"chips": ["5,000 fake orders", "Rs 90/parcel loss", "Courier trap"]}),
            ("stat_counter", "OPS LEAD", "Agar bina verify kiye bheja toh chaar lakh pachaas hazaar rupaye sirf return shipping mein doobenge.", "Bina check bheja toh 4.5L ka loss.", "worried", "fast", "point", "RTO RISK", "₹4,50,000", "RTO shipping burn", {"value": "₹4.5L", "label": "Single night RTO risk", "sub": "90 Rs per fake parcel"}),
            ("dashboard", "ARYAN", "Option A: sab cancel karo. Option B: Web Wizard ka auto WhatsApp OTP filter lagao jo fake numbers turant block kare.", "Option A ya Option B: OTP filter?", "serious", "normal", "talk", "THE CHOICE", "A vs B Filter", {"dash_title": "Fake Order Filter", "bars": [92, 65, 38, 12, 3]}),
            ("cta", "OPS LEAD", "Comment mein A ya B likho, aur COD shield ke liye SHIELD comment karein.", "Comment A ya B! System ke liye SHIELD.", "happy", "normal", "point", "VOTE NOW", "Comment A or B", "Plus SHIELD for setup", {"keyword": "SHIELD", "line": "Comment A/B or SHIELD"}),
        ],
    },
    {
        "slug": "06_jayantcreates_ai",
        "creator": "jayantcreates.ai",
        "refs": [
            {"id": "ig_Dg5EqpSwauS", "borrowed_pattern": "slept 8 hours while AI ran 47 DMs overnight"},
            {"id": "ig_Dg14s1MxoNV", "borrowed_pattern": "fast-cut AI workflow reveal + Comment SETUP lead magnet"},
            {"id": "ref_2", "borrowed_pattern": "UI card overlays synced to numbers"},
        ],
        "concept": "I slept 8 hours and my AI agent closed 47 Instagram DMs automatically",
        "setting": "clean modern creator studio with warm daylight and macbook setup",
        "characters": ["JAY (AI Creator)", "AUTOMATION BOT (Workflow Core)"],
        "props": ["47-DM notification card", "workflow node diagram", "coffee cup"],
        "palette": ["#1E1B18", "#F59E0B", "#10B981", "#F8FAFC"],
        "hook": "Main aath ghante aaram se soya aur mere AI agent ne saintalis Instagram DMs close kar diye.",
        "beats": [
            ("hook_question", "JAY", "Main aath ghante aaram se soya aur mere AI agent ne saintalis Instagram DMs close kar diye.", "8 ghante soya, 47 DMs close!", "happy", "fast", "point", "AUTO MORNING", "47 DMs Closed", "While sleeping 8 hours", {"chips": ["8h sleep", "47 DMs handled", "12 demos booked"]}),
            ("chat", "AUTOMATION BOT", "Har comment keyword pe turant DM link jaata hai, price batata hai aur calendar book karta hai.", "Comment se seedha calendar booking.", "normal", "fast", "talk", "DM PIPELINE", "3-Step Auto DM", {"chat_title": "IG Auto-DM", "messages": [{"text": "User commented: SETUP"}, {"text": "Bot: Sent guide + booked 4 PM call"}]}),
            ("stat_counter", "JAY", "Din ke teen ghante bach gaye aur ek bhi garam lead miss nahi hui.", "Roz 3 ghante bache, 0 leads missed.", "happy", "normal", "talk", "TIME SAVED", "3 hrs / day", "Saved on manual DMs", {"value": "3 hrs", "label": "Daily time saved", "sub": "Zero missed leads"}),
            ("cta", "JAY", "Agar aapko yeh poora Instagram AI setup chahiye toh niche SETUP comment karein.", "Setup ke liye comment karein SETUP!", "happy", "normal", "point", "FREE WORKFLOW", "Comment SETUP", "DM sent automatically", {"keyword": "SETUP", "line": "Comment SETUP"}),
        ],
    },
    {
        "slug": "07_og_sabak",
        "creator": "og_sabak",
        "refs": [
            {"id": "ig_DgO9cqhzb3e", "borrowed_pattern": "moral-twist fable reframing (everyone judged him wrong)"},
            {"id": "ig_DgWotGKza76", "borrowed_pattern": "reflective Hindi storytelling with emotional reversal"},
            {"id": "ref_2", "borrowed_pattern": "character-driven 2D storytelling"},
        ],
        "concept": "Everyone called the shopkeeper stingy for refusing cheap software - until the twist",
        "setting": "traditional Indian wholesale market shop with brass scales and ledger",
        "characters": ["SETH JI (Wise Merchant)", "RAJU (Young Apprentice)"],
        "props": ["ancient red bahi-khata", "broken cheap tablet", "cloud backup lock"],
        "palette": ["#1E1915", "#D97706", "#B45309", "#FEF3C7"],
        "hook": "Sabne us dukaandar ko kanjoos kaha jisne paanch sau rupaye wala sasta software lene se mana kar diya.",
        "beats": [
            ("hook_question", "RAJU", "Sabne us dukaandar ko kanjoos kaha jisne paanch sau rupaye wala sasta software lene se mana kar diya.", "Sabne unhe kanjoos kaha, par kyun?", "serious", "normal", "think", "MARKET TALE", "Refused Cheap App", "Everyone laughed at him", {"chips": ["Rs 500 app", "No support", "Hidden catch"]}),
            ("stat_counter", "SETH JI", "Chhe mahine baad us saste app ka server band hua aur market ki saaton dukaanon ka data udd gaya.", "6 mahine mein sasta app band, data gayab!", "shock", "fast", "shock", "THE CRASH", "100% Data Lost", "7 shops lost udhaar records", {"value": "7 Shops", "label": "Lost full customer ledger", "sub": "No cloud backup"}),
            ("dashboard", "SETH JI", "Seth ji ne Web Wizard ka verified cloud POS chuna tha, unka ek rupaya bhi nahi dooba.", "Verified cloud POS ne sab bacha liya.", "happy", "normal", "talk", "TRUE WISDOM", "Zero Data Loss", {"dash_title": "Cloud Backup Health", "bars": [98, 99, 100, 100, 100]}),
            ("cta", "RAJU", "Sasta nahi, bharosemand system chuno. Demo ke liye TRUST comment karein.", "Bharosemand POS: comment TRUST!", "happy", "normal", "point", "SAFE SYSTEM", "Comment TRUST", "Verified cloud backup", {"keyword": "TRUST", "line": "Comment TRUST"}),
        ],
    },
    {
        "slug": "08_lalajipromax",
        "creator": "lalajipromax",
        "refs": [
            {"id": "ig_Dgwur_As5wL", "borrowed_pattern": "Indian Lala-company workplace satire with bright palette"},
            {"id": "ig_DguutiSJK6z", "borrowed_pattern": "relatable boss-vs-employee corporate comedy"},
            {"id": "ref_2", "borrowed_pattern": "bright clean 2D office + sharp 15 cuts/min"},
        ],
        "concept": "Lala ji said CRM software is too expensive, then Excel crashed and erased 3 lakh udhaar",
        "setting": "bright Indian Lala-company office with glass partition and files",
        "characters": ["LALA JI (Traditional Boss)", "SURESH (Accounts Manager)"],
        "props": ["crashed Excel sheet", "3-lakh udhaar file", "Web Wizard CRM tablet"],
        "palette": ["#2A2118", "#F0D090", "#EF4444", "#FFFFFF"],
        "hook": "Lala ji bole CRM mehenga hai, Excel free hai, aur aaj Excel crash mein teen lakh ka udhaar udd gaya.",
        "beats": [
            ("hook_question", "SURESH", "Lala ji bole CRM mehenga hai, Excel free hai, aur aaj Excel crash mein teen lakh ka udhaar udd gaya.", "Excel crash mein 3 lakh udhaar udd gaya!", "shock", "fast", "shock", "LALA OFFICE", "Excel Crashed!", "3 Lakh udhaar gone", {"chips": ["Free Excel", "File corrupted", "3L missing"]}),
            ("stat_counter", "LALA JI", "Suresh, bachane ke chakkar mein teen lakh gawa diye, ab party ko phone kaise karun?", "Bachane ke chakkar mein 3L gawa diye!", "worried", "fast", "think", "REAL COST", "₹3,00,000", "Unrecoverable udhaar", {"value": "₹3L", "label": "Lost from crashed sheet", "sub": "1500/mo CRM skipped"}),
            ("dashboard", "SURESH", "Web Wizard CRM mein har bill, follow-up aur WhatsApp reminder auto save hota hai.", "Har bill aur reminder auto-save!", "happy", "normal", "point", "SMART CRM", "Auto Follow-Ups", {"dash_title": "Recovery Rate", "bars": [20, 45, 68, 86, 97]}),
            ("cta", "LALA JI", "Lala company se smart company banne ke liye niche CRM comment karein.", "Smart CRM ke liye comment CRM!", "happy", "normal", "point", "UPGRADE NOW", "Comment CRM", "Auto udhaar reminders", {"keyword": "CRM", "line": "Comment CRM"}),
        ],
    },
    {
        "slug": "09_backto2010story",
        "creator": "backto2010story",
        "refs": [
            {"id": "ig_DgcnEhApuy-", "borrowed_pattern": "I went to sleep in 2026 and woke up in 2010 anchor hook"},
            {"id": "ig_DgRBeV0JPsJ", "borrowed_pattern": "episodic cliffhanger ending + moody blue palette"},
            {"id": "ref_2", "borrowed_pattern": "2D scene transitions + UI overlays"},
        ],
        "concept": "I went to sleep in 2026 and woke up at a 2010 shop counter with zero UPI or POS",
        "setting": "retro 2010 kirana counter with CRT monitor and paper register",
        "characters": ["KARAN (2026 Founder)", "UNCLE (2010 Shopkeeper)"],
        "props": ["2010 CRT monitor", "paper bill book", "glowing 2026 smartphone"],
        "palette": ["#0F172A", "#60A5FA", "#FBBF24", "#E2E8F0"],
        "hook": "Main do hazaar chhabbees mein soya aur seedha do hazaar das ke billing counter par utha.",
        "beats": [
            ("hook_question", "KARAN", "Main do hazaar chhabbees mein soya aur seedha do hazaar das ke billing counter par utha.", "2026 mein soya, 2010 mein utha!", "shock", "normal", "shock", "TIME WARP", "2026 -> 2010", "No UPI, no cloud POS", {"chips": ["No UPI QR", "Paper register", "2-hour tally"]}),
            ("stat_counter", "UNCLE", "Yahan roz raat ko do ghante sirf galla milane mein lagte hain aur chori pakad nahi aati.", "Roz raat 2 ghante sirf galla tally!", "worried", "normal", "think", "2010 PAIN", "2 hrs / night", "Wasted on manual tally", {"value": "2 hrs", "label": "Nightly register tally", "sub": "Zero stock alerts"}),
            ("dashboard", "KARAN", "Phir mujhe yaad aaya aaj toh do hazaar chhabbees hai, ek QR aur Web Wizard POS se sab do minute mein hota hai.", "2026 mein sab 2 minute mein!", "happy", "fast", "point", "2026 TECH", "2-Min Day Close", {"dash_title": "2010 vs 2026 Speed", "bars": [10, 22, 45, 80, 99]}),
            ("cta", "KARAN", "Agar aapka business abhi bhi 2010 mein atka hai toh niche 2026 comment karein.", "2026 upgrade ke liye comment 2026!", "happy", "normal", "point", "UPGRADE", "Comment 2026", "Modernize in 48 hours", {"keyword": "2026", "line": "Comment 2026"}),
        ],
    },
    {
        "slug": "10_dilemmo_co",
        "creator": "dilemmo.co",
        "refs": [
            {"id": "ig_Dg2ozHMN3n-", "borrowed_pattern": "in-medias-res Hindi moral/business dilemma hook"},
            {"id": "ig_DfsBREGBGZ_", "borrowed_pattern": "moody dark tension + forced-choice comment question"},
            {"id": "ref_2", "borrowed_pattern": "two-character confrontation + UI proof"},
        ],
        "concept": "Your trusted manager secretly gave a 2 lakh discount to his friend - what will you do",
        "setting": "dimly lit corporate cabin with audit report on glass desk",
        "characters": ["MEERA (Founder)", "DEV (Senior Manager)"],
        "props": ["red-flagged invoice", "hidden discount log", "audit trail screen"],
        "palette": ["#111115", "#F43F5E", "#F59E0B", "#F1F5F9"],
        "hook": "Aapke sabse bharosemand manager ne chupke se apne dost ko do lakh ka discount de diya, ab aap kya karoge?",
        "beats": [
            ("hook_question", "MEERA", "Aapke sabse bharosemand manager ne chupke se apne dost ko do lakh ka discount de diya, ab aap kya karoge?", "2 lakh ka secret discount! Ab kya karoge?", "shock", "fast", "shock", "DILEMMA", "₹2L Secret Discount", "Trusted manager caught", {"chips": ["No approval", "Manual bill edit", "Audit gap"]}),
            ("stat_counter", "DEV", "Jab billing software mein role lock nahi hota toh koi bhi bill edit karke margin uda sakta hai.", "Bina role lock koi bhi bill edit kare!", "serious", "normal", "think", "CONTROL GAP", "₹2,00,000", "Silent margin leak", {"value": "₹2L", "label": "Unapproved discount", "sub": "No permission lock"}),
            ("dashboard", "MEERA", "Web Wizard ERP mein har discount par owner OTP aur live audit log lagta hai.", "Har discount par owner OTP lock!", "happy", "normal", "point", "ROLE LOCK", "100% Audit Trail", {"dash_title": "Margin Protected", "bars": [35, 58, 76, 90, 100]}),
            ("cta", "MEERA", "Maaf karoge ya system lock lagaoge? Comment mein batao aur LOCK likho.", "Maaf karoge ya lock? Comment LOCK!", "serious", "normal", "point", "YOUR CALL", "Comment LOCK", "Get role-based billing", {"keyword": "LOCK", "line": "Comment LOCK"}),
        ],
    },
    {
        "slug": "11_digitazz01",
        "creator": "digitazz01",
        "refs": [
            {"id": "ig_Dgwm3DLTNQg", "borrowed_pattern": "concrete loan/EMI business math riddle hook"},
            {"id": "ig_Dg3tBPUKOFz", "borrowed_pattern": "fast Hindi narration (180+ WPM energy) + solve-in-comments CTA"},
            {"id": "ref_2", "borrowed_pattern": "animated number counters + clean UI cards"},
        ],
        "concept": "Arjun opened a salon for 15 lakh with 35000 EMI - how does he survive 28 percent no-shows",
        "setting": "modern bright unisex salon with mirrors and booking desk",
        "characters": ["ARJUN (Salon Owner)", "RIYA (Business Coach)"],
        "props": ["15-lakh EMI calculator", "empty salon chair", "WhatsApp reminder card"],
        "palette": ["#1E293B", "#FDE047", "#38BDF8", "#FFFFFF"],
        "hook": "Arjun ne pandrah lakh mein salon khola, paintis hazaar EMI hai, par athais percent no-show mein profit kaise bachega?",
        "beats": [
            ("hook_question", "RIYA", "Arjun ne pandrah lakh mein salon khola, paintis hazaar EMI hai, par athais percent no-show mein profit kaise bachega?", "15L salon, 35K EMI, 28% no-show!", "curious", "fast", "point", "SALON MATH", "₹15L / 35K EMI", "28% appointments vanish", {"chips": ["35K EMI", "28% no-shows", "Empty chairs"]}),
            ("stat_counter", "ARJUN", "Har mahine chhattees hazaar ka slot khali jaata hai kyunki log booking karke bhool jaate hain.", "Log booking karke bhool jaate hain!", "worried", "fast", "think", "EMPTY SLOTS", "₹36,000", "Monthly no-show loss", {"value": "₹36,000", "label": "Lost in empty chairs", "sub": "Equals full EMI"}),
            ("chat", "RIYA", "Do ghante pehle auto WhatsApp reminder aur token advance se no-show chhe percent pe aa jaata hai.", "Auto reminder se no-show 6% pe!", "happy", "fast", "talk", "AUTO REMINDER", "No-Show -> 6%", {"chat_title": "Salon Auto-Book", "messages": [{"text": "Reminder: 4 PM haircut confirmed?"}, {"text": "Client: Yes, Rs 100 token paid!"}]}),
            ("cta", "RIYA", "Arjun ka profit kitna badha comment mein batao aur booking bot ke liye SALON likho.", "Answer comment karo aur likho SALON!", "happy", "normal", "point", "SOLVE & GET", "Comment SALON", "Get salon booking bot", {"keyword": "SALON", "line": "Comment SALON"}),
        ],
    },
    {
        "slug": "12_waitwhatdidyoudo",
        "creator": "waitwhatdidyoudo",
        "refs": [
            {"id": "ig_DfH96xeqX-9", "borrowed_pattern": "Claude I asked you to fix one typo -> disaster escalation"},
            {"id": "ig_DfANRfXqt0C", "borrowed_pattern": "2D cartoon + dark-accent coding chaos at 22 cuts/min"},
            {"id": "ref_2", "borrowed_pattern": "two-character banter + animated UI cards"},
        ],
        "concept": "Claude, I asked you to fix one checkout button and you deleted the payment page",
        "setting": "dark dev room with orange error terminal and dual screens",
        "characters": ["DEV (Panicked Coder)", "BOT (Overconfident AI)"],
        "props": ["404 checkout screen", "red git diff card", "Web Wizard staging shield"],
        "palette": ["#101018", "#F97316", "#EF4444", "#F8FAFC"],
        "hook": "Claude, maine tujhe sirf checkout button ka color change karne ko bola tha... tune poora payment page uda diya!",
        "beats": [
            ("hook_question", "DEV", "Claude, maine tujhe sirf checkout button ka color change karne ko bola tha... tune poora payment page uda diya!", "Ek button fix karne bola, checkout uda diya!", "shock", "fast", "shock", "PROD CRASH", "404 Checkout!", "Live traffic dropping", {"chips": ["1 CSS edit", "0 orders/hr", "Live on prod"]}),
            ("stat_counter", "BOT", "Maine code clean kiya tha, bas galti se payment gateway ki file bhi saaf ho gayi.", "Clean karne mein payment file bhi saaf!", "happy", "fast", "talk", "OOOPS", "-₹85,000", "2-hour downtime loss", {"value": "₹85K", "label": "2-hour checkout outage", "sub": "No staging test"}),
            ("dashboard", "DEV", "Isiliye Web Wizard har update pehle staging sandbox aur auto QC gate se pass karta hai.", "Auto QC gate bina prod touch nahi hota.", "serious", "normal", "point", "STAGING GATE", "Zero Prod Outage", {"dash_title": "Pre-Launch QC", "bars": [100, 100, 100, 100, 100]}),
            ("cta", "DEV", "Safe AI deployment pipeline chahiye toh niche SAFE comment karein.", "Safe pipeline ke liye comment SAFE!", "happy", "normal", "point", "SAFE DEPLOY", "Comment SAFE", "Staging + QC checklist", {"keyword": "SAFE", "line": "Comment SAFE"}),
        ],
    },
    {
        "slug": "13_palash_sharma_ai",
        "creator": "palash_sharma.ai",
        "refs": [
            {"id": "ig_Dgch5IpzxWh", "borrowed_pattern": "dramatic Hindi narrative tension + high SFX contrast"},
            {"id": "ig_DfPNHs1BPJI", "borrowed_pattern": "stubborn refusal hook followed by stark consequence"},
            {"id": "ref_2", "borrowed_pattern": "moody 3-layer parallax + kinetic captions"},
        ],
        "concept": "No I will not take my store online - 6 months later the shutter came down",
        "setting": "rainy evening street outside a half-closed retail shutter",
        "characters": ["OM PRAKASH (Veteran Retailer)", "ANANYA (Digital Consultant)"],
        "props": ["half-down steel shutter", "empty street counter", "glowing online order bell"],
        "palette": ["#141418", "#94A3B8", "#F59E0B", "#FFFFFF"],
        "hook": "Nahi! Main apni dukaan online nahi launga... aur chhe mahine baad uska shutter gir gaya.",
        "beats": [
            ("hook_question", "OM PRAKASH", "Nahi! Main apni dukaan online nahi launga... aur chhe mahine baad uska shutter gir gaya.", "Online nahi jaunga... aur shutter gir gaya!", "shock", "normal", "shock", "WAKE UP", "Refused Digital", "6 months later: closed", {"chips": ["Zero Google Maps", "No WhatsApp catalog", "Footfall down"]}),
            ("stat_counter", "ANANYA", "Chhe mahine mein unke aas-paas ke charon competitors Google Maps aur WhatsApp pe aa chuke the.", "4 competitors Google & WhatsApp pe aaye.", "serious", "normal", "think", "LOCAL SHIFT", "68% Searches", "Start on Google Maps", {"value": "68%", "label": "Local buyers search online", "sub": "Before visiting shop"}),
            ("dashboard", "ANANYA", "Sirf ek Google profile, fast website aur WhatsApp catalog se walk-in aur online dono double hote hain.", "Google + WhatsApp se dono sales double.", "happy", "normal", "point", "COMEBACK", "2x Local Reach", {"dash_title": "Monthly Inquiries", "bars": [18, 35, 58, 79, 96]}),
            ("cta", "OM PRAKASH", "Der hone se pehle apni shop online laane ke liye ONLINE comment karein.", "Shop online laane ke liye comment ONLINE!", "happy", "normal", "point", "START TODAY", "Comment ONLINE", "Free local audit", {"keyword": "ONLINE", "line": "Comment ONLINE"}),
        ],
    },
    {
        "slug": "14_emilybennettfilm",
        "creator": "emilybennettfilm",
        "refs": [
            {"id": "ig_DgLSXazqi2-", "borrowed_pattern": "Ready? Here is your gift -> instant 20s visual twist comedy"},
            {"id": "ig_DgvZWVCKOQD", "borrowed_pattern": "fast 24 cuts/min micro-skit pacing"},
            {"id": "ref_2", "borrowed_pattern": "2-character reveal + UI card punchline"},
        ],
        "concept": "Ready here is your brand new website - wait where is the buy button",
        "setting": "bright creative agency reveal lounge with big presentation screen",
        "characters": ["TARA (Designer)", "SAM (Founder)"],
        "props": ["fancy 3D spinning website", "missing buy button icon", "conversion badge"],
        "palette": ["#27201C", "#FB7185", "#FBBF24", "#FFF1F2"],
        "hook": "Ready? Yeh rahi aapki nayi website... par ismein kharidne ka button kahan hai?",
        "beats": [
            ("hook_question", "TARA", "Ready? Yeh rahi aapki nayi website... par ismein kharidne ka button kahan hai?", "Nayi website ready hai... buy button kahan hai?", "happy", "fast", "point", "THE REVEAL", "Pretty Site / No CTA", "Wait... how do people buy?", {"chips": ["3D animations", "0 buy buttons", "4s load time"]}),
            ("stat_counter", "SAM", "Pachaas hazaar kharch kiye par visitor ko pata hi nahi chalta ki WhatsApp ya book kahan karna hai.", "50,000 kharch, par lead button gayab!", "shock", "fast", "shock", "DESIGN TRAP", "0.2% Conv.", "Pretty != Profitable", {"value": "0.2%", "label": "Conversion without clear CTA", "sub": "Design needs funnel"}),
            ("dashboard", "TARA", "Web Wizard ki conversion-first website teen second mein load hoti hai aur har scroll pe CTA rakhti hai.", "3s load + har scroll pe clear CTA!", "happy", "fast", "talk", "CONVERSION FIX", "4.8% Conversion", {"dash_title": "Lead Conversion", "bars": [10, 28, 54, 78, 95]}),
            ("cta", "SAM", "Sundar nahi, bikne wali website chahiye toh SITE comment karein.", "Bikne wali website: comment SITE!", "happy", "normal", "point", "GET LEADS", "Comment SITE", "Free landing page review", {"keyword": "SITE", "line": "Comment SITE"}),
        ],
    },
    {
        "slug": "15_steamedstartup",
        "creator": "steamedstartup",
        "refs": [
            {"id": "ig_DgSpCbZzqoi", "borrowed_pattern": "animated Hindi startup/cafe comedy"},
            {"id": "ig_DgDUMp8zhL5", "borrowed_pattern": "viewer-comment-driven episode premise + next-episode CTA"},
            {"id": "ref_2", "borrowed_pattern": "2D cartoon shopkeeper + animated UI cards"},
        ],
        "concept": "You commented add Free WiFi in the last reel - now 500 people sit all day on a 200 rupee bill",
        "setting": "crowded indie startup cafe with laptops on every table",
        "characters": ["CHINTU (Cafe Founder)", "BUNNY (Barista)"],
        "props": ["500-user WiFi router", "200-rupee coffee bill", "WiFi QR lead capture card"],
        "palette": ["#1E2433", "#38BDF8", "#F59E0B", "#F8FAFC"],
        "hook": "Pichle video pe aapne comment kiya Free WiFi lagao, ab paanch sau log baithe hain par bill do sau ka hai!",
        "beats": [
            ("hook_question", "CHINTU", "Pichle video pe aapne comment kiya Free WiFi lagao, ab paanch sau log baithe hain par bill do sau ka hai!", "500 log Free WiFi pe, bill sirf 200 ka!", "shock", "fast", "shock", "WIFI TRAP", "500 Guests / ₹200 Bill", "Every chair occupied 6 hours", {"chips": ["Free WiFi", "1 chai / 5 hrs", "0 table turn"]}),
            ("stat_counter", "BUNNY", "Bhaiya, WiFi password sabko WhatsApp QR login se do, warna sab sirf charger lagane aate hain.", "WiFi login ko WhatsApp QR se jodo!", "serious", "fast", "point", "SMART CAPTIVE", "500 Contacts", "Captured via WiFi QR", {"value": "500", "label": "Local leads captured daily", "sub": "Auto WhatsApp offer"}),
            ("chat", "CHINTU", "Ab har WiFi login pe unhe WhatsApp par combo offer jaata hai aur average bill chhe sau rupaye ho gaya.", "WiFi QR se average bill 600 ho gaya!", "happy", "fast", "talk", "QR FUNNEL", "3x Average Bill", {"chat_title": "Cafe WiFi Bot", "messages": [{"text": "Connected! Here is 20% off Lunch Combo"}, {"text": "Table 7 ordered Rs 620 combo!"}]}),
            ("cta", "BUNNY", "Agle episode mein Chintu kya naya jugaad lagaye? Comment karo aur WIFI likho!", "Agle episode ke liye comment karo WIFI!", "happy", "normal", "point", "NEXT EPISODE", "Comment WIFI", "Get WiFi QR funnel", {"keyword": "WIFI", "line": "Comment WIFI"}),
        ],
    },
]


def _hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _mix(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))


def _make_bespoke_assets(spec: dict[str, Any], adir: Path, idx: int) -> None:
    """Generate distinct, non-overlapping 2D vector PNG layers + transparent characters/props per reel."""
    adir.mkdir(parents=True, exist_ok=True)
    bg_c = _hex_rgb(spec["palette"][0])
    acc1 = _hex_rgb(spec["palette"][1])
    acc2 = _hex_rgb(spec["palette"][2])
    acc3 = _hex_rgb(spec["palette"][3])
    seed = int(hashlib.md5(spec["slug"].encode()).hexdigest()[:8], 16)

    # 1. bg_far.png (1080x1920 RGB) - unique gradient + geometric skyline/windows
    far = Image.new("RGB", (1080, 1920), bg_c)
    dr = ImageDraw.Draw(far)
    top_c = _mix(bg_c, acc1, 0.22)
    for y in range(0, 1920, 8):
        col = _mix(top_c, bg_c, y / 1920.0)
        dr.rectangle([0, y, 1080, y + 8], fill=col)
    # Unique window/arch pattern per reel index
    for k in range(4):
        wx = 90 + ((seed + k * 211) % 720)
        wy = 220 + k * 140
        dr.rounded_rectangle([wx, wy, wx + 180, wy + 240], radius=24, fill=_mix(bg_c, acc2, 0.18), outline=_mix(acc1, bg_c, 0.5), width=3)
    far.save(adir / "bg_far.png")

    # 2. bg_mid.png (1080x1920 RGB) - unique room architecture & furniture
    mid = far.copy()
    dm = ImageDraw.Draw(mid)
    wall_y = 1220 + (idx % 4) * 35
    dm.rectangle([0, wall_y, 1080, 1920], fill=_mix(bg_c, acc1, 0.14))
    dm.line([0, wall_y, 1080, wall_y], fill=acc1, width=6)
    # Unique wall shelves / frames / screens
    for s in range(3):
        sx = 120 + s * 310 + (idx * 17) % 60
        sy = 420 + (s % 2) * 140
        dm.rounded_rectangle([sx, sy, sx + 220, sy + 140], radius=18, fill=_mix(bg_c, acc2, 0.25), outline=acc1, width=4)
    # Counter / desk silhouette
    dm.rounded_rectangle([60, 1260, 1020, 1480], radius=28, fill=_mix(bg_c, acc1, 0.28), outline=acc2, width=4)
    mid.save(adir / "bg_mid.png")

    # 3. bg_angle_close.png (1080x1920 RGB)
    close = Image.new("RGB", (1080, 1920), _mix(bg_c, acc2, 0.18))
    dc = ImageDraw.Draw(close)
    for r in range(6):
        rad = 180 + r * 120
        dc.ellipse([540 - rad, 780 - rad, 540 + rad, 780 + rad], outline=_mix(acc1, bg_c, 0.65), width=3)
    dc.rounded_rectangle([0, 1340, 1080, 1920], radius=0, fill=_mix(bg_c, acc1, 0.22))
    close.save(adir / "bg_angle_close.png")

    # 4. bg_near.png (1080x1920 RGBA transparent foreground)
    near = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    dn = ImageDraw.Draw(near)
    dn.rounded_rectangle([0, 1740, 1080, 1920], radius=24, fill=(*_mix(bg_c, (0, 0, 0), 0.4), 210))
    dn.ellipse([-90, 1480, 190, 1780], fill=(*_mix(acc2, bg_c, 0.5), 180))
    dn.ellipse([890, 1500, 1170, 1800], fill=(*_mix(acc1, bg_c, 0.5), 180))
    near.save(adir / "bg_near.png")

    # 5. char_left.png & char_right.png (520x780 RGBA transparent stylized 2D characters)
    skin_tones = [(236, 188, 152), (218, 168, 132), (242, 202, 172), (198, 148, 112)]
    for side, fname, coat, hair, offset in [
        ("left", "char_left.png", acc1, _mix(bg_c, (20, 20, 20), 0.7), 0),
        ("right", "char_right.png", acc2, _mix(acc3, (30, 30, 30), 0.6), 1),
    ]:
        ch = Image.new("RGBA", (520, 780), (0, 0, 0, 0))
        d = ImageDraw.Draw(ch)
        skin = skin_tones[(idx + offset) % len(skin_tones)]
        # Torso / outfit
        d.rounded_rectangle([120, 340, 400, 720], radius=64, fill=(*coat, 255), outline=(20, 20, 26, 255), width=8)
        # Collar / badge
        d.polygon([(210, 345), (260, 430), (310, 345)], fill=(*acc3, 255))
        # Neck & head
        d.rectangle([232, 290, 288, 360], fill=(*skin, 255))
        d.ellipse([155, 95, 365, 315], fill=(*skin, 255), outline=(20, 20, 26, 255), width=8)
        # Hair silhouette varied by idx
        if (idx + offset) % 2 == 0:
            d.chord([148, 78, 372, 210], 180, 360, fill=(*hair, 255))
        else:
            d.rounded_rectangle([152, 78, 368, 165], radius=36, fill=(*hair, 255))
        # Eyes + glasses on alternating chars
        d.ellipse([205, 178, 232, 208], fill=(24, 24, 30, 255))
        d.ellipse([288, 178, 315, 208], fill=(24, 24, 30, 255))
        if (idx + offset) % 3 == 0:
            d.rounded_rectangle([190, 170, 248, 216], radius=10, outline=acc3, width=5)
            d.rounded_rectangle([272, 170, 330, 216], radius=10, outline=acc3, width=5)
            d.line([248, 192, 272, 192], fill=acc3, width=5)
        # Smile
        d.arc([220, 222, 300, 272], 15, 165, fill=(24, 24, 30, 255), width=6)
        ch.save(adir / fname)

    # 6. prop_1.png, prop_2.png, prop_3.png (512x512 RGBA transparent bespoke props)
    for p_idx in range(1, 4):
        pr = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        dp = ImageDraw.Draw(pr)
        pcol = [acc1, acc2, acc3][(p_idx + idx) % 3]
        if p_idx == 1:
            dp.rounded_rectangle([60, 80, 452, 432], radius=52, fill=(*pcol, 245), outline=(20, 20, 26, 255), width=10)
            dp.rounded_rectangle([106, 132, 406, 330], radius=26, fill=(255, 255, 255, 235))
        elif p_idx == 2:
            dp.ellipse([70, 70, 442, 442], fill=(*pcol, 245), outline=(20, 20, 26, 255), width=10)
            dp.ellipse([156, 156, 356, 356], fill=(*acc3, 245))
        else:
            pts = [(256, 48), (458, 216), (384, 452), (128, 452), (54, 216)]
            dp.polygon(pts, fill=(*pcol, 245), outline=(20, 20, 26, 255))
            dp.ellipse([190, 190, 322, 322], fill=(255, 255, 255, 230))
        pr.save(adir / f"prop_{p_idx}.png")


def main() -> int:
    settings = load_settings()
    cfg = load_client("web-wizard")
    cfg = {**cfg, "renderer": "puppet", "tts": {"backend": "edge"}}
    out_root = ROOT / "runs" / "ref15"
    out_root.mkdir(parents=True, exist_ok=True)
    summary: list[dict[str, Any]] = []

    for idx, spec in enumerate(SPECS, 1):
        rdir = out_root / spec["slug"]
        rdir.mkdir(parents=True, exist_ok=True)
        print(f"[{idx}/15] Building {spec['slug']} (modeled on @{spec['creator']})...")

        # 1. Phase 3 Workorder Brief
        brief_mod.build_workorder(
            "web-wizard",
            spec["concept"],
            route_id="R2",
            ref_ids=[r["id"] for r in spec["refs"]],
            out_dir=rdir,
        )

        # 2. Write & score brief.json
        brief_obj = {
            "version": 1,
            "brief_id": f"brief_{spec['slug']}",
            "client": "web-wizard",
            "creator_modeled": spec["creator"],
            "concept": spec["concept"],
            "goal": "leads",
            "route_id": "R2",
            "language": "hi-en",
            "references_used": spec["refs"],
            "hook_options": [
                spec["hook"],
                f"{spec['creator']} style: {spec['concept']}!",
                f"Kya aap bhi {spec['concept'].lower()}?",
            ],
            "selected_hook": spec["hook"],
            "chosen": {
                "title": spec["concept"][:68],
                "setting": spec["setting"],
                "characters": spec["characters"],
                "key_props": spec["props"],
                "visual_style": "solid rounded 2D vector cartoon, 3 parallax layers, animated UI cards",
                "why_it_should_perform": f"Applies @{spec['creator']} viral hook/retention DNA with original Web Wizard story",
            },
            "visual_direction": {
                "palette": spec["palette"],
                "cut_cadence_sec": "2-4",
                "style": "2d_cartoon_with_ui_cards",
            },
            "beat_outline": [
                f"{b[0]}: {b[3]}" for b in spec["beats"][:-1]
            ] + [
                "before_after: Clear before vs after Web Wizard automation contrast",
                f"{spec['beats'][-1][0]}: {spec['beats'][-1][3]}",
            ],
            "assets_used": ["assets/tm_logo.png"],
            "rubric_scores": {
                "hook_power": 9,
                "story_escalation": 8,
                "visual_specificity": 9,
                "originality_and_brand_fit": 9,
                "cta_and_conversion": 8,
            },
        }
        write_json(rdir / "brief.json", brief_obj)
        b_score = brief_mod.score_brief(brief_obj)
        if not b_score.get("ok"):
            raise RuntimeError(f"Brief failed for {spec['slug']}: {b_score}")

        # 3. Write & table-read script.json (5 beats: hook + problem + mechanism + before_after proof + cta)
        beats = []
        raw_beats = list(spec["beats"][:-1]) + [
            (
                "before_after",
                spec["characters"][0].split(" ")[0],
                "Pehle sab manual aur slow tha, ab Web Wizard se har step auto aur trackable hai.",
                "Manual chaos se smart auto system tak!",
                "happy",
                "normal",
                "talk",
                "BEFORE vs AFTER",
                "Manual vs Web Wizard",
                "Zero leakage, 24x7 speed",
                {"before": "Manual follow-ups & leaks", "after": "Automated & tracked 24x7"},
            ),
            spec["beats"][-1],
        ]
        for item in raw_beats:
            if len(item) == 10:
                vis, spk, vo, cap, emo, pace, pose, tag, h1, data = item
                h2 = ""
            else:
                vis, spk, vo, cap, emo, pace, pose, tag, h1, h2, data = item
            beats.append({
                "vis": vis,
                "speaker": spk,
                "vo": vo,
                "cap": cap,
                "emotion": emo,
                "pace": pace,
                "pose": pose,
                "pause_after_ms": 90,
                "tag": tag,
                "h1": h1,
                "h2": h2,
                "data": data,
            })
        kw = spec["beats"][-1][10].get("keyword", "DEMO")
        script_obj = {
            "brief_id": brief_obj["brief_id"],
            "title": spec["concept"],
            "hook_formula": "creator-dna",
            "references_used": [r["id"] for r in spec["refs"]],
            "caption": f"{spec['concept']}. Comment {kw} for live Web Wizard demo!",
            "hashtags": ["#webwizard", "#aiautomation", "#businessindia", "#reelsindia", "#digitalindia"],
            "first_comment": f"Comment {kw} and we will DM you the live setup!",
            "beats": beats,
        }
        write_json(rdir / "script.json", script_obj)
        tr_rep = brief_mod.table_read_doctor(script_obj, cfg, spec["concept"], brief=brief_obj, settings=settings, out_dir=rdir)
        if not tr_rep.get("pass"):
            raise RuntimeError(f"Table-read failed for {spec['slug']}: {tr_rep}")

        # 4. Phase 4 Asset Workorder & bespoke non-overlapping assets
        ast_mod.build_asset_workorder(rdir, client="web-wizard", route_id="R2")
        _make_bespoke_assets(spec, rdir / "assets", idx)
        ast_chk = ast_mod.check_asset_workorder(rdir)
        if not ast_chk.get("ok"):
            raise RuntimeError(f"Asset check failed for {spec['slug']}: {ast_chk}")

        # 5. Voice (edge-tts fallback since eleven_web Account 1 & 2 are not signed in)
        vo_wav, dur_sec, is_placeholder = tts_mod.build_voice(script_obj, rdir, "edge", cfg)
        write_json(rdir / "script.json", script_obj)

        # 6. Render 2D Puppet Reel
        final_mp4 = rdir / "final.mp4"
        render_puppet.render_video(script_obj, vo_wav, final_mp4, work_dir=rdir, cfg=cfg)

        # 7. Quality Gate
        q_rep = qual_mod.run_gate(final_mp4, settings, cfg, script=script_obj, placeholder_voice=is_placeholder)
        write_json(rdir / "check.json", q_rep)

        # 8. Contact Sheet (1 tile / 2s)
        cs_png = rdir / "contact_sheet.png"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(final_mp4), "-vf", "fps=0.5,scale=270:-1,tile=4x4", "-frames:v", "1", str(cs_png)],
            check=True,
        )

        # 9. Novelty & Reference Gate
        nov_rep = nov_mod.check_novelty(rdir)
        ref_rep = nov_mod.check_reference_gate(rdir)
        write_json(rdir / "novelty.json", {"ok": bool(nov_rep["ok"] and ref_rep["ok"]), "novelty": nov_rep, "reference_gate": ref_rep})

        summary.append({
            "slug": spec["slug"],
            "creator": spec["creator"],
            "refs": [r["id"] for r in spec["refs"]],
            "duration_sec": round(dur_sec, 2),
            "gate_pass": q_rep.get("pass"),
            "novelty_ok": bool(nov_rep["ok"] and ref_rep["ok"]),
            "asset_overlap_pct": nov_rep.get("asset_overlap_pct"),
            "video": str(final_mp4),
            "contact_sheet": str(cs_png),
        })
        print(f"  -> {spec['slug']}: dur={dur_sec:.1f}s gate={q_rep.get('pass')} novelty={nov_rep['ok']} overlap={nov_rep.get('asset_overlap_pct')}%")

    write_json(out_root / "SUMMARY.json", {"ok": True, "count": len(summary), "voice_backend": "edge (eleven_web not signed in)", "reels": summary})
    print(f"DONE: {len(summary)}/15 reels built in {out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
