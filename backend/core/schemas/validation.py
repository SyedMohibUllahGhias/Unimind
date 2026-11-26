
UPLOAD_VALIDATION_SCHEMA = {
    'type': 'object',
    'required': ['detected_subject','detected_semester','matched_topics','mismatch_reasons','confidence','requires_teacher_approval','summary'],
    'properties': {
        'detected_subject': {'type':['string','null']},
        'detected_semester': {'type':['string','null']}, 
        'matched_topics': {'type':'array','items':{'type':'string'}}, 
        'mismatch_reasons': {'type':'array','items':{'type':'string'}}, 
        'confidence': {'type':'number','minimum':0,'maximum':1}, 
        'requires_teacher_approval': {'const':True}, 
        'summary': {'type':'string'}}, 
        'additionalProperties':False,
}


SUPERVISOR_SCHEMA = {
 'type':'object', 'required':['steps','clarification_required','clarification_question','reason'],
 'properties': {
    'steps': {
        'type':'array',
        'items':{
            'type':'object',
            'required':['worker','action'],
            'properties':{
                'worker':{
                    'type':'string',
                    'enum':['upload_validation','course_retrieval','none']},
                    'action':{
                        'type':'string',
                        'enum':['validate','request_approval','retrieve','answer']
                            }
                        },
            'additionalProperties':False
                }
            },
    'clarification_required':{'type':'boolean'},
    'clarification_question':{'type':'string'},
    'reason':{'type':'string'}
                }, 
  'additionalProperties':False,
}
