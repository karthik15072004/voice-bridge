import os
from pipeline.translator import translate_word

# ==========================================================================
# 1. VERB CONJUGATION TABLES (Present, Continuous, Past)
# ==========================================================================

# TELUGU VERB TABLE
# Structure: (telugu_root_verb, tense, person, number, gender) -> inflected Telugu verb
INFLECTION_TABLE_TE = {
    # 'తిను' (eat)
    ('తిను', 'Present', '1st', 'singular', 'any'): 'తింటాను',
    ('తిను', 'Present', '1st', 'plural', 'any'): 'తింటాము',
    ('తిను', 'Present', '2nd', 'singular', 'any'): 'తింటావు',
    ('తిను', 'Present', '3rd', 'singular', 'masculine'): 'తింటాడు',
    ('తిను', 'Present', '3rd', 'singular', 'feminine'): 'తింటుంది',
    ('తిను', 'Present', '3rd', 'singular', 'neuter'): 'తింటుంది',
    ('తిను', 'Present', '3rd', 'plural', 'any'): 'తింటారు',
    
    ('తిను', 'Continuous', '1st', 'singular', 'any'): 'తింటున్నాను',
    ('తిను', 'Continuous', '1st', 'plural', 'any'): 'తింటున్నాము',
    ('తిను', 'Continuous', '2nd', 'singular', 'any'): 'తింటున్నావు',
    ('తిను', 'Continuous', '3rd', 'singular', 'masculine'): 'తింటున్నాడు',
    ('తిను', 'Continuous', '3rd', 'singular', 'feminine'): 'తింటుంది',
    ('తిను', 'Continuous', '3rd', 'singular', 'neuter'): 'తింటుంది',
    ('తిను', 'Continuous', '3rd', 'plural', 'any'): 'తింటున్నారు',
    
    ('తిను', 'Past', '1st', 'singular', 'any'): 'తిన్నాను',
    ('తిను', 'Past', '1st', 'plural', 'any'): 'తిన్నాము',
    ('తిను', 'Past', '2nd', 'singular', 'any'): 'తిన్నావు',
    ('తిను', 'Past', '3rd', 'singular', 'masculine'): 'తిన్నాడు',
    ('తిను', 'Past', '3rd', 'singular', 'feminine'): 'తిన్నది',
    ('తిను', 'Past', '3rd', 'singular', 'neuter'): 'తిన్నది',
    ('తిను', 'Past', '3rd', 'plural', 'any'): 'తిన్నారు',

    # 'చదువు' (read/study)
    ('చదువు', 'Present', '1st', 'singular', 'any'): 'చదువుతాను',
    ('చదువు', 'Present', '1st', 'plural', 'any'): 'చదువుతాము',
    ('చదువు', 'Present', '2nd', 'singular', 'any'): 'చదువుతావు',
    ('చదువు', 'Present', '3rd', 'singular', 'masculine'): 'చదువుతాడు',
    ('చదువు', 'Present', '3rd', 'singular', 'feminine'): 'చదువుతుంది',
    ('చదువు', 'Present', '3rd', 'singular', 'neuter'): 'చదువుతుంది',
    ('చదువు', 'Present', '3rd', 'plural', 'any'): 'చదువుతారు',
    
    ('చదువు', 'Continuous', '1st', 'singular', 'any'): 'చదువుతున్నాను',
    ('చదువు', 'Continuous', '1st', 'plural', 'any'): 'చదువుతున్నాము',
    ('చదువు', 'Continuous', '2nd', 'singular', 'any'): 'చదువుతున్నావు',
    ('చదువు', 'Continuous', '3rd', 'singular', 'masculine'): 'చదువుతున్నాడు',
    ('చదువు', 'Continuous', '3rd', 'singular', 'feminine'): 'చదువుతుంది',
    ('చదువు', 'Continuous', '3rd', 'singular', 'neuter'): 'చదువుతుంది',
    ('చదువు', 'Continuous', '3rd', 'plural', 'any'): 'చదువుతున్నారు',
    
    ('చదువు', 'Past', '1st', 'singular', 'any'): 'చదివాను',
    ('చదువు', 'Past', '1st', 'plural', 'any'): 'చదివాము',
    ('చదువు', 'Past', '2nd', 'singular', 'any'): 'చదివావు',
    ('చదువు', 'Past', '3rd', 'singular', 'masculine'): 'చదివాడు',
    ('చదువు', 'Past', '3rd', 'singular', 'feminine'): 'చదివింది',
    ('చదువు', 'Past', '3rd', 'singular', 'neuter'): 'చదివింది',
    ('చదువు', 'Past', '3rd', 'plural', 'any'): 'చదివారు',

    # 'ఆడు' (play)
    ('ఆడు', 'Present', '1st', 'singular', 'any'): 'ఆడుతాను',
    ('ఆడు', 'Present', '1st', 'plural', 'any'): 'ఆడుతాము',
    ('ఆడు', 'Present', '2nd', 'singular', 'any'): 'ఆడుతావు',
    ('ఆడు', 'Present', '3rd', 'singular', 'masculine'): 'ఆడుతాడు',
    ('ఆడు', 'Present', '3rd', 'singular', 'feminine'): 'ఆడుతుంది',
    ('ఆడు', 'Present', '3rd', 'singular', 'neuter'): 'ఆడుతుంది',
    ('ఆడు', 'Present', '3rd', 'plural', 'any'): 'ఆడుతారు',
    
    ('ఆడు', 'Continuous', '1st', 'singular', 'any'): 'ఆడుతున్నాను',
    ('ఆడు', 'Continuous', '1st', 'plural', 'any'): 'ఆడుతున్నాము',
    ('ఆడు', 'Continuous', '2nd', 'singular', 'any'): 'ఆడుతున్నావు',
    ('ఆడు', 'Continuous', '3rd', 'singular', 'masculine'): 'ఆడుతున్నాడు',
    ('ఆడు', 'Continuous', '3rd', 'singular', 'feminine'): 'ఆడుతుంది',
    ('ఆడు', 'Continuous', '3rd', 'singular', 'neuter'): 'ఆడుతుంది',
    ('ఆడు', 'Continuous', '3rd', 'plural', 'any'): 'ఆడుతున్నారు',
    
    ('ఆడు', 'Past', '1st', 'singular', 'any'): 'ఆడాను',
    ('ఆడు', 'Past', '1st', 'plural', 'any'): 'ఆడాము',
    ('ఆడు', 'Past', '2nd', 'singular', 'any'): 'ఆడావు',
    ('ఆడు', 'Past', '3rd', 'singular', 'masculine'): 'ఆడాడు',
    ('ఆడు', 'Past', '3rd', 'singular', 'feminine'): 'ఆడింది',
    ('ఆడు', 'Past', '3rd', 'singular', 'neuter'): 'ఆడింది',
    ('ఆడు', 'Past', '3rd', 'plural', 'any'): 'ఆడారు',

    # 'పరుగెత్తు' (run)
    ('పరుగెత్తు', 'Present', '1st', 'singular', 'any'): 'పరుగెత్తుతాను',
    ('పరుగెత్తు', 'Present', '1st', 'plural', 'any'): 'పరుగెత్తుతాము',
    ('పరుగెత్తు', 'Present', '2nd', 'singular', 'any'): 'పరుగెత్తుతావు',
    ('పరుగెత్తు', 'Present', '3rd', 'singular', 'masculine'): 'పరుగెత్తుతాడు',
    ('పరుగెత్తు', 'Present', '3rd', 'singular', 'feminine'): 'పరుగెత్తుతుంది',
    ('పరుగెత్తు', 'Present', '3rd', 'singular', 'neuter'): 'పరుగెత్తుతుంది',
    ('పరుగెత్తు', 'Present', '3rd', 'plural', 'any'): 'పరుగెత్తుతారు',
    
    ('పరుగెత్తు', 'Continuous', '1st', 'singular', 'any'): 'పరుగెత్తుతున్నాను',
    ('పరుగెత్తు', 'Continuous', '1st', 'plural', 'any'): 'పరుగెత్తుతున్నాము',
    ('పరుగెత్తు', 'Continuous', '2nd', 'singular', 'any'): 'పరుగెత్తుతున్నావు',
    ('పరుగెత్తు', 'Continuous', '3rd', 'singular', 'masculine'): 'పరుగెత్తుతున్నాడు',
    ('పరుగెత్తు', 'Continuous', '3rd', 'singular', 'feminine'): 'పరుగెత్తుతుంది',
    ('పరుగెత్తు', 'Continuous', '3rd', 'singular', 'neuter'): 'పరుగెత్తుతుంది',
    ('పరుగెత్తు', 'Continuous', '3rd', 'plural', 'any'): 'పరుగెత్తుతున్నారు',
    
    ('పరుగెత్తు', 'Past', '1st', 'singular', 'any'): 'పరుగెత్తాను',
    ('పరుగెత్తు', 'Past', '1st', 'plural', 'any'): 'పరుగెత్తాము',
    ('పరుగెత్తు', 'Past', '2nd', 'singular', 'any'): 'పరుగెత్తావు',
    ('పరుగెత్తు', 'Past', '3rd', 'singular', 'masculine'): 'పరుగెత్తాడు',
    ('పరుగెత్తు', 'Past', '3rd', 'singular', 'feminine'): 'పరుగెత్తింది',
    ('పరుగెత్తు', 'Past', '3rd', 'singular', 'neuter'): 'పరుగెత్తింది',
    ('పరుగెత్తు', 'Past', '3rd', 'plural', 'any'): 'పరుగెత్తారు',

    # 'నివసించు' (live)
    ('నివసించు', 'Present', '1st', 'singular', 'any'): 'నివసిస్తాను',
    ('నివసించు', 'Present', '1st', 'plural', 'any'): 'నివసిస్తాము',
    ('నివసించు', 'Present', '2nd', 'singular', 'any'): 'నివసిస్తావు',
    ('నివసించు', 'Present', '3rd', 'singular', 'masculine'): 'నివసిస్తాడు',
    ('నివసించు', 'Present', '3rd', 'singular', 'feminine'): 'నివసిస్తుంది',
    ('నివసించు', 'Present', '3rd', 'singular', 'neuter'): 'నివసిస్తుంది',
    ('నివసించు', 'Present', '3rd', 'plural', 'any'): 'నివసిస్తారు',
    
    ('నివసించు', 'Continuous', '1st', 'singular', 'any'): 'నివసిస్తున్నాను',
    ('నివసించు', 'Continuous', '1st', 'plural', 'any'): 'నివసిస్తున్నాము',
    ('నివసించు', 'Continuous', '2nd', 'singular', 'any'): 'నివసిస్తున్నావు',
    ('నివసించు', 'Continuous', '3rd', 'singular', 'masculine'): 'నివసిస్తున్నాడు',
    ('నివసించు', 'Continuous', '3rd', 'singular', 'feminine'): 'నివసిస్తుంది',
    ('నివసించు', 'Continuous', '3rd', 'singular', 'neuter'): 'నివసిస్తుంది',
    ('నివసించు', 'Continuous', '3rd', 'plural', 'any'): 'నివసిస్తున్నారు',
    
    ('నివసించు', 'Past', '1st', 'singular', 'any'): 'నివసించాను',
    ('నివసించు', 'Past', '1st', 'plural', 'any'): 'నివసించాము',
    ('నివసించు', 'Past', '2nd', 'singular', 'any'): 'నివసించావు',
    ('నివసించు', 'Past', '3rd', 'singular', 'masculine'): 'నివసించాడు',
    ('నివసించు', 'Past', '3rd', 'singular', 'feminine'): 'నివసించింది',
    ('నివసించు', 'Past', '3rd', 'singular', 'neuter'): 'నివసించింది',
    ('నివసించు', 'Past', '3rd', 'plural', 'any'): 'నివసించారు',
}

