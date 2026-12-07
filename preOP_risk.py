import streamlit as st

st.set_page_config(page_title='Pre-OP Risk Calculator', layout='centered')
st.title('수술 전 위험도 계산기')
st.caption('RCRI · ARISCAT · ASA · CCI · Frailty(mFI-5) 기반 협진 보고서 생성기')
st.markdown('---')

##### --- 1. 병력 및 검사 소견 --- #####
st.header('임상소견 및 검사 결과')
col3, col4 = st.columns(2)
with col3:
    st.subheader('Sx & P/Hx')
    sx = st.text_area('주요증상', 'None', height=100)
    phx = st.text_area('과거력(P/Hx)', 'None', height=100)
with col4:
    st.subheader('검사소견')
    ecg = st.text_input('ECG', 'Normal sinus rhythm')
    ech = st.text_area('Echocardiography', 'No RWMA, LVEF 60%', height=100)
    lab = st.text_area('Featured lab', height=100)

st.subheader('Physical Examination')
pe = st.text_area(
    'Chest / Abdomen / Etc',
    'Clear breathing sound bilaterally without crackles. Regular heart beat without murmur. Abdomen soft and non-tender.',
    height=100
)

# 수술 긴급성 — ARISCAT 공통 사용
surgery_emergent = st.selectbox('수술 긴급성', ['Elective', 'Urgent', 'Emergent'])

st.markdown('---')

##### --- 2. RCRI (Revised Cardiac Risk Index) --- #####
st.header('① RCRI — 심장 위험 (Revised Cardiac Risk Index)')
st.caption('Lee et al., Circulation 1999')

rcri_items = {}
rcri_items['high_risk_surgery']        = st.checkbox('1. 고위험 수술 (복강내·흉강내·서혜부 상방 혈관 수술)')
rcri_items['ischemic_heart_disease']   = st.checkbox('2. 허혈성 심질환 병력 (MI, 협심증, 병적 Q파 등)')
rcri_items['congestive_heart_failure'] = st.checkbox('3. 심부전 병력 (폐부종, S3 gallop, PND 등)')
rcri_items['cerebrovascular_disease']  = st.checkbox('4. 뇌혈관질환 병력 (CVA / TIA)')
rcri_items['insulin_dependent_dm']     = st.checkbox('5. 인슐린 사용 당뇨')
rcri_items['renal_impairment']         = st.checkbox('6. 신기능 저하 (Cr > 2.0 mg/dL)')

rcri_score = sum(rcri_items.values())
st.info(f'**RCRI 점수: {rcri_score}점**')

rcri_risk_pct = {0: '0.5%', 1: '1.1%', 2: '5.0%', 3: '>10.0%'}
rcri_risk_pct_val = rcri_risk_pct.get(rcri_score, '>10.0%')

if rcri_score == 0:
    rcri_risk_level = '저위험'
elif rcri_score <= 2:
    rcri_risk_level = '중등도 위험'
else:
    rcri_risk_level = '고위험'

st.markdown(f"""
- **위험 분류**: {rcri_risk_level}
- **주요 심혈관 사건 위험 (MACE, 추정)**: {rcri_risk_pct_val}
""")

st.markdown('---')

##### --- 3. ARISCAT (폐 합병증 위험) --- #####
st.header('② ARISCAT — 폐 합병증 위험')
st.caption('Canet et al., Anesthesiology 2010')

ariscat_cols = st.columns(3)
with ariscat_cols[0]:
    age = st.number_input('나이 (세)', min_value=12, max_value=120, value=65)
    preop_spO2 = st.number_input('기저 SpO₂ (%)', min_value=50, max_value=100, value=97)
with ariscat_cols[1]:
    recent_resp = st.checkbox('최근 1개월 내 호흡기 감염 증상')
    hemoglobin = st.number_input('Hb (g/dL)', min_value=5.0, max_value=20.0, value=12.0)
with ariscat_cols[2]:
    surgery_site = st.selectbox(
        '수술 부위',
        ['기타 (Peripheral / Other)', '상복부 (Upper abdomen)', '흉강내 (Intrathoracic)']
    )
    surgery_duration_hours = st.number_input('예상 수술 시간 (시간)', min_value=0.5, max_value=12.0, value=1.0, step=0.5)

# ARISCAT 점수 계산
ariscat_score = 0
if 51 <= age <= 80:     ariscat_score += 3
elif age > 80:          ariscat_score += 16

