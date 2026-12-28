import os
import random
import pandas as pd

random.seed(42)
os.makedirs("data/processed", exist_ok=True)
OUT_PATH = "data/processed/synthetic_train.csv"

pk_advance_fee_templates = [
    "{role} work from home opportunity. Earn {pay} daily on mobile phone with no experience required. {hook}. To activate your account and receive daily tasks, deposit a refundable registration fee of {fee} via {wallet}. Contact HR on WhatsApp immediately. Limited slots available today.",
    "Urgent hiring for {role} across Pakistan. Flexible hours, work 2 hours daily from home and earn {pay} weekly. No degree or interview needed. Send your CNIC front and back along with {fee} verification charge on {wallet} to start earning immediately.",
    "Online {role} job for students and housewives. Guaranteed income {pay} per month. Paid directly into your {wallet} account. First pay {fee} security deposit for login ID and training kit. Message us on WhatsApp or Telegram now to confirm your seat.",
]

pk_govt_impersonation_templates = [
    "{org} Job Opportunities. Applications are invited from Pakistani nationals having domicile and required qualification for the post of {govt_role} ({bps}). Qualification: {degree} from HEC recognized university with {exp} experience. Quota: Open Merit {q1}, Punjab {q2}, Sindh {q3}, KPK {q4}. Age limit {age}. Applicants must submit non-refundable processing fee of {fee} through {wallet} or personal account before closing date. Only shortlisted candidates will be contacted via WhatsApp.",
    "Urgent Recruitment Notice - {org}. Autonomous body invites applications for {govt_role} ({bps}) purely on contract basis for 2 years. Required: {degree}, CNIC local residency preferred. Monthly salary {govt_pay}. Apply on unofficial portal {fake_url}. Deposit application testing fee {fee} directly via {wallet} account number provided on WhatsApp.",
]

intl_modern_scam_templates = [
    "Remote {intl_role} - Immediate Start! Earn {usd_pay} weekly working part-time from home. No prior experience needed, full paid training provided. Interview conducted exclusively via Telegram or WhatsApp text. Company will send you a check to purchase laptop and office equipment from our authorized vendor. Reply with full name, phone, and bank name.",
    "Global Digital Agency hiring {intl_role} (Remote). Complete simple daily app rating and optimization tasks to earn {usd_pay} per day paid in USDT or crypto. VIP membership tier requires a small refundable recharge deposit to unlock higher commission tasks. Contact recruiter on Telegram immediately.",
    "Part-time {intl_role} needed urgently. Flexible schedule, {usd_pay}/hour. Must be willing to receive and forward company payroll transactions or packages from home. Zero investment except initial background verification fee of $75 via gift card or wire transfer.",
]

pk_genuine_corp_templates = [
    "{corp} is hiring a {tech_role} in {city}. Requirements: Bachelor's degree in Computer Science or Software Engineering from a recognized university. {exp} hands-on experience in {stack}. Responsibilities include building scalable APIs, collaborating with cross-functional teams, code reviews, and automated testing. Benefits: competitive market salary, medical insurance, annual bonus, provident fund, and hybrid work policy. Apply through our official careers page. We never charge any recruitment fee.",
    "Join {corp} as a {tech_role} ({city} / Hybrid). You will design, deploy, and maintain production services using {stack}. Strong fundamentals in problem solving, Git workflows, relational databases, and REST APIs required. Full-time permanent role with health coverage for family, paid leaves, and learning stipend. Shortlisted candidates will be invited for a technical interview.",
]

pk_genuine_govt_templates = [
    "{real_govt} invites applications through the official government portal careers.gov.pk for the position of {govt_role} ({bps}). Qualification: {degree} from an HEC recognized university with {exp} relevant public sector experience. Quota as per federal recruitment policy. No TA/DA will be admissible for test or interview. Official fee challan must be deposited only in National Bank of Pakistan (NBP) or State Bank of Pakistan (SBP) treasury branch—never via personal wallets.",
]

intl_genuine_templates = [
    "{intl_corp} is looking for a {intl_tech_role} to join our distributed engineering team. You will work with {stack} to deliver reliable cloud-native software. Qualifications: {exp} production experience, strong communication skills, and familiarity with CI/CD pipelines. Compensation includes competitive base salary, equity options, health benefits, and paid time off. Submit your resume via our official Greenhouse or Lever careers portal.",
]