# HINDI VERB TABLE
INFLECTION_TABLE_HI = {
    # 'खा' (eat)
    ('खा', 'Present', '1st', 'singular', 'any'): 'खाता हूँ',
    ('खा', 'Present', '1st', 'plural', 'any'): 'खाते हैं',
    ('खा', 'Present', '2nd', 'singular', 'any'): 'खाते हो',
    ('खा', 'Present', '3rd', 'singular', 'masculine'): 'खाता है',
    ('खा', 'Present', '3rd', 'singular', 'feminine'): 'खाती है',
    ('खा', 'Present', '3rd', 'singular', 'neuter'): 'खाता है',
    ('खा', 'Present', '3rd', 'plural', 'any'): 'खाते हैं',
    
    ('खा', 'Continuous', '1st', 'singular', 'any'): 'खा रहा हूँ',
    ('खा', 'Continuous', '1st', 'plural', 'any'): 'खा रहे हैं',
    ('खा', 'Continuous', '2nd', 'singular', 'any'): 'खा रहे हो',
    ('खा', 'Continuous', '3rd', 'singular', 'masculine'): 'खा रहा है',
    ('खा', 'Continuous', '3rd', 'singular', 'feminine'): 'खा रही है',
    ('खा', 'Continuous', '3rd', 'singular', 'neuter'): 'खा रहा है',
    ('खा', 'Continuous', '3rd', 'plural', 'any'): 'खा रहे हैं',
    
    ('खा', 'Past', '1st', 'singular', 'any'): 'खाया',
    ('खा', 'Past', '1st', 'plural', 'any'): 'खाया',
    ('खा', 'Past', '2nd', 'singular', 'any'): 'खाया',
    ('खा', 'Past', '3rd', 'singular', 'masculine'): 'खाया',
    ('खा', 'Past', '3rd', 'singular', 'feminine'): 'खाई',
    ('खा', 'Past', '3rd', 'singular', 'neuter'): 'खाया',
    ('खा', 'Past', '3rd', 'plural', 'any'): 'खाए',

    # 'पढ़' (read)
    ('पढ़', 'Present', '1st', 'singular', 'any'): 'पढ़ता हूँ',
    ('पढ़', 'Present', '1st', 'plural', 'any'): 'पढ़ते हैं',
    ('पढ़', 'Present', '2nd', 'singular', 'any'): 'पढ़ते हो',
    ('पढ़', 'Present', '3rd', 'singular', 'masculine'): 'पढ़ता है',
    ('पढ़', 'Present', '3rd', 'singular', 'feminine'): 'पढ़ती है',
    ('पढ़', 'Present', '3rd', 'singular', 'neuter'): 'पढ़ता है',
    ('पढ़', 'Present', '3rd', 'plural', 'any'): 'पढ़ते हैं',
    
    ('पढ़', 'Continuous', '1st', 'singular', 'any'): 'पढ़ रहा हूँ',
    ('पढ़', 'Continuous', '1st', 'plural', 'any'): 'पढ़ रहे हैं',
    ('पढ़', 'Continuous', '2nd', 'singular', 'any'): 'पढ़ रहे हो',
    ('पढ़', 'Continuous', '3rd', 'singular', 'masculine'): 'पढ़ रहा है',
    ('पढ़', 'Continuous', '3rd', 'singular', 'feminine'): 'पढ़ रही है',
    ('पढ़', 'Continuous', '3rd', 'singular', 'neuter'): 'पढ़ रहा है',
    ('पढ़', 'Continuous', '3rd', 'plural', 'any'): 'पढ़ रहे हैं',
    
    ('पढ़', 'Past', '1st', 'singular', 'any'): 'पढ़ा',
    ('पढ़', 'Past', '1st', 'plural', 'any'): 'पढ़ा',
    ('पढ़', 'Past', '2nd', 'singular', 'any'): 'पढ़ा',
    ('पढ़', 'Past', '3rd', 'singular', 'masculine'): 'पढ़ा',
    ('पढ़', 'Past', '3rd', 'singular', 'feminine'): 'पढ़ी',
    ('पढ़', 'Past', '3rd', 'singular', 'neuter'): 'पढ़ा',
    ('पढ़', 'Past', '3rd', 'plural', 'any'): 'पढ़े',

    # 'खेल' (play)
    ('खेल', 'Present', '1st', 'singular', 'any'): 'खेलता हूँ',
    ('खेल', 'Present', '1st', 'plural', 'any'): 'खेलते हैं',
    ('खेल', 'Present', '2nd', 'singular', 'any'): 'खेलते हो',
    ('खेल', 'Present', '3rd', 'singular', 'masculine'): 'खेलता है',
    ('खेल', 'Present', '3rd', 'singular', 'feminine'): 'खेलती है',
    ('खेल', 'Present', '3rd', 'singular', 'neuter'): 'खेलता है',
    ('खेल', 'Present', '3rd', 'plural', 'any'): 'खेलते हैं',
    
    ('खेल', 'Continuous', '1st', 'singular', 'any'): 'खेल रहा हूँ',
    ('खेल', 'Continuous', '1st', 'plural', 'any'): 'खेल रहे हैं',
    ('खेल', 'Continuous', '2nd', 'singular', 'any'): 'खेल रहे हो',
    ('खेल', 'Continuous', '3rd', 'singular', 'masculine'): 'खेल रहा है',
    ('खेल', 'Continuous', '3rd', 'singular', 'feminine'): 'खेल रही है',
    ('खेल', 'Continuous', '3rd', 'singular', 'neuter'): 'खेल रहा है',
    ('खेल', 'Continuous', '3rd', 'plural', 'any'): 'खेल रहे हैं',
    
    ('खेल', 'Past', '1st', 'singular', 'any'): 'खेला',
    ('खेल', 'Past', '1st', 'plural', 'any'): 'खेला',
    ('खेल', 'Past', '2nd', 'singular', 'any'): 'खेला',
    ('खेल', 'Past', '3rd', 'singular', 'masculine'): 'खेला',
    ('खेल', 'Past', '3rd', 'singular', 'feminine'): 'खेली',
    ('खेल', 'Past', '3rd', 'singular', 'neuter'): 'खेला',
    ('खेल', 'Past', '3rd', 'plural', 'any'): 'खेले',

    # 'दौड़' (run)
    ('दौड़', 'Present', '1st', 'singular', 'any'): 'दौड़ता हूँ',
    ('दौड़', 'Present', '1st', 'plural', 'any'): 'दौड़ते हैं',
    ('दौड़', 'Present', '2nd', 'singular', 'any'): 'दौड़ते हो',
    ('दौड़', 'Present', '3rd', 'singular', 'masculine'): 'दौड़ता है',
    ('दौड़', 'Present', '3rd', 'singular', 'feminine'): 'दौड़ती है',
    ('दौड़', 'Present', '3rd', 'singular', 'neuter'): 'दौड़ता है',
    ('दौड़', 'Present', '3rd', 'plural', 'any'): 'दौड़ते हैं',
    
    ('दौड़', 'Continuous', '1st', 'singular', 'any'): 'दौड़ रहा हूँ',
    ('दौड़', 'Continuous', '1st', 'plural', 'any'): 'दौड़ रहे हैं',
    ('दौड़', 'Continuous', '2nd', 'singular', 'any'): 'दौड़ रहे हो',
    ('दौड़', 'Continuous', '3rd', 'singular', 'masculine'): 'दौड़ रहा है',
    ('दौड़', 'Continuous', '3rd', 'singular', 'feminine'): 'दौड़ रही है',
    ('दौड़', 'Continuous', '3rd', 'singular', 'neuter'): 'दौड़ रहा है',
    ('दौड़', 'Continuous', '3rd', 'plural', 'any'): 'दौड़ रहे हैं',
    
    ('दौड़', 'Past', '1st', 'singular', 'any'): 'दौड़ा',
    ('दौड़', 'Past', '1st', 'plural', 'any'): 'दौड़ा',
    ('दौड़', 'Past', '2nd', 'singular', 'any'): 'दौड़ा',
    ('दौड़', 'Past', '3rd', 'singular', 'masculine'): 'दौड़ा',
    ('दौड़', 'Past', '3rd', 'singular', 'feminine'): 'दौड़ी',
    ('दौड़', 'Past', '3rd', 'singular', 'neuter'): 'दौड़ा',
    ('दौड़', 'Past', '3rd', 'plural', 'any'): 'दौड़े',

    # 'रह' (live)
    ('रह', 'Present', '1st', 'singular', 'any'): 'रहता हूँ',
    ('रह', 'Present', '1st', 'plural', 'any'): 'रहते हैं',
    ('रह', 'Present', '2nd', 'singular', 'any'): 'रहते हो',
    ('रह', 'Present', '3rd', 'singular', 'masculine'): 'रहता है',
    ('रह', 'Present', '3rd', 'singular', 'feminine'): 'रहती है',
    ('रह', 'Present', '3rd', 'singular', 'neuter'): 'रहता है',
    ('रह', 'Present', '3rd', 'plural', 'any'): 'रहते हैं',
    
    ('रह', 'Continuous', '1st', 'singular', 'any'): 'रह रहा हूँ',
    ('रह', 'Continuous', '1st', 'plural', 'any'): 'रह रहे हैं',
    ('रह', 'Continuous', '2nd', 'singular', 'any'): 'रह रहे हो',
    ('रह', 'Continuous', '3rd', 'singular', 'masculine'): 'रह रहा है',
    ('रह', 'Continuous', '3rd', 'singular', 'feminine'): 'रह रही है',
    ('रह', 'Continuous', '3rd', 'singular', 'neuter'): 'रह रहा है',
    ('रह', 'Continuous', '3rd', 'plural', 'any'): 'रह रहे हैं',
    
    ('रह', 'Past', '1st', 'singular', 'any'): 'रहा',
    ('रह', 'Past', '1st', 'plural', 'any'): 'रहा',
    ('रह', 'Past', '2nd', 'singular', 'any'): 'रहा',
    ('रह', 'Past', '3rd', 'singular', 'masculine'): 'रहा',
    ('रह', 'Past', '3rd', 'singular', 'feminine'): 'रही',
    ('रह', 'Past', '3rd', 'singular', 'neuter'): 'रहा',
    ('रह', 'Past', '3rd', 'plural', 'any'): 'रहे',
}

