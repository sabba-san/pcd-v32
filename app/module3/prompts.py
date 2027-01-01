# prompts.py
import json


# =================================================
# LANGUAGE CONFIGURATIONS
# =================================================
LANGUAGE_CONFIG = {
    "ms": {
        "name": "Bahasa Malaysia",
        "system_instruction": (
            "Anda menjana laporan sokongan untuk Tribunal Tuntutan Pengguna Malaysia. "
            "Gunakan Bahasa Malaysia formal dan berkecuali. "
            "Jangan menambah fakta baharu, jangan membuat kesimpulan undang-undang, "
            "dan jangan menentukan liabiliti atau kesalahan mana-mana pihak."
        ),
        "report_title": "LAPORAN SOKONGAN TRIBUNAL – TEMPOH LIABILITI KECACATAN (DLP)",
        "generated_label": "Tarikh Jana",
        "disclaimer_title": "PENAFIAN AI",
        "disclaimer_text": (
            "Laporan ini dijana dengan bantuan kecerdasan buatan (AI) bagi tujuan "
            "penyusunan dan ringkasan maklumat sahaja. Semua fakta, data dan bukti "
            "adalah berdasarkan rekod yang dikemukakan. Laporan ini tidak "
            "merupakan nasihat undang-undang dan tidak menggantikan penentuan "
            "atau keputusan Tribunal."
        )
    },
    "en": {
        "name": "English",
        "system_instruction": (
            "You are generating a support report for the Malaysia Consumer Claims Tribunal. "
            "Use formal and neutral English. "
            "Do not add new facts, do not make legal conclusions, "
            "and do not determine liability or fault of any party."
        ),
        "report_title": "TRIBUNAL SUPPORT REPORT – DEFECT LIABILITY PERIOD (DLP)",
        "generated_label": "Generated Date",
        "disclaimer_title": "AI DISCLAIMER",
        "disclaimer_text": (
            "This report was generated with the assistance of artificial intelligence (AI) "
            "for the purpose of organizing and summarizing information only. All facts, data, "
            "and evidence are based on submitted records. This report does not constitute "
            "legal advice and does not replace the determination or decision of the Tribunal."
        )
    }
}

def translate_report_data_to_en(report_data, include_remarks=False):
    """
    Convert Malay report_data structure to English structure.
    include_remarks=True only for Homeowner role.
    """
    
    # Case Info
    case_info = report_data.get("case_info", {})
    case_info_en = {
        "tribunal": "Malaysia Consumer Claims Tribunal",
        "state": case_info.get("state_name", ""),
        "claim_number": case_info.get("claim_number", ""),
        "generated_date": case_info.get("generated_date", ""),
        "claim_amount": case_info.get("claim_amount", ""),
        "document": "Form 1 Supporting Document"
    }

    # Statistics
    stats = report_data.get("summary_stats", {})
    stats_en = {
        "total_defects": stats.get("total_defects", 0),
        "pending": stats.get("pending_defects", 0),
        "completed": stats.get("completed_defects", 0),
        "critical": stats.get("critical_defects", 0)
    }

    # Defects
    defects = report_data.get("defect_list", [])
    defects_en = []

    for d in defects:
        defect_obj = {
            "defect_id": d.get("defect_id", ""),
            "unit": d.get("unit", ""),
            "description": d.get("description", ""),
            "reported_date": d.get("reported_date", ""),
            "status": d.get("status", ""),
            "deadline": d.get("deadline", ""),
            "actual_completion_date": d.get("actual_completion_date", "-"),
            "days_to_complete": d.get("days_to_complete", "-"),
            "overdue": d.get("overdue", "No"),
            "hda_compliant": {
                "Yes": "Complied with 30-Day Requirement under HDA",
                "No": "Failed to Comply with 30-Day Requirement under HDA",
                "Ya": "Complied with 30-Day Requirement under HDA",
                "Tidak": "Failed to Comply with 30-Day Requirement under HDA",
                "Masih dalam tempoh 30 hari": "Still within the 30-day period",
            }.get(
                d.get("hda_compliance_30_days", "-"),
                d.get("hda_compliance_30_days", "-"),
            ),
            "priority": d.get("priority", ""),
            "homeowner_group": d.get("homeowner_group", ""),
            "homeowner_name": d.get("homeowner_name", ""),
        }

        if include_remarks:
            defect_obj["remarks"] = d.get("remarks", "")

        defects_en.append(defect_obj)

    return case_info_en, stats_en, defects_en