if 91 <= preop_spO2 <= 95:  ariscat_score += 8
elif preop_spO2 <= 90:      ariscat_score += 24

if recent_resp:             ariscat_score += 17

if hemoglobin < 10:         ariscat_score += 11

if surgery_site == '흉강내 (Intrathoracic)':      ariscat_score += 24
elif surgery_site == '상복부 (Upper abdomen)':     ariscat_score += 15

if 2 <= surgery_duration_hours < 3:  ariscat_score += 16
elif surgery_duration_hours >= 3:    ariscat_score += 23

emergency = (surgery_emergent != 'Elective')
if emergency:   ariscat_score += 8

st.info(f'**ARISCAT 점수: {ariscat_score}점**')

if ariscat_score < 26:
    ariscat_level = '저위험 (Low risk)'
    ariscat_cx_risk = '1.6%'
elif ariscat_score < 45:
    ariscat_level = '중등도 위험 (Intermediate risk)'
    ariscat_cx_risk = '13.3%'
else:
    ariscat_level = '고위험 (High risk)'
    ariscat_cx_risk = '42.1%'

st.markdown(f"""
- **위험 분류**: {ariscat_level}
- **수술 후 폐 합병증 위험**: {ariscat_cx_risk}
""")

st.markdown('---')

##### --- 4. ASA & METs --- #####
st.header('③ ASA 분류 및 기능적 상태')

asa_class_options = {
    'ASA I'  : '건강한 환자',
    'ASA II' : '경미한 전신 질환 (잘 조절되는 고혈압·당뇨 등)',
    'ASA III': '중등도 이상의 전신 질환 (불안정 협심증, 중증 COPD 등)',
    'ASA IV' : '지속적으로 생명을 위협하는 중증 전신 질환',
    'ASA V'  : '수술 없이 생존 불가능한 위독 상태',
    'ASA VI' : '뇌사 상태 (장기 공여 목적)',
}

asa_selected = st.radio(
    '**ASA-PS (American Society of Anesthesiologists Physical Status)**',
    options=list(asa_class_options.keys()),
    index=1,
    format_func=lambda x: f'{x} — {asa_class_options[x]}'
)

st.subheader('기능적 상태 (Functional Capacity)')
functional_capacity = st.selectbox(
    '4 METs 이상 활동 가능 여부 (계단 2층 오르기 또는 평지 빠르게 걷기)',
    options=['가능 (≥ 4 METs)', '불가능 (< 4 METs)', '평가 불가'],
    index=0
)

st.markdown('---')

##### --- 5. CCI (Charlson Comorbidity Index) --- #####
st.header('④ CCI — 동반 질환 지수 (Charlson Comorbidity Index)')
st.caption('Charlson et al., 1987 / 10년 사망률 추정 보조 지표')

cci_col1, cci_col2 = st.columns(2)
with cci_col1:
    cci_mi          = st.checkbox('심근경색 (과거력)', key='cci_mi')
    cci_chf         = st.checkbox('울혈성 심부전', key='cci_chf')
    cci_pvd         = st.checkbox('말초혈관질환', key='cci_pvd')
    cci_cva         = st.checkbox('뇌혈관질환 / 편마비', key='cci_cva')
    cci_dementia    = st.checkbox('치매', key='cci_dementia')
    cci_copd        = st.checkbox('만성 폐질환 (COPD 등)', key='cci_copd')
    cci_ctd         = st.checkbox('결합조직질환', key='cci_ctd')
    cci_pud         = st.checkbox('소화성 궤양', key='cci_pud')
    cci_liver_mild  = st.checkbox('경증 간질환 (간염, 간경변 무합병증)', key='cci_liver_mild')
with cci_col2:
    cci_dm_no_end   = st.checkbox('당뇨 (장기손상 없음)', key='cci_dm_no_end')
    cci_dm_end      = st.checkbox('당뇨 (장기손상 있음) +2점', key='cci_dm_end')
    cci_renal       = st.checkbox('중등도~중증 신질환', key='cci_renal')
    cci_malignancy  = st.checkbox('악성종양 (최근 5년, 비전이성) +2점', key='cci_malignancy')
    cci_liver_mod   = st.checkbox('중등도~중증 간질환 +3점', key='cci_liver_mod')
    cci_mets        = st.checkbox('전이성 고형암 +6점', key='cci_mets')
    cci_aids        = st.checkbox('AIDS +6점', key='cci_aids')