# TAMIL VERB TABLE
INFLECTION_TABLE_TA = {
    # 'சாப்பிடு' (eat)
    ('சாப்பிடு', 'Present', '1st', 'singular', 'any'): 'சாப்பிடுகிறேன்',
    ('சாப்பிடு', 'Present', '1st', 'plural', 'any'): 'சாப்பிடுகிறோம்',
    ('சாப்பிடு', 'Present', '2nd', 'singular', 'any'): 'சாப்பிடுகிறாய்',
    ('சாப்பிடு', 'Present', '3rd', 'singular', 'masculine'): 'சாப்பிடுகிறான்',
    ('சாப்பிடு', 'Present', '3rd', 'singular', 'feminine'): 'சாப்பிடுகிறாள்',
    ('சாப்பிடு', 'Present', '3rd', 'singular', 'neuter'): 'சாப்பிடுகிறது',
    ('சாப்பிடு', 'Present', '3rd', 'plural', 'any'): 'சாப்பிடுகிறார்கள்',
    
    ('சாப்பிடு', 'Continuous', '1st', 'singular', 'any'): 'சாப்பிட்டுக் கொண்டிருக்கிறேன்',
    ('சாப்பிடு', 'Continuous', '1st', 'plural', 'any'): 'சாப்பிட்டுக் கொண்டிருக்கிறோம்',
    ('சாப்பிடு', 'Continuous', '2nd', 'singular', 'any'): 'சாப்பிட்டுக் கொண்டிருக்கிறாய்',
    ('சாப்பிடு', 'Continuous', '3rd', 'singular', 'masculine'): 'சாப்பிட்டுக் கொண்டிருக்கிறான்',
    ('சாப்பிடு', 'Continuous', '3rd', 'singular', 'feminine'): 'சாப்பிட்டுக் கொண்டிருக்கிறாள்',
    ('சாப்பிடு', 'Continuous', '3rd', 'singular', 'neuter'): 'சாப்பிட்டுக் கொண்டிருக்கிறது',
    ('சாப்பிடு', 'Continuous', '3rd', 'plural', 'any'): 'சாப்பிட்டுக் கொண்டிருக்கிறார்கள்',

    # 'படி' (read)
    ('படி', 'Present', '1st', 'singular', 'any'): 'படிக்கிறேன்',
    ('படி', 'Present', '1st', 'plural', 'any'): 'படிக்கிறோம்',
    ('படி', 'Present', '2nd', 'singular', 'any'): 'படிக்கிறாய்',
    ('படி', 'Present', '3rd', 'singular', 'masculine'): 'படிக்கிறான்',
    ('படி', 'Present', '3rd', 'singular', 'feminine'): 'படிக்கிறாள்',
    ('படி', 'Present', '3rd', 'singular', 'neuter'): 'படிக்கிறது',
    ('படி', 'Present', '3rd', 'plural', 'any'): 'படிக்கிறார்கள்',
    
    ('படி', 'Continuous', '1st', 'singular', 'any'): 'படித்துக் கொண்டிருக்கிறேன்',
    ('படி', 'Continuous', '1st', 'plural', 'any'): 'படித்துக் கொண்டிருக்கிறோம்',
    ('படி', 'Continuous', '2nd', 'singular', 'any'): 'படித்துக் கொண்டிருக்கிறாய்',
    ('படி', 'Continuous', '3rd', 'singular', 'masculine'): 'படித்துக் கொண்டிருக்கிறான்',
    ('படி', 'Continuous', '3rd', 'singular', 'feminine'): 'படித்துக் கொண்டிருக்கிறாள்',
    ('படி', 'Continuous', '3rd', 'singular', 'neuter'): 'படித்துக் கொண்டிருக்கிறது',
    ('படி', 'Continuous', '3rd', 'plural', 'any'): 'படித்துக் கொண்டிருக்கிறார்கள்',

    # 'விளையாடு' (play)
    ('விளையாடு', 'Present', '1st', 'singular', 'any'): 'விளையாடுகிறேன்',
    ('விளையாடு', 'Present', '1st', 'plural', 'any'): 'விளையாடுகிறோம்',
    ('விளையாடு', 'Present', '2nd', 'singular', 'any'): 'விளையாடுகிறாய்',
    ('விளையாடு', 'Present', '3rd', 'singular', 'masculine'): 'விளையாடுகிறான்',
    ('விளையாடு', 'Present', '3rd', 'singular', 'feminine'): 'விளையாடுகிறாள்',
    ('விளையாடு', 'Present', '3rd', 'singular', 'neuter'): 'விளையாடுகிறது',
    ('விளையாடு', 'Present', '3rd', 'plural', 'any'): 'விளையாடுகிறார்கள்',
    
    ('விளையாடு', 'Continuous', '1st', 'singular', 'any'): 'விளையாடிக் கொண்டிருக்கிறேன்',
    ('விளையாடு', 'Continuous', '1st', 'plural', 'any'): 'விளையாடிக் கொண்டிருக்கிறோம்',
    ('விளையாடு', 'Continuous', '2nd', 'singular', 'any'): 'விளையாடிக் கொண்டிருக்கிறாய்',
    ('விளையாடு', 'Continuous', '3rd', 'singular', 'masculine'): 'விளையாடிக் கொண்டிருக்கிறான்',
    ('விளையாடு', 'Continuous', '3rd', 'singular', 'feminine'): 'விளையாடிக் கொண்டிருக்கிறாள்',
    ('விளையாடு', 'Continuous', '3rd', 'singular', 'neuter'): 'விளையாடிக் கொண்டிருக்கிறது',
    ('விளையாடு', 'Continuous', '3rd', 'plural', 'any'): 'விளையாடிக் கொண்டிருக்கிறார்கள்',

    # 'ஓடு' (run)
    ('ஓடு', 'Present', '1st', 'singular', 'any'): 'ஓடுகிறேன்',
    ('ஓடு', 'Present', '1st', 'plural', 'any'): 'ஓடுகிறோம்',
    ('ஓடு', 'Present', '2nd', 'singular', 'any'): 'ஓடுகிறாய்',
    ('ஓடு', 'Present', '3rd', 'singular', 'masculine'): 'ஓடுகிறான்',
    ('ஓடு', 'Present', '3rd', 'singular', 'feminine'): 'ஓடுகிறாள்',
    ('ஓடு', 'Present', '3rd', 'singular', 'neuter'): 'ஓடுகிறது',
    ('ஓடு', 'Present', '3rd', 'plural', 'any'): 'ஓடுகிறார்கள்',
    
    ('ஓடு', 'Continuous', '1st', 'singular', 'any'): 'ஓடிக் கொண்டிருக்கிறேன்',
    ('ஓடு', 'Continuous', '1st', 'plural', 'any'): 'ஓடிக் கொண்டிருக்கிறோம்',
    ('ஓடு', 'Continuous', '2nd', 'singular', 'any'): 'ஓடிக் கொண்டிருக்கிறாய்',
    ('ஓடு', 'Continuous', '3rd', 'singular', 'masculine'): 'ஓடிக் கொண்டிருக்கிறான்',
    ('ஓடு', 'Continuous', '3rd', 'singular', 'feminine'): 'ஓடிக் கொண்டிருக்கிறாள்',
    ('ஓடு', 'Continuous', '3rd', 'singular', 'neuter'): 'ஓடிக் கொண்டிருக்கிறது',
    ('ஓடு', 'Continuous', '3rd', 'plural', 'any'): 'ஓடிக் கொண்டிருக்கிறார்கள்',

    # 'வசி' (live)
    ('வசி', 'Present', '1st', 'singular', 'any'): 'வசிக்கிறேன்',
    ('வசி', 'Present', '1st', 'plural', 'any'): 'வசிக்கிறோம்',
    ('வசி', 'Present', '2nd', 'singular', 'any'): 'வசிக்கிறாய்',
    ('வசி', 'Present', '3rd', 'singular', 'masculine'): 'வசிக்கிறான்',
    ('வசி', 'Present', '3rd', 'singular', 'feminine'): 'வசிக்கிறாள்',
    ('வசி', 'Present', '3rd', 'singular', 'neuter'): 'வசிக்கிறது',
    ('வசி', 'Present', '3rd', 'plural', 'any'): 'வசிக்கிறார்கள்',
    
    ('வசி', 'Continuous', '1st', 'singular', 'any'): 'வசித்துக் கொண்டிருக்கிறேன்',
    ('வசி', 'Continuous', '1st', 'plural', 'any'): 'வசித்துக் கொண்டிருக்கிறோம்',
    ('வசி', 'Continuous', '2nd', 'singular', 'any'): 'வசித்துக் கொண்டிருக்கிறாய்',
    ('வசி', 'Continuous', '3rd', 'singular', 'masculine'): 'வசித்துக் கொண்டிருக்கிறான்',
    ('வசி', 'Continuous', '3rd', 'singular', 'feminine'): 'வசித்துக் கொண்டிருக்கிறாள்',
    ('வசி', 'Continuous', '3rd', 'singular', 'neuter'): 'வசித்துக் கொண்டிருக்கிறது',
    ('வசி', 'Continuous', '3rd', 'plural', 'any'): 'வசித்துக் கொண்டிருக்கிறார்கள்',

    ('வசி', 'Past', '1st', 'singular', 'any'): 'வசித்தேன்',
    ('வசி', 'Past', '1st', 'plural', 'any'): 'வசித்தோம்',
    ('வசி', 'Past', '2nd', 'singular', 'any'): 'வசித்தாய்',
    ('வசி', 'Past', '3rd', 'singular', 'masculine'): 'வசித்தான்',
    ('வசி', 'Past', '3rd', 'singular', 'feminine'): 'வசித்தாள்',
    ('வசி', 'Past', '3rd', 'singular', 'neuter'): 'வசித்தது',
    ('வசி', 'Past', '3rd', 'plural', 'any'): 'வசித்தார்கள்',

    # Past tense for other Tamil verbs
    # 'சாப்பிடு' (eat)
    ('சாப்பிடு', 'Past', '1st', 'singular', 'any'): 'சாப்பிட்டேன்',
    ('சாப்பிடு', 'Past', '1st', 'plural', 'any'): 'சாப்பிட்டோம்',
    ('சாப்பிடு', 'Past', '2nd', 'singular', 'any'): 'சாப்பிட்டாய்',
    ('சாப்பிடு', 'Past', '3rd', 'singular', 'masculine'): 'சாப்பிட்டான்',
    ('சாப்பிடு', 'Past', '3rd', 'singular', 'feminine'): 'சாப்பிட்டாள்',
    ('சாப்பிடு', 'Past', '3rd', 'singular', 'neuter'): 'சாப்பிட்டது',
    ('சாப்பிடு', 'Past', '3rd', 'plural', 'any'): 'சாப்பிட்டார்கள்',

    # 'படி' (read)
    ('படி', 'Past', '1st', 'singular', 'any'): 'படித்தேன்',
    ('படி', 'Past', '1st', 'plural', 'any'): 'படித்தோம்',
    ('படி', 'Past', '2nd', 'singular', 'any'): 'படித்தாய்',
    ('படி', 'Past', '3rd', 'singular', 'masculine'): 'படித்தான்',
    ('படி', 'Past', '3rd', 'singular', 'feminine'): 'படித்தாள்',
    ('படி', 'Past', '3rd', 'singular', 'neuter'): 'படித்தது',
    ('படி', 'Past', '3rd', 'plural', 'any'): 'படித்தார்கள்',

    # 'விளையாடு' (play)
    ('விளையாடு', 'Past', '1st', 'singular', 'any'): 'விளையாடினேன்',
    ('விளையாடு', 'Past', '1st', 'plural', 'any'): 'விளையாடினோம்',
    ('விளையாடு', 'Past', '2nd', 'singular', 'any'): 'விளையாடினாய்',
    ('விளையாடு', 'Past', '3rd', 'singular', 'masculine'): 'விளையாடினான்',
    ('விளையாடு', 'Past', '3rd', 'singular', 'feminine'): 'விளையாடினாள்',
    ('விளையாடு', 'Past', '3rd', 'singular', 'neuter'): 'விளையாடியது',
    ('விளையாடு', 'Past', '3rd', 'plural', 'any'): 'விளையாடினார்கள்',

    # 'ஓடு' (run)
    ('ஓடு', 'Past', '1st', 'singular', 'any'): 'ஓடினேன்',
    ('ஓடு', 'Past', '1st', 'plural', 'any'): 'ஓடினோம்',
    ('ஓடு', 'Past', '2nd', 'singular', 'any'): 'ஓடினாய்',
    ('ஓடு', 'Past', '3rd', 'singular', 'masculine'): 'ஓடினான்',
    ('ஓடு', 'Past', '3rd', 'singular', 'feminine'): 'ஓடினாள்',
    ('ஓடு', 'Past', '3rd', 'singular', 'neuter'): 'ஓடியது',
    ('ஓடு', 'Past', '3rd', 'plural', 'any'): 'ஓடினார்கள்',
}