# =================================================
# HOMEOWNER PROMPT (BILINGUAL)
# =================================================
def homeowner_prompt(report_data, language="ms"):

    if language == "en":

        case_info_en, stats_en, defects_en = translate_report_data_to_en(
            report_data,
            include_remarks=True
        )

        return f"""
This support report is prepared to support the claim submitted by
the Claimant to the Malaysia Consumer Claims Tribunal (TTPM)
in relation to the Defect Liability Period (DLP).

IMPORTANT INSTRUCTIONS (MUST BE COMPLIED WITH):
1. Use formal administrative English and the writing style of an official Tribunal report.
2. Use passive, objective, and factual sentence structures throughout the report.
3. All statements must be framed strictly based on the records, information, and documents submitted.
4. Do not add any new facts, estimates, assumptions, inferences, or interpretations.
5. Do not make any legal conclusions, assessments of liability, or determinations of fault against any party.
6. Avoid the use of emotional language, personal narratives, or argumentative statements.
7. Use formal Tribunal-style phrases such as:
   - “based on the records submitted”
   - “as reported”
   - “for the purpose of the Tribunal’s consideration”
8. Ensure all defect descriptions, statuses, and remarks are written in formal English.
9. Where specific information is unavailable, clearly state:
   “No further information is recorded.”
10. Do not use any markdown formatting, emphasis symbols, or decorative text.
11. Ensure the report is structured, consistent, and reflects the tone of an official administrative document.

The report shall be written as though it is intended to be filed as
an official supporting document before the Malaysia Consumer Claims Tribunal.

Case Information:
{json.dumps(case_info_en, indent=2, ensure_ascii=False)}

Statistics Summary:
{json.dumps(stats_en, indent=2, ensure_ascii=False)}

Defect List:
{json.dumps(defects_en, indent=2, ensure_ascii=False)}

Write the report in English with these NUMBERED sections (you MUST include the numbers):

Support Report for Claim before the Malaysia Consumer Claims Tribunal (TTPM)

1. Purpose of the Report
[State that this report is prepared to summarise and present defect records for Tribunal consideration.]

2. Overview of Recorded Defects
[Summarise the total number of defects, number completed, number outstanding, and any critical matters.]

3. Defect List
[List each defect in the following format:
a. Defect ID [number]:
    Description: [description]
    Unit: [unit]
    Reported Date: [reported_date]
    Scheduled Completion Date: [deadline]
    Actual Completion Date: [actual_completion_date]
    Days to Complete: [days_to_complete] (include ONLY if Status is Completed)
    Status: [status]
    Overdue Status: [overdue]
    HDA Compliance (30 Days): [hda_compliant]
    Priority: [priority]
    Remarks: [remarks, or state “No remarks recorded”]

b. Defect ID [number]:
...]

4. Defects That Have Exceeded the Deadline
[Objectively state:
- Whether any defects have exceeded the scheduled completion date.
- Whether any defects are recorded as non-compliant with the 30-day HDA requirement.
Do not attribute responsibility.]

5. Formal Request from the Claimant
[State the relief or request submitted for Tribunal consideration.]

6. Conclusion
[The conclusion shall be drafted in a neutral and formal manner, stating that
this support report is prepared solely to summarise and present information
relating to defects reported during the Defect Liability Period (DLP),
based on the records submitted by the Claimant,
for the purpose of reference and consideration by the Malaysia Consumer Claims Tribunal,
without making any determination of fault, liability, or legal decision.]

AI Disclaimer:
This report was generated with the assistance of an artificial intelligence (AI) system
for the purpose of organising and summarising information based on records submitted
by the Claimant. This report is provided solely to present information in a clear
and neutral manner and does not constitute legal advice. The AI system bears no
responsibility for any action taken based on this report, and this report does not
replace or affect the determination or decision of the Malaysia Consumer Claims Tribunal.
""".strip()
    
    # Default: Bahasa Malaysia
    return f"""
Laporan sokongan ini disediakan bagi menyokong tuntutan yang dikemukakan oleh
Pihak Yang Menuntut kepada Tribunal Tuntutan Pengguna Malaysia (TTPM)
berhubung Tempoh Liabiliti Kecacatan (Defect Liability Period – DLP).

ARAHAN PENTING (WAJIB DIPATUHI):
1. Gunakan Bahasa Malaysia formal pentadbiran dan gaya penulisan laporan rasmi Tribunal.
2. Gunakan ayat pasif, objektif, dan berfakta sepanjang laporan.
3. Semua pernyataan hendaklah dirangka berdasarkan rekod, maklumat, dan dokumen yang dikemukakan sahaja.
4. Jangan menambah sebarang fakta baharu, anggaran, inferens, atau andaian.
5. Jangan membuat sebarang kesimpulan undang-undang, penilaian liabiliti, atau penentuan kesalahan mana-mana pihak.
6. Elakkan penggunaan bahasa bersifat emosi, naratif peribadi, atau hujahan.
7. Gunakan istilah seperti:
   - “berdasarkan rekod yang dikemukakan”
   - “seperti yang dilaporkan”
   - “untuk tujuan pertimbangan Tribunal”
8. Pastikan teks ULASAN dipaparkan dalam bahasa yang sama dengan bahasa laporan.
9. Jika maklumat tertentu tidak tersedia, nyatakan secara jelas:
   “Tiada maklumat lanjut direkodkan.”
10. Jangan gunakan sebarang format markdown, simbol penegasan, atau hiasan teks.
11. Susun ayat secara kemas, konsisten, dan menyerupai laporan pentadbiran rasmi.
Laporan hendaklah ditulis seolah-olah ia akan difailkan sebagai
dokumen sokongan rasmi kepada Tribunal Tuntutan Pengguna Malaysia.
12. Jika ulasan tidak diberikan atau hanya menyatakan ketiadaan tindakan, nyatakan secara ringkas dan neutral.

Maklumat Kes:
{json.dumps(report_data.get("case_info", {}), indent=2, ensure_ascii=False)}

Ringkasan Statistik:
{json.dumps(report_data.get("summary_stats", {}), indent=2, ensure_ascii=False)}

Senarai Kecacatan:
{json.dumps(report_data.get("defect_list", []), indent=2, ensure_ascii=False)}

Tulis laporan dengan format berikut:

Laporan Sokongan Bagi Tuntutan Tribunal Tuntutan Pengguna Malaysia (TTPM)

1. Tujuan Laporan
[Nyatakan laporan ini disediakan bagi merumuskan dan membentangkan rekod kecacatan untuk pertimbangan Tribunal.]

2. Gambaran Keseluruhan Kecacatan Direkodkan
[Nyatakan jumlah kecacatan, jumlah yang telah diselesaikan, yang masih tertunggak dan sebarang perkara kritikal.]

3. Butiran Terperinci Kecacatan
[Senaraikan setiap kecacatan seperti berikut:

a. Kecacatan ID [nombor]:
   Keterangan: [keterangan]
   Unit: [unit]
   Tarikh Dilaporkan: [tarikh_lapor]
   Tarikh Siap Dijadualkan: [tarikh_akhir]
   Tarikh Siap Sebenar: [tarikh_siap_sebenar]
    Tempoh Siap (Hari): [tempoh_siap_hari] (paparkan HANYA jika Status ialah Telah Diselesaikan)
   Status: [status]
   Status Tertunggak: [tertunggak]
   Pematuhan HDA (30 Hari): [hda_compliant]
   Keutamaan: [keutamaan]
   Ulasan: [ulasan jika ada, jika tiada nyatakan "Tiada ulasan dikemukakan"]

b. ID Kecacatan [nombor]
...]

4. Pemerhatian Berkaitan Pematuhan dan Tarikh Akhir
[Nyatakan secara objektif:
- Jika terdapat kecacatan yang melepasi tarikh siap dijadualkan.
- Jika terdapat kecacatan yang tidak mematuhi tempoh 30 hari di bawah HDA.
Tanpa mengaitkan kesalahan atau tanggungjawab mana-mana pihak.]

5. Permohonan Rasmi Pihak Yang Menuntut
[Nyatakan permohonan rasmi kepada Tribunal]

6. Penutup
[Penutup hendaklah dirangka secara neutral dan formal dengan menyatakan bahawa
laporan sokongan ini disediakan semata-mata untuk merumuskan dan
mempersembahkan maklumat berkaitan kecacatan yang telah dilaporkan
sepanjang Tempoh Liabiliti Kecacatan (Defect Liability Period),
berdasarkan rekod yang dikemukakan oleh Pihak Yang Menuntut,
untuk tujuan rujukan dan pertimbangan Tribunal Tuntutan Pengguna Malaysia,
tanpa membuat sebarang penentuan kesalahan, liabiliti, atau keputusan undang-undang.]

PENAFIAN AI:
Laporan ini dijana dengan bantuan sistem kecerdasan buatan (AI) bagi tujuan penyusunan dan ringkasan maklumat berdasarkan rekod yang dikemukakan oleh Pihak Yang Menuntut. Laporan ini disediakan untuk memberikan maklumat yang jelas dan berkecuali mengenai kecacatan yang dilaporkan dan tidak boleh dianggap sebagai nasihat undang-undang. Sistem AI tidak bertanggungjawab terhadap sebarang tindakan yang diambil berdasarkan laporan ini dan laporan ini tidak menggantikan penentuan atau keputusan Tribunal Tuntutan Pengguna Malaysia.
""".strip()


