import csv, os

OUT = "data/external/pakistani_external_test.csv"
os.makedirs(os.path.dirname(OUT), exist_ok=True)

rows = [
    # 1. NPDA (Your first image - Ministry of Planning clarification)
    (
        "National Planning and Development Authority an autonomous body invites applications from Pakistani Nationals having the required education, criteria, domicile and experience to fill the following positions on regular basis. Post 1: Regional Coordinator (BPS-19), Master's degree (18 years education) in Public Administration, Social Sciences, Management, 10 years experience, age up to 52 years, 06 Open Merit. Post 2: Divisional Monitoring Officer (BPS-18), Bachelor/Master degree (16 years education) from HEC recognized university, 2 years experience in monitoring and evaluation of government and donor assisted projects in Pakistan, World Bank funded projects advantage, age 25-45 years, 146 positions, Quota Open Merit 33, Punjab 60, Sindh 23, KPK 18, Baluchistan 10, AJK and GB 2.",
        1, "govt_impersonation", "Ministry of Planning, Development & Special Initiatives clarification"
    ),
    # 2. PETS (Your second image - Facebook warning)
    (
        "Pakistan Education Testing Service (PETS) Opportunity for Invigilators and Supervisors. Post 1: Supervisors, Minimum 2nd Division in Bachelor (14 years education). Post 2: Invigilators, Minimum Matric. Division Wise Posts across 36 divisions including Lahore, Gujrat, Gujranwala, Faisalabad, Sargodha, Sahiwal, Multan, Rawalpindi, Bahawalpur, Karachi, Hyderabad, Peshawar, Quetta, Muzaffarabad, and Gilgit. Apply online on www.pets.org.pk portal. Job is purely on contract basis for 2 years. Selected candidates will be paid Rs. 40,000 per month for Invigilator and Rs. 60,000 per month for Supervisor. Government Green Trust Tower, Jinnah Avenue F-6/1 Islamabad.",
        1, "govt_impersonation", "Facebook group warning (PETS fake job notice)"
    ),
    # 3. National Assembly Fake Offer Letter (Official na.gov.pk PDF, July 2026)
    (
        "Consequent upon the approval of the Speaker, National Assembly, following the budgetary allocations for the fiscal year 2026-27, you are hereby appointed as Assistant Director (Parliamentary Friendship Groups) in the National Assembly Secretariat (BS-17). You are directed to report to the International Relations / PFG Wing, Parliament House, Islamabad, immediately after the conclusion of the Budget Session 2026. You will be responsible for coordinating with various Parliamentary Friendship Groups, organizing bilateral visits, and maintaining diplomatic correspondence under the supervision of the Director (PFG). Salary and allowances will be in accordance with Basic Pay Scale (BPS). By the order of the Speaker.",
        1, "govt_impersonation", "https://www.na.gov.pk/uploads/content/Clarification%20on%20Fake%20Appointment.pdf"
    ),
    # 4. WhatsApp Task Scam (JobAsaan 2026 documented script)
    (
        "Hi, I am hiring manager Sarah from TikTok/Amazon/Daraz. Earn PKR 3,000 to PKR 15,000 daily by working 30 minutes liking YouTube videos or leaving Google Maps reviews. Work from home, no experience needed. Join our Telegram VIP group to unlock Premium High-Commission Tasks by depositing PKR 10,000 to PKR 50,000 into a local bank account or cryptocurrency wallet.",
        1, "whatsapp_task_scam", "https://jobasaan.com/blog/how-to-spot-fake-job-scams-pakistan"
    ),
    # 5. JazzCash / Easypaisa Interview Fee Trap (JobAsaan 2026)
    (
        "Urgent hiring notification. You have been shortlisted for the position. Immediately transfer PKR 1,500 to PKR 3,500 via JazzCash or Easypaisa to a personal mobile account number for ID card processing, uniform charges, or interview pass issuance before your slot expires.",
        1, "advance_fee", "https://jobasaan.com/blog/how-to-spot-fake-job-scams-pakistan"
    ),
    # 6. Fake Medical Examination Fee Offer (JobAsaan 2026)
    (
        "Congratulations, you have been selected for a position with a multinational enterprise. Your offer letter is conditioned upon passing an authorized pre-employment medical screening. Wire PKR 4,000 to PKR 8,000 to the specified diagnostic laboratory account immediately to confirm your joining.",
        1, "advance_fee", "https://jobasaan.com/blog/how-to-spot-fake-job-scams-pakistan"
    ),
    # 7. Bogus Testing Agency Pattern (JobAsaan 2026)
    (
        "National Testing Service Pakistan (NTSP) / Federal Testing Agency (FTA) invites applications for urgent public sector vacancies across Pakistan. Submit your registration and application processing fee online immediately to confirm your roll number and interview call letter.",
        1, "govt_impersonation", "https://jobasaan.com/blog/how-to-spot-fake-job-scams-pakistan"
    ),
    # 8. WhatsApp Honey-Trap / Freelancing Scam (National CERT Pakistan Advisory)
    (
        "Freelancing remote job opportunity. Join our official WhatsApp group for online job offers, daily training, and high-paying freelance tasks. Recruiter will add you directly to the project group. No formal interview required, open to students and job seekers across Punjab and Pakistan.",
        1, "whatsapp_task_scam", "https://pkcert.gov.pk/advisory/25/36.pdf"
    ),
]

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["cleaned_text", "label", "scam_type", "verification_source"])
    w.writerows(rows)

print(f"Saved {len(rows)} verified fake Pakistani ads to {OUT}")