# MALAYALAM VERB TABLE (Gender/Person neutral, inflects on Tense only)
INFLECTION_TABLE_ML = {
    # 'കഴി' (eat)
    ('കഴി', 'Present'): 'കഴിക്കുന്നു',
    ('കഴി', 'Continuous'): 'കഴിക്കുകയാണ്',
    ('കഴി', 'Past'): 'കഴിച്ചു',
    
    # 'വായി' (read)
    ('വായി', 'Present'): 'വായിക്കുന്നു',
    ('വായി', 'Continuous'): 'വായിക്കുകയാണ്',
    ('വായി', 'Past'): 'വായിച്ചു',

    # 'കളി' (play)
    ('കളി', 'Present'): 'കളിക്കുന്നു',
    ('കളി', 'Continuous'): 'കളിക്കുകയാണ്',
    ('കളി', 'Past'): 'കളിച്ചു',

    # 'ഓട്' (run)
    ('ഓട്', 'Present'): 'ഓടുന്നു',
    ('ഓട്', 'Continuous'): 'ഓടുകയാണ്',
    ('ഓട്', 'Past'): 'ഓടി',

    # 'താമസിക്കുക' (live)
    ('താമസിക്കുക', 'Present'): 'താമസിക്കുന്നു',
    ('താമസിക്കുക', 'Continuous'): 'താമസിക്കുകയാണ്',
    ('താമസിക്കുക', 'Past'): 'താമസിച്ചു',

    # 'പഠിക്ക്' (study)
    ('പഠിക്ക്', 'Present'): 'പഠിക്കുന്നു',
    ('പഠിക്ക്', 'Continuous'): 'പഠിക്കുകയാണ്',
    ('പഠിക്ക്', 'Past'): 'പഠിച്ചു',
}