roles = ["Data Entry Operator", "Online Typing Assistant", "WhatsApp Customer Support", "Form Filling Executive", "Ad Posting Agent", "Part-Time Survey Worker"]
intl_roles = ["Data Entry Clerk", "Remote Personal Assistant", "Package Forwarding Coordinator", "App Optimization Specialist", "Virtual Chat Operator"]
tech_roles = ["Software Engineer", "Backend Python Developer", "DevOps Engineer", "Full-Stack Developer", "Data Analyst", "QA Automation Engineer", "Flutter Developer"]
intl_tech_roles = ["Senior Backend Engineer", "Site Reliability Engineer", "Cloud Infrastructure Engineer", "Product Analyst", "Frontend Engineer"]
govt_roles = ["Divisional Monitoring Officer", "Regional Coordinator", "Assistant Director", "Project Supervisor", "Invigilator", "Research Associate", "IT Officer"]
bps_list = ["BPS-16", "BPS-17", "BPS-18", "BPS-19", "PPS-8"]
wallets = ["Easypaisa", "JazzCash", "SadaPay", "NayaPay", "personal bank transfer"]
fees = ["PKR 500", "PKR 1,000", "PKR 1,500", "PKR 2,000", "PKR 2,500", "Rs. 3,000"]
pays = ["PKR 3,000", "PKR 4,500", "PKR 5,000", "PKR 8,000", "PKR 45,000", "PKR 80,000"]
govt_pays = ["Rs. 40,000", "Rs. 60,000", "Rs. 85,000", "Rs. 120,000"]
usd_pays = ["$250", "$400", "$1,200", "$2,500", "$3,500", "$45"]
hooks = ["No interview required", "Only smartphone and internet needed", "Instant approval guaranteed", "Zero skill required"]
fake_orgs = ["National Planning and Development Authority", "Pakistan Education Testing Service", "National Youth Employment Commission", "Federal Social Welfare Testing Board"]
real_govts = ["Federal Public Service Commission", "Ministry of Information Technology and Telecommunication", "Pakistan Engineering Council", "Higher Education Commission"]
fake_urls = ["www.pets-apply-pk.xyz", "www.npda-jobs.org.pk", "apply-govt-portal.online"]
corps = ["Systems Limited", "Devsinc", "10Pearls", "Folio3", "Arbisoft", "Tkxel", "Contour Software", "PureLogics"]
intl_corps = ["Stripe", "GitLab", "Shopify", "Canonical", "Datadog", "Atlassian", "Elastic"]
cities = ["Lahore", "Islamabad", "Karachi"]
degrees = ["Bachelor's degree (16 years education)", "Master's degree in Public Administration or Computer Science", "BS in Software Engineering or Data Management"]
exps = ["1-2 years", "2+ years", "3-5 years", "4+ years"]
stacks = ["Python, FastAPI, PostgreSQL, and Docker", "Node.js, React, TypeScript, and AWS", "Kubernetes, Terraform, Linux, and GitHub Actions", "Flutter, Dart, REST APIs, and Firebase", "scikit-learn, pandas, SQL, and Tableau"]
ages = ["22-35 years", "25-45 years", "21-38 years"]

rows = []
def add_row(text, label, domain):
    rows.append({"cleaned_text": text, "label": label, "synthetic_domain": domain})

for _ in range(70):
    add_row(random.choice(pk_advance_fee_templates).format(role=random.choice(roles), pay=random.choice(pays), hook=random.choice(hooks), fee=random.choice(fees), wallet=random.choice(wallets)), 1, "pk_advance_fee")
for _ in range(65):
    add_row(random.choice(pk_govt_impersonation_templates).format(org=random.choice(fake_orgs), govt_role=random.choice(govt_roles), bps=random.choice(bps_list), degree=random.choice(degrees), exp=random.choice(exps), q1=random.randint(5, 35), q2=random.randint(10, 60), q3=random.randint(5, 25), q4=random.randint(4, 20), age=random.choice(ages), fee=random.choice(fees), wallet=random.choice(wallets), govt_pay=random.choice(govt_pays), fake_url=random.choice(fake_urls)), 1, "pk_govt_impersonation")
for _ in range(65):
    add_row(random.choice(intl_modern_scam_templates).format(intl_role=random.choice(intl_roles), usd_pay=random.choice(usd_pays)), 1, "intl_modern_scam")
for _ in range(85):
    add_row(random.choice(pk_genuine_corp_templates).format(corp=random.choice(corps), tech_role=random.choice(tech_roles), city=random.choice(cities), exp=random.choice(exps), stack=random.choice(stacks)), 0, "pk_genuine_corp")
for _ in range(55):
    add_row(random.choice(pk_genuine_govt_templates).format(real_govt=random.choice(real_govts), govt_role=random.choice(govt_roles), bps=random.choice(bps_list), degree=random.choice(degrees), exp=random.choice(exps)), 0, "pk_genuine_govt")
for _ in range(60):
    add_row(random.choice(intl_genuine_templates).format(intl_corp=random.choice(intl_corps), intl_tech_role=random.choice(intl_tech_roles), stack=random.choice(stacks), exp=random.choice(exps)), 0, "intl_genuine")

df = pd.DataFrame(rows).sample(frac=1.0, random_state=42).reset_index(drop=True)
df.to_csv(OUT_PATH, index=False, encoding="utf-8")
print(f"Saved {len(df)} synthetic training rows to {OUT_PATH}")
print(df["synthetic_domain"].value_counts())