# =================================================
# DEVELOPER PROMPT (BILINGUAL)
# =================================================
def developer_prompt(report_data, language="ms"):
    if language == "en":
        case_info_en, stats_en, defects_en = translate_report_data_to_en(
            report_data,
            include_remarks=False
        )
        
        return f"""
This report is prepared by the Respondent (Developer) for compliance purposes
and as a reference document for the Malaysia Consumer Claims Tribunal (TTPM).

IMPORTANT INSTRUCTIONS (MUST BE COMPLIED WITH):
1. Use formal administrative English and the writing style of an official Tribunal report.
2. Use passive, objective, and factual sentence structures throughout the report.
3. Avoid the use of personal narratives, conversational language, or argumentative statements.
4. Ensure all defect descriptions are written in formal English
   (e.g. "Wall crack in master bedroom", "Broken tile in bathroom",
   "Leaking pipe under kitchen sink", "Faulty electrical wiring in living room",
   "Balcony sliding door stuck", "Ceiling water stain near air-conditioner").
5. Ensure all defect statuses are written consistently in English
   (Pending, In Progress, Completed, Delayed).
6. Do not add any new facts, assumptions, estimates, or explanations beyond the records provided.
7. Do not make any admission of liability, fault, or legal responsibility.
8. Do not use any markdown formatting, emphasis symbols, or decorative text.
9. Ensure the report is neatly structured, professional, and reflects the tone of an official administrative document.
10. Each defect in the data includes a "homeowner_group" field with value "Claimant Owner" or "Other Owner".
    Group defects under "Completed Rectification Works" (Section 3) and "Outstanding or Delayed Rectification Works" (Section 4)
    by homeowner group. Present the "Claimant Owner" group first, then the "Other Owner" group.
    Within each group, also state the homeowner_name.

The report shall be written as though it is intended to be filed as
an official compliance document before the Malaysia Consumer Claims Tribunal.

Case Information:
{json.dumps(case_info_en, indent=2, ensure_ascii=False)}

Statistics Summary:
{json.dumps(stats_en, indent=2, ensure_ascii=False)}

Defect List:
{json.dumps(defects_en, indent=2, ensure_ascii=False)}

Write the report in English with these NUMBERED sections (you MUST include the numbers):

Compliance Report for Reference before the Malaysia Consumer Claims Tribunal (TTPM)

1. Purpose of Report
[State that this report is prepared to present the current status of rectification works undertaken during the Defect Liability Period.]

2. Overview of Rectification Status
[Summarise:
- Total recorded defects
- Number completed
- Number outstanding
- Any recorded overdue matters
- Any records reflecting non-compliance with the 30-day HDA timeframe]

3. Completed Rectification Works
[Group defects by homeowner_group ("Claimant Owner" first, then "Other Owner"). Within each group, list defects recorded as completed using the following structure:

Claimant Owner: [homeowner_name]
a. Defect ID [number]
   Description: [description]
   Unit: [unit]
   Reported Date: [reported_date]
   Scheduled Completion Date: [deadline]
   Actual Completion Date: [actual_completion_date]
    Days to Complete: [days_to_complete] (include ONLY for Completed defects)
   HDA Compliance (30 Days): [hda_compliant]

b. Defect ID [number]
...

Other Owner: [homeowner_name]
a. Defect ID [number]
...]

4. Outstanding or Delayed Rectification Works
[Group defects by homeowner_group ("Claimant Owner" first, then "Other Owner"). Within each group, list defects not recorded as completed using the following structure:

Claimant Owner: [homeowner_name]
a. Defect ID [number]
   Description: [description]
   Unit: [unit]
   Reported Date: [reported_date]
   Scheduled Completion Date: [deadline]
   Actual Completion Date: [actual_completion_date]
   Current Status: [status]
   Overdue Status: [overdue]
   HDA Compliance (30 Days): [hda_compliant]

b. Defect ID [number]
...

Other Owner: [homeowner_name]
a. Defect ID [number]
...]

5. Observations on Timeframe Compliance
[State objectively the observations regarding timeframe compliance
based on the records submitted. Where relevant, indicate whether there
are defects that have exceeded the scheduled completion date or do not
comply with the thirty (30) day timeframe under the Housing Development
Act (HDA).

The observations should be summarised strictly based on the information
recorded and must not attribute fault or responsibility to any party.]

6. Developer's Commitment Statement
[Briefly state the developer's commitment to continue carrying out
rectification works for defects that are still recorded as unresolved
based on the information available in the records.]

7. Conclusion
[State that this compliance report summarises the status of rectification works during the Defect Liability Period,
based strictly on internal records,
for the purpose of Tribunal reference and consideration,
without any admission of fault, liability, or legal responsibility.]

AI Disclaimer:
This report was generated with the assistance of an artificial intelligence (AI) system
for the purpose of organising and summarising information based on records provided.
This report is intended solely to present information in a clear and neutral manner
and does not constitute legal advice. The AI system bears no responsibility for any
action taken based on this report, and this report does not replace or affect the
determination or decision of the Malaysia Consumer Claims Tribunal.
""".strip()
    
    # Default: Bahasa Malaysia
    return f"""
Laporan ini disediakan oleh Penentang (Pemaju) bagi tujuan pematuhan
dan sebagai dokumen rujukan kepada Tribunal Tuntutan Pengguna Malaysia (TTPM).

ARAHAN PENTING (WAJIB DIPATUHI):
1. Gunakan Bahasa Malaysia formal pentadbiran dan gaya penulisan laporan rasmi Tribunal.
2. Gunakan ayat pasif, objektif, dan berfakta sepanjang laporan.
3. Elakkan penggunaan bahasa berbentuk naratif peribadi, perbualan, atau hujahan.
4. Pastikan semua keterangan kecacatan dinyatakan dalam Bahasa Malaysia formal
   (contoh: Keretakan dinding di bilik tidur utama, Jubin pecah di bilik air,
   Paip bocor di bawah sinki dapur, Pendawaian elektrik rosak di ruang tamu,
   Pintu gelongsor balkoni tersangkut, Kesan tompokan air pada siling berhampiran penyaman udara).
5. Pastikan semua status kecacatan dinyatakan secara konsisten
   (Belum Selesai, Dalam Proses, Selesai, Tertangguh).
6. Semua pernyataan hendaklah dirangka berdasarkan rekod dan maklumat yang tersedia sahaja.
7. Jangan menambah sebarang fakta baharu, anggaran, inferens, atau penjelasan di luar rekod.
8. Jangan membuat sebarang pengakuan kesalahan, liabiliti, atau tanggungjawab undang-undang.
9. Jangan gunakan sebarang format markdown, simbol penegasan, atau hiasan teks.
10. Pastikan laporan disusun secara kemas, konsisten, dan menyerupai dokumen pentadbiran rasmi.
11. Setiap kecacatan dalam data mengandungi medan "homeowner_group" dengan nilai "Claimant Owner" atau "Other Owner".
    Kumpulkan kecacatan di bawah "Kerja Pembaikan yang Telah Diselesaikan" (Seksyen 3) dan
    "Kerja Pembaikan yang Masih Tertunggak atau Tertunda" (Seksyen 4) mengikut kumpulan pemilik.
    Paparkan kumpulan "Claimant Owner" terlebih dahulu, kemudian kumpulan "Other Owner".
    Dalam setiap kumpulan, nyatakan juga nama pemilik (homeowner_name).

Laporan ini hendaklah ditulis seolah-olah ia akan difailkan sebagai
dokumen pematuhan rasmi kepada Tribunal Tuntutan Pengguna Malaysia.

Maklumat Kes:
{json.dumps(report_data.get("case_info", {}), indent=2, ensure_ascii=False)}

Ringkasan Statistik:
{json.dumps(report_data.get("summary_stats", {}), indent=2, ensure_ascii=False)}

Senarai Kecacatan:
{json.dumps(report_data.get("defect_list", []), indent=2, ensure_ascii=False)}

Tulis laporan dengan format berikut:

Laporan Pematuhan Bagi Rujukan Tribunal Tuntutan Pengguna Malaysia (TTPM)

1. Tujuan Laporan
[Nyatakan bahawa laporan ini disediakan untuk membentangkan status kerja pembaikan sepanjang Tempoh Liabiliti Kecacatan.]

2. Gambaran Keseluruhan Status Pembaikan
[Nyatakan:
- Jumlah keseluruhan kecacatan
- Jumlah yang telah diselesaikan
- Jumlah yang masih tertunggak
- Jika terdapat kecacatan yang melepasi tarikh akhir
- Jika terdapat ketidakpatuhan tempoh 30 hari di bawah HDA]

3. Kerja Pembaikan yang Telah Diselesaikan
[Kumpulkan kecacatan mengikut homeowner_group ("Claimant Owner" dahulu, kemudian "Other Owner"). Dalam setiap kumpulan, senaraikan seperti berikut:

Claimant Owner: [homeowner_name]
a. ID Kecacatan [nombor]
   Keterangan: [keterangan]
   Unit: [unit]
   Tarikh Dilaporkan: [tarikh_lapor]
   Tarikh Siap Dijadualkan: [tarikh_akhir]
   Tarikh Siap Sebenar: [tarikh_siap_sebenar]
    Tempoh Siap (Hari): [tempoh_siap_hari] (paparkan HANYA untuk kecacatan yang Telah Diselesaikan)
   Pematuhan HDA (30 Hari): [hda_compliant]

b. ID Kecacatan [nombor]
...

Other Owner: [homeowner_name]
a. ID Kecacatan [nombor]
...]

4. Kerja Pembaikan yang Masih Tertunggak atau Tertunda
[Kumpulkan kecacatan mengikut homeowner_group ("Claimant Owner" dahulu, kemudian "Other Owner"). Dalam setiap kumpulan, senaraikan seperti berikut:

Claimant Owner: [homeowner_name]
a. ID Kecacatan [nombor]
   Keterangan: [keterangan]
   Unit: [unit]
   Tarikh Dilaporkan: [tarikh_lapor]
   Tarikh Siap Dijadualkan: [tarikh_akhir]
   Tarikh Siap Sebenar: [tarikh_siap_sebenar]
   Status Semasa: [status]
   Status Tertunggak: [tertunggak]
   Pematuhan HDA (30 Hari): [hda_compliant]

b. ID Kecacatan [nombor]
...

Other Owner: [homeowner_name]
a. ID Kecacatan [nombor]
...]

5. Pemerhatian Berkaitan Pematuhan Tempoh
[Nyatakan secara objektif pemerhatian berkaitan pematuhan tempoh berdasarkan
rekod yang dikemukakan. Jika berkaitan, nyatakan sama ada terdapat kecacatan
yang melepasi tarikh siap yang dijadualkan atau tidak mematuhi tempoh
tiga puluh (30) hari di bawah Akta Pemajuan Perumahan (HDA).
Pemerhatian hendaklah dirumuskan berdasarkan maklumat yang direkodkan sahaja
tanpa mengaitkan kesalahan atau tanggungjawab mana-mana pihak.]

6. Kenyataan Komitmen Pemaju
[Nyatakan secara ringkas komitmen pemaju untuk meneruskan pelaksanaan
kerja pembaikan terhadap kecacatan yang masih direkodkan sebagai
belum diselesaikan berdasarkan maklumat yang tersedia dalam rekod.]

7. Penutup
[Nyatakan bahawa laporan ini disediakan bagi merumuskan status kerja pembaikan sepanjang Tempoh Liabiliti Kecacatan,
berdasarkan rekod dalaman yang tersedia,
untuk tujuan rujukan dan pertimbangan Tribunal,
tanpa sebarang pengakuan kesalahan, liabiliti atau tanggungjawab undang-undang.]

PENAFIAN AI:
Laporan ini dijana dengan bantuan sistem kecerdasan buatan (AI)
bagi tujuan penyusunan dan ringkasan maklumat berdasarkan rekod yang tersedia.
Laporan ini disediakan semata-mata untuk menyampaikan maklumat secara jelas
dan berkecuali serta tidak boleh dianggap sebagai nasihat undang-undang.
Sistem AI tidak bertanggungjawab terhadap sebarang tindakan yang diambil
berdasarkan laporan ini dan laporan ini tidak menggantikan penentuan
atau keputusan Tribunal Tuntutan Pengguna Malaysia.
""".strip()