cci_score = (
    int(cci_mi) + int(cci_chf) + int(cci_pvd) + int(cci_cva) +
    int(cci_dementia) + int(cci_copd) + int(cci_ctd) + int(cci_pud) +
    int(cci_liver_mild) + int(cci_dm_no_end) +
    int(cci_dm_end) * 2 + int(cci_renal) +
    int(cci_malignancy) * 2 +
    int(cci_liver_mod) * 3 +
    int(cci_mets) * 6 + int(cci_aids) * 6
)

cci_score_with_age = cci_score + (1 if 50 <= age < 60 else 2 if 60 <= age < 70 else 3 if 70 <= age < 80 else 4 if age >= 80 else 0)

if cci_score_with_age <= 1:
    cci_mortality = '약 12%'
elif cci_score_with_age <= 2:
    cci_mortality = '약 26%'
elif cci_score_with_age <= 3:
    cci_mortality = '약 52%'
else:
    cci_mortality = '약 85%'

st.info(f'**CCI 점수: {cci_score}점** (나이 보정 포함: {cci_score_with_age}점)')
st.markdown(f'- **10년 추정 사망률**: {cci_mortality}')

st.markdown('---')

##### --- 6. mFI-5 (Modified Frailty Index) --- #####
st.header('⑤ mFI-5 — 허약 지수 (Modified Frailty Index-5)')
st.caption('Subramaniam et al., 2018 / 65세 이상 고령 환자에서 수술 후 합병증·사망 예측')

mfi_col1, mfi_col2 = st.columns(2)
with mfi_col1:
    mfi_dm          = st.checkbox('당뇨 (인슐린 또는 경구 혈당강하제 사용)', key='mfi_dm')
    mfi_chf         = st.checkbox('심부전 (기능 저하 동반)', key='mfi_chf')
    mfi_copd        = st.checkbox('만성 폐질환 또는 폐렴 과거력', key='mfi_copd')
with mfi_col2:
    mfi_htn         = st.checkbox('고혈압 (약물 치료 중)', key='mfi_htn')
    mfi_adl         = st.checkbox('일상생활 기능 의존 (ADL 부분 또는 완전 의존)', key='mfi_adl')

mfi_score = int(mfi_dm) + int(mfi_chf) + int(mfi_copd) + int(mfi_htn) + int(mfi_adl)

if mfi_score == 0:
    mfi_level = '허약 없음 (Non-frail)'
    mfi_risk_note = '수술 위험도 추가 상승 없음'
elif mfi_score <= 2:
    mfi_level = '경도 허약 (Pre-frail / Mildly frail)'
    mfi_risk_note = '수술 후 합병증·사망 위험 중등도 상승'
else:
    mfi_level = '중등도~중증 허약 (Moderately-severely frail)'
    mfi_risk_note = '수술 후 합병증·사망 위험 유의하게 상승 — 수술 전 최적화 및 가족 면담 권고'

st.info(f'**mFI-5 점수: {mfi_score}/5**')
st.markdown(f"""
- **허약 분류**: {mfi_level}
- **임상적 의미**: {mfi_risk_note}
""")

st.markdown('---')

##### --- 7. 통합 권고 --- #####
st.header('통합 협진 권고')
recommendations = []

# RCRI
if rcri_score >= 3:
    recommendations.append('**[심장]** 고위험 심혈관 상태 (MACE 위험 >10%)')
    recommendations.append('  → 비침습적 심장 검사(부하심초음파 또는 핵의학 검사) 및 심장내과 추가 협진 고려 요망')
elif rcri_score == 2:
    recommendations.append('**[심장]** 중등도 심혈관 위험 (MACE 위험 약 5%)')
    recommendations.append('  → 기능 상태(METs)가 4 미만이거나 고위험 수술인 경우 비침습적 심장 검사 검토 권고')
elif rcri_score == 1:
    recommendations.append('**[심장]** 경도 심혈관 위험 (MACE 위험 약 1.1%)')
    recommendations.append('  → 현재 심혈관 위험도는 낮은 편으로, 임상적으로 명백한 활동성 심장 질환이 없다면 추가 검사 없이 수술 진행 가능')
else:
    recommendations.append('**[심장]** 저위험 심혈관 상태 (MACE 위험 약 0.5%)')
    recommendations.append('  → 심혈관계 추가 검사 없이 수술 진행 가능')