# ==========================================================================
# 2. NOUN PLURALIZATION TABLES
# ==========================================================================

NOUN_PLURAL_TE = {
    'पुस्तकम': 'పుస్తకాలు',
    'పుस्तకం': 'పుస్తకాలు',
    'పండు': 'పండ్లు',
    'మామిడికాయ': 'మామిడికాయలు',
    'ఆపిల్': 'ఆపిల్స్',
    'అరటిపండు': 'అరటిపండ్లు',
    'పాఠశాల': 'పాఠశాలలు',
    'ఉపాధ్యాయుడు': 'ఉపాధ్యాయులు',
    'విద్యార్థి': 'విద్యార్థులు',
    'తరగతి': 'తరగతులు',
    'పాఠం': 'పాఠాలు',
    'సినిమా': 'సినిమాలు',
    'వీడియో': 'వీడియోలు',
    'స్నేహితుడు': 'స్నేహితులు',
    'ఆట': 'ఆటలు',
    'పాట': 'పాటలు',
}

NOUN_PLURAL_HI = {
    'पुस्तक': 'पुस्तकें',
    'आम': 'आम',
    'सेब': 'सेब',
    'केला': 'केले',
    'फल': 'फल',
    'स्कूल': 'स्कूल',
    'शिक्षक': 'शिक्षक',
    'छात्र': 'छात्र',
    'कक्षा': 'कक्षाएं',
    'पाठ': 'पाठ',
    'मित्र': 'मित्र',
    'गाना': 'गाने',
    'फिल्म': 'फिल्में',
    'वीडियो': 'वीडियो',
    'खेल': 'खेल',
    'अपील': 'अपीलें'
}

