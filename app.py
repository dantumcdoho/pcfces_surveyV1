import streamlit as st
import datetime
import gspread
from google.oauth2.service_account import Credentials

# ---------------------------------------------------------
# 1. Google Sheets Connection
# ---------------------------------------------------------
def get_sheets_client():
    # Use Streamlit Secrets for production, fall back to local file for testing
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    if "gcp_service_account" in st.secrets:
        creds_dict = dict(st.secrets["gcp_service_account"])
        creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
    else:
        # Local development backup
        creds = Credentials.from_service_account_file("google_credentials.json", scopes=scopes)
    
    return gspread.authorize(creds)

def append_to_sheet(row_data):
    try:
        client = get_sheets_client()
        # Replace with your exact Google Sheet ID (from the URL) or name
        sheet_id = st.secrets.get("google_sheet_id", "YOUR_GOOGLE_SHEET_ID_HERE")
        sheet = client.open_by_key(sheet_id).sheet1
        sheet.append_row(row_data)
        return True
    except Exception as e:
        st.error(f"Error connecting to Google Sheets: {e}")
        return False

# ---------------------------------------------------------
# 2. Bilingual Content Dictionary
# ---------------------------------------------------------
CONTENT = {
    "en": {
        "title": "PRIMARY CARE FACILITY - CLIENT EXPERIENCE SURVEY (PCF-CES)",
        "subtitle": "Your feedback helps us improve our services to provide better care and experience.",
        "privacy": "Your responses will be kept confidential and reported anonymously, in accordance with the Data Privacy Act of 2012.",
        "facility": "Name of Health Facility",
        "facility_placeholder": "Select or type facility name",
        "visit_date": "Date of Visit",
        "respondent_header": "Respondent Information",
        "respondent_sub": "Please complete all fields and provide accurate information.",
        "client_type": "Type of Client",
        "client_types": ["Patient", "Companion", "Business", "Government"],
        "age": "Age",
        "sex": "Sex at Birth",
        "sex_opts": ["Female", "Male", "Prefer not to say"],
        "region": "Region of Residence",
        "reg_opts": ["Within this Region", "Outside this Region (Specify)", "Prefer not to say"],
        "reg_spec": "Specify outside region",
        "religion": "Religion",
        "rel_none": "None",
        "rel_pns": "Prefer not to say",
        "rel_spec": "Specify religion",
        "education": "Highest Educational Attainment",
        "edu_opts": ["No formal education", "Elementary", "High school", "Technical/ Vocational", "College", "Postgraduate", "Prefer not to say"],
        "travel": "One-way Travel Time to Facility",
        "travel_opts": ["Under 15 min", "15–30 min", "31–60 min", "Over 60 min", "Prefer not to say"],
        "sector_title": "Population Group / Sectoral Affiliation (Select all that apply)",
        "sectors": [
            "Solo Parent", "Person with Disability (PWD)", 
            "Indigenous Peoples (ICC/IP)", "Member of a 4Ps beneficiary household",
            "Migrant Worker/OFW", "Internally Displaced Person (IDP)", "Others (Specify)", 
            "None of the above", "Prefer not to say"
        ],
        "sector_spec": "Specify other sector",
        "service_title": "Service Availed",
        "service_sub": "Select one (1) service only. If evaluating another service, accomplish a separate form.",
        "services": [
            "Medical Services (Consultation, physical exam, treatment, follow-up, referrals)",
            "Maternal and Child Health Services (Prenatal/postnatal care, family planning, newborn care, immunization)",
            "Tuberculosis (TB) Services (TB screening, DOTS treatment, follow-up care)",
            "Animal Bite Treatment Services (Wound care, anti-rabies vaccine, immunoglobulin)",
            "Emergency and Minor Procedure Services (First aid, basic emergency, wound care, minor surgery)",
            "Laboratory and Diagnostic Services (Laboratory tests, diagnostic imaging)",
            "Dental Services (Dental consultation, examination, treatment, procedures)",
            "Rehabilitation Services (Physical therapy, occupational therapy, rehab)",
            "Pharmaceutical Services (Dispensing medicines, counseling, pharmacy services)",
            "Health Promotion and Preventive Services (Health education, nutrition, mental health, smoking cessation)",
            "Administrative and Client Support Services (Medical certificates, records, referrals)",
            "Other Services (Specify)"
        ],
        "srv_spec": "Specify other service",
        "cc_title": "Citizen’s Charter (CC) - For government PCF only",
        "cc_desc": "The Citizen’s Charter outlines service standards commitments under RA 11032.",
        "cc1": "CC 1. Which of the following best describes your awareness of a Citizen’s Charter?",
        "cc1_opts": [
            "1. I know what a CC is and I saw this facility’s CC.",
            "2. I know what a CC is but I did NOT see this facility’s CC.",
            "3. I learned of the CC only when I saw this facility’s CC.",
            "4. I do not know what a CC is and I did not see one in this facility. (Enter N/A for CC 2 & 3)"
        ],
        "cc2": "CC 2. If aware of CC, would you say that the CC of this facility was...?",
        "cc2_opts": ["1. Easy to see", "2. Somewhat easy to see", "3. Difficult to see", "4. Not visible at all", "5. Not Applicable (N/A)"],
        "cc3": "CC 3. If aware of CC, how much did the CC help you in your transaction?",
        "cc3_opts": ["1. Helped very much", "2. Somewhat helped", "3. Did not help", "4. Not Applicable (N/A)"],
        "matrix_title": "Evaluation Matrix",
        "matrix_sub": "Put your rating for each item:",
        "likert_opts": {5: "😊 Strongly Agree", 4: "🙂 Agree", 3: "😐 Neither Agree Nor Disagree", 2: "🙁 Disagree", 1: "☹️ Strongly Disagree", "N/A": "N/A"},
        "fb_pos": "What did you appreciate most about the services you received? (Optional)",
        "fb_imp": "What can we improve to make your experience better? (Optional)",
        "submit_btn": "Submit Survey",
        "success_msg": "Thank you! Your survey response has been securely and anonymously recorded.",
        "cat_a": "A. Infrastructure and Processes",
        "cat_b": "B. Client Engagement and Empowerment",
        "cat_c": "C. Culture of Responsiveness",
        "cat_os": "Overall Satisfaction",
        "stmts": {
            "a1": "The facility, including consultation rooms and common areas, was clean, orderly, well-lit, well-ventilated, and comfortable.",
            "a2": "The restrooms were clean, odor-free, functional, and had an adequate water supply.",
            "a3": "The facilities and equipment needed for my care were available and functional.",
            "a4": "The service was provided within a reasonable amount of time. (SQD1)",
            "a5": "The staff explained and followed the service steps and requirements, and helped me when needed. (SQD2)",
            "a6": "The steps for getting the service were easy to follow, and the queue was organized. (SQD3)",
            "a7": "Service information was easily accessible at the facility or on its website. (SQD4)",
            "b1": "Healthcare staff clearly explained my medical condition, proposed procedures, possible risks, and alternatives.",
            "b2": "My privacy was respected, and my personal and medical information was kept confidential.",
            "b3": "My cultural beliefs, preferences, and care decisions were respected.",
            "b4": "The staff encouraged me to join activities or programs that can help improve my health.",
            "b5": "Needed services were provided, or reasons for denial were clearly explained. (SQD8)",
            "b6": "Service fees were reasonable for the services provided. (SQD5) (N/A if free)",
            "c1": "Services were provided fairly, without favoritism (walang palakasan). (SQD6)",
            "c2": "Staff were courteous, prompt, and helpful. (SQD7)",
            "os": "Services provided were satisfactory and recommendable. (SQD0)"
        }
    },
    "fil": {
        "title": "PASILIDAD NG PANGUNAHING LUNAS - PAGSUSURI SA KARANASAN NG KLIYENTE (PCF-CES)",
        "subtitle": "Ang inyong mga puna at suhestiyon ay makatutulong upang mapabuti ang aming serbisyo.",
        "privacy": "Mananatiling kumpidensyal ang inyong mga sagot at iuulat nang hindi kayo nakikilala, alinsunod sa Data Privacy Act of 2012.",
        "facility": "Pangalan ng Pasilidad Pangkalusugan",
        "facility_placeholder": "Piliin o i-type ang pasilidad",
        "visit_date": "Petsa ng Pagbisita",
        "respondent_header": "Impormasyon ng Respondente",
        "respondent_sub": "Sagutan nang tama at kumpleto ang lahat ng bahagi.",
        "client_type": "Uri ng Kliyente",
        "client_types": ["Pasyente", "Kasama ng Pasyente", "Negosyo", "Gobyerno"],
        "age": "Edad",
        "sex": "Kasarian",
        "sex_opts": ["Babae", "Lalaki", "Mas pinipiling hindi sabihin"],
        "region": "Rehiyon ng Tirahan",
        "reg_opts": ["Sa loob ng Rehiyong ito", "Sa labas ng Rehiyong ito (Tukuyin)", "Mas pinipiling hindi sabihin"],
        "reg_spec": "Tukuyin ang rehiyon sa labas",
        "religion": "Relihiyon",
        "rel_none": "Wala",
        "rel_pns": "Mas pinipiling hindi sabihin",
        "rel_spec": "Tukuyin ang relihiyon",
        "education": "Pinakamataas na Antas ng Edukasyon",
        "edu_opts": ["Walang pormal na edukasyon", "Elementarya", "Sekondarya (High School)", "Teknikal/Bokasyonal", "Kolehiyo", "Postgradwado", "Mas pinipiling hindi sabihin"],
        "travel": "Tagal ng Biyahe Papunta sa Pasilidad",
        "travel_opts": ["Wala pang 15 minuto", "15–30 minuto", "31–60 minuto", "Higit sa 60 minuto", "Mas pinipiling hindi sumagot"],
        "sector_title": "Pangkat ng Populasyon / Kinabibilangang Sektor (Piliin ang lahat ng naaangkop)",
        "sectors": [
            "Solong Magulang (Solo Parent)", "Taong may Kapansanan (PWD)", 
            "Katutubo (ICC/IP)", "Miyembro ng Pamilyang Benepisyaryo ng 4Ps",
            "Migranteng Manggagawa / OFW", "Taong Napilitang Lumikas sa Tirahan (IDP)", "Iba pa (Tukuyin)", 
            "Wala sa mga nabanggit", "Mas pinipiling hindi sumagot"
        ],
        "sector_spec": "Tukuyin ang iba pang sektor",
        "service_title": "Serbisyong Natanggap",
        "sub_service": "Pumili lamang ng isang serbisyo. Para sa iba pang serbisyo, sagutan ang hiwalay na form.",
        "services": [
            "Medical Services (Consultation, physical exam, treatment, follow-up, referrals)",
            "Maternal and Child Health Services (Prenatal/postnatal care, family planning, newborn care, immunization)",
            "Tuberculosis (TB) Services (TB screening, DOTS treatment, follow-up care)",
            "Animal Bite Treatment Services (Wound care, anti-rabies vaccine, immunoglobulin)",
            "Emergency and Minor Procedure Services (First aid, basic emergency, wound care, minor surgery)",
            "Laboratory and Diagnostic Services (Laboratory tests, diagnostic imaging)",
            "Dental Services (Dental consultation, examination, treatment, procedures)",
            "Rehabilitation Services (Physical therapy, occupational therapy, rehab)",
            "Pharmaceutical Services (Dispensing medicines, counseling, pharmacy services)",
            "Health Promotion and Preventive Services (Health education, nutrition, mental health, smoking cessation)",
            "Administrative and Client Support Services (Medical certificates, records, referrals)",
            "Iba pang serbisyo (Tukuyin)"
        ],
        "srv_spec": "Tukuyin ang iba pang serbisyo",
        "cc_title": "Citizen’s Charter (CC) - Para sa pasilidad ng gobyerno lamang",
        "cc_desc": "Ang Citizen's Charter ay dokumentong naglalahad ng mga serbisyo at pamantayan alinsunod sa RA 11032.",
        "cc1": "CC 1. Alin sa mga sumusunod ang naglalarawan sa iyong kaalaman sa Citizen’s Charter (CC)?",
        "cc1_opts": [
            "1. Alam ko kung ano ang CC at nakita ko ito sa pasilidad na ito.",
            "2. Alam ko kung ano ang CC pero hindi ko ito nakita sa pasilidad na ito.",
            "3. Nalaman ko kung ano ang CC nang makita ko ito sa pasilidad na ito.",
            "4. Hindi ko alam kung ano ang CC at wala akong nakita sa pasilidad na ito. (Piliin ang N/A sa CC 2 at 3)"
        ],
        "cc2": "CC 2. Kung alam ang CC, masasabi mo ba na ang CC ng pasilidad na ito ay...?",
        "cc2_opts": ["1. Madaling makita", "2. Medyo madali makita", "3. Mahirap makita", "4. Hindi nakikita", "5. Hindi angkop (N/A)"],
        "cc3": "CC 3. Kung alam ang CC, gaano ito nakatulong sa inyong pagkuha ng serbisyo?",
        "cc3_opts": ["1. Labis na nakatulong", "2. Nakatulong naman", "3. Hindi nakatulong", "4. Hindi angkop (N/A)"],
        "matrix_title": "Talahanayan ng Pagsusuri",
        "matrix_sub": "Lagyan ng rating ang bawat aytem batay sa iyong karanasan:",
        "likert_opts": {5: "😊 Lubos na Sang-ayon", 4: "🙂 Sang-ayon", 3: "😐 Hindi Tiyak", 2: "🙁 Hindi Sang-ayon", 1: "☹️ Lubos na Hindi Sang-ayon", "N/A": "Hindi Angkop"},
        "fb_pos": "(Opsyonal) Ano ang pinakanagustuhan ninyo sa aming serbisyo?",
        "fb_imp": "(Opsyonal) Ano pa ang maaari naming pagbutihin?",
        "submit_btn": "Ipadala ang Survey",
        "success_msg": "Maraming salamat! Ang inyong tugon ay ligtas at kumpidensyal na naitala.",
        "cat_a": "A. Imprastruktura at mga Proseso",
        "cat_b": "B. Pakikilahok at Pagpapasya sa mga Kliyente",
        "cat_c": "C. Maayos na Pagtugon sa mga Kliyente",
        "cat_os": "Pangkalahatang Kasiyahan",
        "stmts": {
            "a1": "Malinis, maayos, maliwanag, maaliwalas, at komportable ang pasilidad, kabilang ang mga silid at karaniwang lugar.",
            "a2": "Malinis, walang mabahong amoy, maayos ang mga kagamitan, at may sapat na suplay ng tubig ang mga palikuran.",
            "a3": "May sapat at gumaganang pasilidad at kagamitan para sa aking pangangalaga.",
            "a4": "Naibibigay ang serbisyo sa loob ng makatwirang oras. (SQD1)",
            "a5": "Ipinaliwanag at sinunod ng mga kawani ang mga hakbang at kinakailangan sa serbisyo, at tinulungan ako kung kailangan. (SQD2)",
            "a6": "Madaling sundin ang mga hakbang sa pagkuha ng serbisyo at maayos ang sistema ng pagpila. (SQD3)",
            "a7": "Madaling makita ang impormasyon tungkol sa mga serbisyo sa ospital o sa website nito. (SQD4)",
            "b1": "Malinaw na ipinaliwanag sa akin ang aking kondisyon, mga mungkahing paggamot o pamamaraan, posibleng panganib, at iba pang opsyon.",
            "b2": "Iginalang ang aking privacy at pinanatiling kumpidensiyal ang aking personal at medikal na impormasyon.",
            "b3": "Iginalang ang aking kultura, mga kagustuhan, at desisyon tungkol sa aking pangangalaga.",
            "b4": "Hinikayat ako ng mga kawani na lumahok sa mga gawain o programa na makatutulong sa pagpapabuti ng aking kalusugan.",
            "b5": "Naibigay ang mga serbisyong kailangan ko, o malinaw na ipinaliwanag kung bakit hindi ito naibigay. (SQD8)",
            "b6": "Makatwiran ang singil para sa ibinigay na serbisyo. (SQD5) (N/A kung libre)",
            "c1": "Patas ang pagbibigay ng serbisyo at walang palakasan. (SQD6)",
            "c2": "Magalang, maagap, at matulungin ang mga kawani. (SQD7)",
            "os": "Nasiyahan ako sa mga serbisyong natanggap ko at mairerekomenda ko ang mga ito sa iba. (SQD0)"
        }
    }
}

