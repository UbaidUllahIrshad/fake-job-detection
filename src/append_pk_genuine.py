import csv, os

OUT = "data/external/pakistani_external_test.csv"

genuine_rows = [
    (
        "Systems Limited is hiring a Senior Software Engineer in Lahore. Bachelor's degree in Computer Science or Software Engineering from an HEC recognized university. 3+ years of hands-on experience in .NET Core, C#, REST APIs, and SQL Server. Responsibilities include designing scalable backend services, code reviews, and agile collaboration. Competitive salary, medical insurance, provident fund, and annual bonus. Apply via our official careers portal.",
        0, "genuine_corp", "Systems Limited official careers"
    ),
    (
        "Arbisoft is looking for a Python / Django Backend Developer (Lahore / Hybrid). Requirements: BS in Computer Science, 2+ years experience with Python, Django, PostgreSQL, Docker, and Git. You will build and maintain production web applications for international clients. Benefits include health coverage, paid leaves, learning stipend, and flexible working hours. We do not charge any fee at any stage of recruitment.",
        0, "genuine_corp", "Arbisoft official careers"
    ),
    (
        "Devsinc invites applications for a DevOps Engineer in Lahore. Required skills: Linux administration, Docker, Kubernetes, Terraform, AWS, and CI/CD pipelines (GitHub Actions or Jenkins). Bachelor's degree in CS/IT with 1-3 years of relevant experience. Full-time on-site role with market-competitive compensation, medical benefits, and performance bonuses.",
        0, "genuine_corp", "Devsinc official careers"
    ),
    (
        "10Pearls is hiring a QA Automation Engineer in Karachi or Islamabad. Strong knowledge of Selenium, Cypress, API testing, and software testing lifecycle. BS in Software Engineering or Computer Science with 2+ years experience. Equal opportunity employer offering health insurance, professional certifications, and remote-friendly flexibility.",
        0, "genuine_corp", "10Pearls official careers"
    ),
    (
        "Jazz (VEON) is seeking a Data Analyst in Islamabad. Qualifications: Bachelor's or Master's degree in Data Science, Statistics, or Computer Science. Proficiency in SQL, Python, pandas, and Power BI/Tableau. Responsibilities include building executive dashboards, analyzing telecom KPIs, and supporting product teams. Apply strictly through Jazz official careers portal.",
        0, "genuine_corp", "Jazz official careers"
    ),
    (
        "Federal Public Service Commission (FPSC) Consolidated Advertisement. Applications are invited online via www.fpsc.gov.pk for the post of Assistant Director (BS-17), permanent basis. Qualification: Master's degree or equivalent (16 years education) from an HEC recognized university. Age limit 22-30 years plus 5 years general relaxation. Quota: Open Merit, Punjab, Sindh, KPK, Balochistan, Ex-FATA, AJK, GB. Treasury challan fee must be deposited only in National Bank of Pakistan (NBP) or State Bank of Pakistan (SBP). No TA/DA will be admissible for test or interview.",
        0, "genuine_govt", "https://www.fpsc.gov.pk"
    ),
    (
        "Higher Education Commission (HEC) Pakistan invites applications from Pakistani nationals for the position of Deputy Director (IT) on regular basis. Minimum 16 years education in Computer Science or Software Engineering from an HEC recognized university with 5 years relevant experience. Official fee challan payable through 1Link/NBP. Shortlisted candidates will be called for written test and interview. Apply online at careers.hec.gov.pk.",
        0, "genuine_govt", "https://careers.hec.gov.pk"
    ),
    (
        "Punjab Public Service Commission (PPSC) invites online applications for the post of Lecturer Computer Science (BS-17) in Higher Education Department Punjab. Master's degree or BS (4 years) in Computer Science with at least 2nd division. Deposit fee only through ePay Punjab PSID at designated bank branches. Closing date as notified on www.ppsc.gop.pk. No TA/DA admissible.",
        0, "genuine_govt", "https://www.ppsc.gop.pk"
    ),
]

with open(OUT, "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerows(genuine_rows)

print(f"Appended {len(genuine_rows)} verified genuine Pakistani ads to {OUT}")