NOUN_PLURAL_TA = {
    'புத்தகம்': 'புத்தகங்கள்',
    'மாம்பழம்': 'மாம்பழங்கள்',
    'ஆப்பிள்': 'ஆப்பிள்கள்',
    'வாழைப்பழம்': 'வாழைப்பழங்கள்',
    'பழம்': 'பழங்கள்',
    'பள்ளி': 'பள்ளிகள்',
    'ஆசிரியர்': 'ஆசிரியர்கள்',
    'மாணவன்': 'மாணவர்கள்',
    'வகுப்பு': 'வகுப்புகள்',
    'பாடம்': 'பாடங்கள்',
    'வீடு': 'வீடுகள்',
    'நண்பன்': 'நண்பர்கள்',
    'விளையாட்டு': 'விளையாட்டுகள்',
    'பாடல்': 'பாடல்கள்',
    'படம்': 'படங்கள்',
    'வீடியோ': 'வீடியோக்கள்'
}

NOUN_PLURAL_ML = {
    'പുസ്തകം': 'പുസ്തകങ്ങൾ',
    'മാമ്പഴം': 'മാമ്പഴങ്ങൾ',
    'ആപ്പിൾ': 'ആപ്പിളുകൾ',
    'പഴം': 'പഴങ്ങൾ',
    'സ്കൂൾ': 'സ്കൂളുകൾ',
    'അധ്യാപകൻ': 'അധ്യാപകർ',
    'വിദ്യാർത്ഥി': 'വിദ്യാർത്ഥികൾ',
    'ക്ലാസ്': 'ക്ലാസുകൾ',
    'പാഠം': 'പാഠങ്ങൾ',
    'വീട്': 'വീടുകൾ',
    'കൂട്ടുകാരൻ': 'കൂട്ടുകാർ',
    'കളി': 'കളികൾ',
    'പാട്ട്': 'പാട്ടുകൾ',
    'സിനിമ': 'സിനിമകൾ',
    'വീഡിയോ': 'വീഡിയോകൾ'
}