# ---------------------------------------------------------
# 3. Streamlit Interface
# ---------------------------------------------------------
st.set_page_config(page_title="PCF-CES Survey", page_icon="🏥", layout="centered")

lang = st.sidebar.radio("Language / Wika", ["English", "Filipino"], index=0)
l_key = "en" if lang == "English" else "fil"
t = CONTENT[l_key]

st.title(t["title"])
st.caption(t["subtitle"])
st.info(t["privacy"])

with st.form("survey_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        facility = st.text_input(t["facility"], placeholder=t["facility_placeholder"])
    with col2:
        visit_date = st.date_input(t["visit_date"], value=datetime.date.today())

    st.subheader(t["respondent_header"])
    st.caption(t["respondent_sub"])

    c1, c2, c3 = st.columns(3)
    with c1:
        client_type = st.radio(t["client_type"], t["client_types"])
    with c2:
        age = st.number_input(t["age"], min_value=0, max_value=120, value=None, step=1)
        sex = st.radio(t["sex"], t["sex_opts"])
    with c3:
        region = st.radio(t["region"], t["reg_opts"])
        region_spec = st.text_input(t["reg_spec"]) if "Specify" in region or "Tukuyin" in region else ""

    col_rel, col_edu = st.columns(2)
    with col_rel:
        rel_text = st.text_input(t["religion"], placeholder="Specify / Tukuyin")
        rel_opts = []
        if st.checkbox(t["rel_none"]): rel_opts.append("None")
        if st.checkbox(t["rel_pns"]): rel_opts.append("Prefer not to say")
        religion_final = rel_text if rel_text else ("/".join(rel_opts) if rel_opts else "—")
    with col_edu:
        education = st.radio(t["education"], t["edu_opts"])

    travel_time = st.radio(t["travel"], t["travel_opts"], horizontal=True)

    st.markdown(f"**{t['sector_title']}**")
    sec_choices = []
    sec_cols = st.columns(2)
    for idx, s in enumerate(t["sectors"]):
        with sec_cols[idx % 2]:
            if st.checkbox(s, key=f"sec_{idx}"):
                sec_choices.append(s)
    
    sec_others = ""
    if "Others (Specify)" in sec_choices or "Iba pa (Tukuyin)" in sec_choices:
        sec_others = st.text_input(t["sector_spec"])

    st.subheader(t["service_title"])
    st.caption(t["sub_service"])
    service = st.radio("", t["services"])
    srv_spec = ""
    if "Other" in service or "Iba pang" in service:
        srv_spec = st.text_input(t["srv_spec"])

    st.subheader(t["cc_title"])
    st.caption(t["cc_desc"])
    cc1 = st.radio(t["cc1"], t["cc1_opts"])
    cc2 = st.radio(t["cc2"], t["cc2_opts"], index=4 if "4." in cc1 else 0)
    cc3 = st.radio(t["cc3"], t["cc3_opts"], index=3 if "4." in cc1 else 0)

    st.subheader(t["matrix_title"])
    st.caption(t["matrix_sub"])

    ratings = {}
    matrix_sections = [
        (t["cat_a"], ["a1", "a2", "a3", "a4", "a5", "a6", "a7"]),
        (t["cat_b"], ["b1", "b2", "b3", "b4", "b5", "b6"]),
        (t["cat_c"], ["c1", "c2"]),
        (t["cat_os"], ["os"])
    ]

    for section_title, keys in matrix_sections:
        st.markdown(f"##### {section_title}")
        for k in keys:
            ratings[k] = st.select_slider(
                t["stmts"][k],
                options=list(t["likert_opts"].keys()),
                format_func=lambda x: t["likert_opts"][x],
                value=5,
                key=f"slider_{k}"
            )

    fb_pos = st.text_area(t["fb_pos"])
    fb_imp = st.text_area(t["fb_imp"])

    submitted = st.form_submit_button(t["submit_btn"])
    if submitted:
        if not facility:
            st.error("Please provide the Name of Health Facility." if l_key == "en" else "Mangyaring ilagay ang Pangalan ng Pasilidad Pangkalusugan.")
        else:
            final_region = f"Outside: {region_spec}" if region_spec else region
            final_sectors = " / ".join(sec_choices)
            if sec_others: final_sectors += f" ({sec_others})"
            final_service = f"Other: {srv_spec}" if srv_spec else service

            row = [
                datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                facility, str(visit_date), client_type, str(age) if age else "—", sex,
                final_region, religion_final, education, travel_time, final_sectors, final_service,
                cc1[0], cc2[0], cc3[0],
                ratings["a1"], ratings["a2"], ratings["a3"], ratings["a4"], ratings["a5"], ratings["a6"], ratings["a7"],
                ratings["b1"], ratings["b2"], ratings["b3"], ratings["b4"], ratings["b5"], ratings["b6"],
                ratings["c1"], ratings["c2"], ratings["os"],
                fb_pos, fb_imp
            ]

            success = append_to_sheet(row)
            if success:
                st.balloons()
                st.success(t["success_msg"])