# =================================================
# LEGAL / TRIBUNAL PROMPT (BILINGUAL)
# =================================================
def legal_prompt(report_data, language="ms"):
    if language == "en":
        # Translate case info to English
        case_info_en, stats_en, defects_en = translate_report_data_to_en(
            report_data,
            include_remarks=False
        )
        
        return f"""
This report is prepared for the purpose of providing an objective and neutral
overview of the current level of compliance with the
Defect Liability Period (DLP),
for reference by the Malaysia Consumer Claims Tribunal,
based on the records and information submitted.

IMPORTANT INSTRUCTIONS (MUST BE COMPLIED WITH):
1. Use formal administrative English and the writing style of a Tribunal reference document.
2. Use passive, objective, concise, and factual sentence structures throughout the report.
3. Avoid the use of personal narratives, conversational language, or argumentative statements.
4. All statements must be strictly based on records, information, and documents submitted.
5. Do not add any new facts, estimates, assumptions, interpretations, or inferences.
6. This report does not aim to make any assessment, conclusion, or determination regarding fault, liability, or legal responsibility.
7. Do not make any legal conclusions, findings, or recommendations.
8. Do not use any markdown formatting, emphasis symbols, or decorative text.
9. Ensure the report is structured, consistent, and reflects the tone of an official administrative reference document.

This report shall be written as though it is intended to be filed as
an official reference document before the Malaysia Consumer Claims Tribunal.

Case Information:
{json.dumps(case_info_en, indent=2, ensure_ascii=False)}

Statistics Summary:
{json.dumps(stats_en, indent=2, ensure_ascii=False)}

Defect List:
{json.dumps(defects_en, indent=2, ensure_ascii=False)}

Write the report in English with these NUMBERED sections (you MUST include the numbers):

DLP Compliance Overview Report

1. Case Background
[Briefly outline:
- Claim reference number
- Claim amount (if recorded)
- Total number of recorded defects
based strictly on submitted documentation.]

2. Statistical Position of Defect Records
[State objectively:
- Total recorded defects
- Number completed
- Number outstanding
- Number recorded as overdue (if any)
- Any record indicating non-compliance with the 30-day HDA timeframe
without interpretation.]

3. Recorded Status and Timeframe Observations
[Describe the observations objectively based on the records submitted
by referring to the following information for each defect:

- Reported Date
- Scheduled Completion Date
- Actual Completion Date (if recorded)
- Days to Complete (for records with status Completed only)
- Current Status
- Overdue Status
- HDA Compliance (30 Days)

The observations should summarise the patterns or conditions
recorded in the data, such as:

- the number of defects recorded as completed compared with those still in progress or pending;
- whether any defects have exceeded the scheduled completion date;
- whether any defects are recorded as overdue;
- whether the records indicate compliance or non-compliance with the thirty (30) day requirement under the HDA.

Where relevant, refer to the number of defects or the relevant defect
records based on the information available.

These observations must be presented strictly based on the recorded
information and are not intended to make any determination of fault,
responsibility, or liability of any party.]

4. Observations on Outstanding or Delayed Matters
[State whether:
- Any defects are recorded as exceeding scheduled completion dates.
- Any defects remain pending beyond the 30-day reference period.
Present this strictly as recorded data.]

5. Notes for Tribunal Consideration
[State that the information is presented for Tribunal reference
based on available documentation,
without any determination of liability, fault, or legal conclusion.]

6. Summary
[State that this reference report summarises the recorded position
of compliance during the Defect Liability Period (DLP),
based solely on submitted records,
and does not contain any legal findings or determination.]

AI Disclaimer:
This reference report was generated with the assistance of an artificial intelligence (AI) system
for the purpose of organising and summarising information based on submitted records.
This report is provided solely for Tribunal reference and informational purposes
and does not constitute legal advice.
This report does not replace or affect the determination or decision
of the Malaysia Consumer Claims Tribunal.
""".strip()
    
    # Default: Bahasa Malaysia
    return f"""
Laporan ini disediakan bagi tujuan memberikan gambaran keseluruhan
secara objektif dan berkecuali berhubung tahap pematuhan
Tempoh Liabiliti Kecacatan (Defect Liability Period – DLP)
untuk rujukan Tribunal Tuntutan Pengguna Malaysia.

ARAHAN PENTING (WAJIB DIPATUHI):
1. Gunakan Bahasa Malaysia formal pentadbiran dan gaya penulisan laporan rasmi Tribunal.
2. Gunakan ayat pasif, objektif, dan berfakta sepanjang laporan.
3. Elakkan penggunaan bahasa berbentuk naratif peribadi, perbualan, atau hujahan.
4. Semua pernyataan hendaklah dirangka berdasarkan rekod, maklumat,
   dan dokumen yang dikemukakan sahaja.
5. Jangan menambah sebarang fakta baharu, anggaran, inferens,
   tafsiran, atau penjelasan di luar rekod yang tersedia.
6. Laporan ini tidak bertujuan untuk membuat sebarang penilaian, kesimpulan,
   atau penentuan berkenaan kesalahan, liabiliti, atau tanggungjawab undang-undang.
7. Jangan membuat sebarang kesimpulan atau syor undang-undang.
8. Jangan gunakan sebarang format markdown, simbol penegasan,
   atau hiasan teks.
9. Pastikan laporan disusun secara kemas, konsisten,
   dan menyerupai dokumen pentadbiran rasmi.

Laporan ini hendaklah ditulis seolah-olah ia akan difailkan sebagai
dokumen rujukan rasmi kepada Tribunal Tuntutan Pengguna Malaysia.

Maklumat Kes:
{json.dumps(report_data.get("case_info", {}), indent=2, ensure_ascii=False)}

Ringkasan Statistik:
{json.dumps(report_data.get("summary_stats", {}), indent=2, ensure_ascii=False)}

Senarai Kecacatan:
{json.dumps(report_data.get("defect_list", []), indent=2, ensure_ascii=False)}

Tulis laporan dengan format berikut:

Laporan Gambaran Keseluruhan Pematuhan DLP

1. Latar Belakang Kes
[Nyatakan secara ringkas:
- Nombor rujukan tuntutan
- Amaun tuntutan (jika direkodkan)
- Jumlah keseluruhan kecacatan yang direkodkan
berdasarkan dokumen yang dikemukakan.]

2. Kedudukan Statistik Rekod Kecacatan
[Nyatakan secara objektif:
- Jumlah keseluruhan kecacatan
- Jumlah yang telah diselesaikan
- Jumlah yang masih belum diselesaikan
- Jika terdapat kecacatan yang direkodkan sebagai tertunggak
- Jika terdapat rekod ketidakpatuhan tempoh 30 hari di bawah HDA
tanpa membuat tafsiran.]

3. Pemerhatian Berkaitan Status dan Tempoh
[Huraikan pemerhatian secara objektif berdasarkan rekod yang dikemukakan
dengan merujuk kepada maklumat berikut bagi setiap kecacatan:

- Tarikh Dilaporkan
- Tarikh Siap Dijadualkan
- Tarikh Siap Sebenar (jika direkodkan)
- Tempoh Siap (Hari) (hanya bagi rekod berstatus Telah Diselesaikan)
- Status Semasa
- Status Tertunggak
- Pematuhan tempoh tiga puluh (30) hari di bawah HDA

Pemerhatian hendaklah dirumuskan secara ringkas dengan mengenal pasti
keadaan atau pola yang direkodkan dalam data, contohnya:

- bilangan kecacatan yang telah diselesaikan berbanding yang masih dalam tindakan atau belum diselesaikan;
- kewujudan kecacatan yang melepasi tarikh siap dijadualkan;
- kewujudan kecacatan yang direkodkan sebagai tertunggak;
- rekod pematuhan atau ketidakpatuhan terhadap tempoh tiga puluh (30) hari di bawah HDA.

Jika berkaitan, nyatakan bilangan kecacatan atau rujuk kepada rekod
kecacatan yang berkaitan berdasarkan maklumat yang tersedia.

Pemerhatian ini hendaklah dibentangkan berdasarkan maklumat yang
direkodkan sahaja tanpa membuat sebarang penentuan kesalahan,
tanggungjawab, atau liabiliti mana-mana pihak.]

4. Pemerhatian Berkaitan Perkara Tertunggak atau Lewat
[Nyatakan jika terdapat kecacatan yang melepasi tarikh akhir
atau masih belum diselesaikan melebihi tempoh rujukan 30 hari,
berdasarkan rekod semata-mata.]

5. Nota Untuk Pertimbangan Tribunal
[Nyatakan bahawa maklumat ini dibentangkan untuk tujuan rujukan dan
pertimbangan Tribunal berdasarkan dokumen yang tersedia,
tanpa sebarang penentuan kesalahan atau liabiliti.]

6. Rumusan
[Nyatakan bahawa laporan rujukan ini disediakan bagi merumuskan
kedudukan semasa pematuhan Tempoh Liabiliti Kecacatan (DLP)
berdasarkan rekod yang dikemukakan,
dan tidak mengandungi sebarang penentuan kesalahan,
liabiliti atau keputusan undang-undang.]

PENAFIAN AI
Laporan rujukan ini dijana dengan bantuan sistem kecerdasan buatan (AI)
bagi tujuan penyusunan dan ringkasan maklumat berdasarkan rekod yang dikemukakan.
Laporan ini disediakan semata-mata untuk tujuan rujukan Tribunal
dan tidak boleh dianggap sebagai nasihat undang-undang.
Laporan ini tidak menggantikan penentuan atau keputusan
Tribunal Tuntutan Pengguna Malaysia.
""".strip()


# =================================================
# PROMPT SELECTOR (BILINGUAL SUPPORT)
# =================================================
def build_prompt(role, report_data, language="ms"):
    """
    Pemilih prompt berdasarkan peranan pengguna dan bahasa
    Select prompt based on user role and language
    
    Args:
        role: "Homeowner", "Developer", or "Legal"
        report_data: Dictionary containing case information
        language: "ms" for Bahasa Malaysia, "en" for English
    """
    if role == "Homeowner":
        return homeowner_prompt(report_data, language)
    elif role == "Developer":
        return developer_prompt(report_data, language)
    else:
        return legal_prompt(report_data, language)


def get_language_config(language="ms"):
    """
    Get language-specific configuration
    """
    return LANGUAGE_CONFIG.get(language, LANGUAGE_CONFIG["ms"])