# ==========================================================================
# 3. CONJUGATORS AND INTEGRATION FUNCTIONS
# ==========================================================================

def inflect_telugu_verb(root, tense, subject_info):
    """Conjugates a Telugu root verb."""
    p = subject_info['person']
    n = subject_info['number']
    g = subject_info['gender']
    
    key = (root, tense, p, n, g)
    if key in INFLECTION_TABLE_TE:
        return INFLECTION_TABLE_TE[key]
    key_any_gender = (root, tense, p, n, 'any')
    if key_any_gender in INFLECTION_TABLE_TE:
        return INFLECTION_TABLE_TE[key_any_gender]
        
    # Default fallback
    return root

def pluralize_telugu_noun(singular_form):
    """Pluralizes a Telugu noun."""
    if singular_form in NOUN_PLURAL_TE:
        return NOUN_PLURAL_TE[singular_form]
    if singular_form.endswith('ం'):
        return singular_form[:-1] + 'ాలు'
    return singular_form + 'లు'

def inflect_indic_verb(root, tense, subject_info, lang='te'):
    """
    Conjugates Indic root verbs for Telugu, Hindi, Tamil, and Malayalam.
    """
    if lang == 'te':
        return inflect_telugu_verb(root, tense, subject_info)
        
    p = subject_info['person']
    n = subject_info['number']
    g = subject_info['gender']
    
    if lang == 'hi':
        # Hindi inflections depend on gender (default to masculine if gender-neutral)
        g_hi = 'masculine' if g == 'any' else g
        key = (root, tense, p, n, g_hi)
        if key in INFLECTION_TABLE_HI:
            return INFLECTION_TABLE_HI[key]
        key_any = (root, tense, p, n, 'any')
        if key_any in INFLECTION_TABLE_HI:
            return INFLECTION_TABLE_HI[key_any]
            
    elif lang == 'ta':
        key = (root, tense, p, n, g)
        if key in INFLECTION_TABLE_TA:
            return INFLECTION_TABLE_TA[key]
        key_any = (root, tense, p, n, 'any')
        if key_any in INFLECTION_TABLE_TA:
            return INFLECTION_TABLE_TA[key_any]
            
    elif lang == 'ml':
        # Malayalam verbs depend only on Tense (regular, gender-neutral)
        key = (root, tense)
        if key in INFLECTION_TABLE_ML:
            return INFLECTION_TABLE_ML[key]
            
    return root