# ARISCAT
if ariscat_score >= 45:
    recommendations.append(f'**[호흡기]** 고위험 폐합병증 위험 ({ariscat_cx_risk})')
    recommendations.append('  → 수술 전 폐 최적화(금연 최소 4주, 흡입기 조정, 호흡기 재활) 및 수술 후 집중 호흡기 감시 권고')
elif ariscat_score >= 26:
    recommendations.append(f'**[호흡기]** 중등도 폐합병증 위험 ({ariscat_cx_risk})')
    recommendations.append('  → 수술 전후 호흡기 관리 및 위험 인자(흡연, 저산소혈증) 교정 권고')
else:
    recommendations.append(f'**[호흡기]** 저위험 폐합병증 위험 ({ariscat_cx_risk})')
    recommendations.append('  → 표준적인 수술 후 호흡기 관리 지침 준수')

# Functional capacity
if functional_capacity == '불가능 (< 4 METs)':
    recommendations.append('**[기능]** 기능적 능력 4 METs 미만으로 추정')
    recommendations.append('  → 심폐 기능 저하 가능성 — RCRI 점수와 종합하여 추가 심장/폐 기능 평가 고려')

# CCI
if cci_score_with_age >= 4:
    recommendations.append(f'**[동반 질환]** CCI 나이 보정 점수 {cci_score_with_age}점 — 중증 동반 질환 부담')
    recommendations.append('  → 주요 동반 질환 수술 전 최적화 필요; 수술 후 집중 관리 계획 수립 권고')
elif cci_score_with_age >= 2:
    recommendations.append(f'**[동반 질환]** CCI 나이 보정 점수 {cci_score_with_age}점 — 중등도 동반 질환 부담')
    recommendations.append('  → 각 만성 질환 수술 전 안정 상태 확인 권고')

# mFI-5
if mfi_score >= 3:
    recommendations.append(f'**[허약]** mFI-5 {mfi_score}/5 — 중등도~중증 허약 상태')
    recommendations.append('  → 수술 위험 및 예후에 대한 환자·가족 충분한 설명, 수술 전 영양 상태 및 ADL 최적화 권고')
elif mfi_score >= 1:
    recommendations.append(f'**[허약]** mFI-5 {mfi_score}/5 — 경도 허약 의심')
    recommendations.append('  → 수술 후 조기 보행 및 재활 계획 수립 권고')

# 추가 의견
st.subheader('추가 의견')
add_comm = st.text_area(
    '추가적으로 기재할 사항',
    '전반적인 상태는 비교적 안정적이나, 상기 위험 인자에 대한 수술 전 최적화 및 수술 후 면밀한 감시가 필요합니다.',
    height=150
)

##### --- 8. 최종 보고서 --- #####
st.markdown('---')

final_recommendation_text = '\n'.join([f'- {r}' for r in recommendations])

final_comments = """수술 후 흉통, 호흡곤란, 심계항진, 복부 불편감 등의 증상 발생 시 재의뢰 바랍니다.
협진 의뢰해 주셔서 감사합니다.

내과 유지한 배상"""

asa_desc = asa_class_options[asa_selected]
rcri_note = f'{rcri_score}점 → MACE 위험 {rcri_risk_pct_val} ({rcri_risk_level})'
ariscat_note = f'{ariscat_score}점 → 폐합병증 위험 {ariscat_cx_risk} ({ariscat_level})'
cci_note = f'{cci_score}점 (나이 보정 {cci_score_with_age}점) → 10년 추정 사망률 {cci_mortality}'
mfi_note = f'{mfi_score}/5점 → {mfi_level}'

report = f"""
▣ 수술 전 내과 협진 보고서

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. 주요 소견 및 검사 결과
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[증 상] {sx}
[과거력] {phx}

[심전도] {ecg}
[심초음파] {ech}
[주요 검사] {lab}

[신체 검진]
{pe}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
2. 수술 위험도 평가 요약
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
· ASA-PS      : {asa_selected} ({asa_desc})
· 기능 상태   : {functional_capacity}
· RCRI        : {rcri_note}
· ARISCAT     : {ariscat_note}
· CCI         : {cci_note}
· mFI-5       : {mfi_note}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
3. 통합 협진 권고
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{final_recommendation_text}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
4. 추가 의견
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{add_comm}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{final_comments}
"""

if st.button('📋 최종 협진 보고서 생성', type='primary'):
    st.text_area('최종 협진 보고서 (복사하여 EMR에 붙여넣기)', report, height=900)