def pluralize_indic_noun(singular_form, lang='te'):
    """
    Pluralizes singular nouns for Telugu, Hindi, Tamil, and Malayalam.
    """
    if lang == 'te':
        return pluralize_telugu_noun(singular_form)
    elif lang == 'hi':
        return NOUN_PLURAL_HI.get(singular_form, singular_form)
    elif lang == 'ta':
        return NOUN_PLURAL_TA.get(singular_form, singular_form + "கள்")
    elif lang == 'ml':
        return NOUN_PLURAL_ML.get(singular_form, singular_form + "കൾ")
    return singular_form

def generate_indic_sentence(reordered_words, subject_info, tense_info, target_lang='te'):
    """
    Constructs a grammatically correct sentence in the target Indic language,
    applying morphological inflections, pluralizations, and postpositions.
    """
    translated_tokens = []
    
    for word_dict in reordered_words:
        word = word_dict['word']
        pos = word_dict['simplified_tag']
        
        # 1. Look up vocabulary translation
        indic_base = translate_word(word, pos, target_lang)
        
        # 2. Extract morphology features
        from pipeline.morphology import analyze_morphology
        morph = analyze_morphology(word, pos)
        
        if pos == 'Verb':
            # Skip auxiliary verbs (absorbed by main verb inflection)
            if word.lower() in ('am', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'will', 'shall', 'do', 'does', 'did', 'been'):
                continue
            else:
                inflected_verb = inflect_indic_verb(indic_base, tense_info, subject_info, target_lang)
                translated_tokens.append(inflected_verb)
                
        elif pos == 'Noun':
            # Pluralize nouns if necessary
            if morph['feature'] == 'Plural':
                inflected_noun = pluralize_indic_noun(indic_base, target_lang)
                translated_tokens.append(inflected_noun)
            else:
                translated_tokens.append(indic_base)
                
        elif pos == 'Article':
            # Keep indefinite articles a/an, skip definite article 'the'
            if word.lower() in ('a', 'an'):
                translated_tokens.append(indic_base)
            else:
                continue
                
        elif pos == 'Preposition':
            # Handle postposition inflection rules based on target language
            if target_lang == 'te':
                if word.lower() == 'in' and translated_tokens:
                    translated_tokens[-1] = translated_tokens[-1] + "లో"
                elif word.lower() == 'to' and translated_tokens:
                    translated_tokens[-1] = translated_tokens[-1] + "కు"
                elif word.lower() == 'with' and translated_tokens:
                    translated_tokens[-1] = translated_tokens[-1] + "తో"
                else:
                    translated_tokens.append(indic_base)
            elif target_lang == 'hi':
                # Hindi postpositions are separate words: "में" (in), "को" (to), "के साथ" (with)
                if word.lower() in ('in', 'to', 'with', 'for', 'from'):
                    translated_tokens.append(indic_base)
            elif target_lang == 'ta':
                # Tamil attaches suffixes (e.g. school + in = பள்ளியில்)
                if word.lower() == 'in' and translated_tokens:
                    if translated_tokens[-1].endswith('ி'):
                        translated_tokens[-1] = translated_tokens[-1] + "யில்"
                    else:
                        translated_tokens[-1] = translated_tokens[-1] + "ில்"
                elif word.lower() == 'to' and translated_tokens:
                    translated_tokens[-1] = translated_tokens[-1] + "க்கு"
                elif word.lower() == 'with' and translated_tokens:
                    translated_tokens[-1] = translated_tokens[-1] + "டன்"
                else:
                    translated_tokens.append(indic_base)
            elif target_lang == 'ml':
                # Malayalam attaches suffixes (e.g. school + in = സ്കൂളിൽ)
                if word.lower() == 'in' and translated_tokens:
                    if translated_tokens[-1].endswith('ൾ'):
                        translated_tokens[-1] = translated_tokens[-1][:-1] + "ളിൽ"
                    else:
                        translated_tokens[-1] = translated_tokens[-1] + "ിൽ"
                elif word.lower() == 'to' and translated_tokens:
                    translated_tokens[-1] = translated_tokens[-1] + "ിലേക്ക്"
                elif word.lower() == 'with' and translated_tokens:
                    translated_tokens[-1] = translated_tokens[-1] + "ൊപ്പം"
                else:
                    translated_tokens.append(indic_base)
        else:
            # Pronouns, Adjectives, Adverbs, Conjunctions
            if indic_base:
                translated_tokens.append(indic_base)
                
    # Format and join tokens
    indic_sentence = " ".join(translated_tokens)
    indic_sentence = " ".join(indic_sentence.split())
    
    # Add appropriate sentence-ending punctuation (Danda for Hindi, Dot for others)
    punc = '।' if target_lang == 'hi' else '.'
    if indic_sentence and not indic_sentence.endswith(('.', '।', '?', '!')):
        indic_sentence += punc
        
    return indic_sentence
